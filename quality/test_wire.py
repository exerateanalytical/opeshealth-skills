"""Exercise every proposed command endpoint over loopback against a disposable adapter."""
from contextlib import closing
from dataclasses import replace
from http import HTTPStatus
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest import TestCase, main
from wsgiref.simple_server import WSGIRequestHandler, make_server
import json
import re
import sqlite3

from . import reference
from .contracts import ROOT, load_json
from .testing import CATALOG, Record, validators

class SilentHandler(WSGIRequestHandler):
    def log_message(self, *_):
        pass

class SyntheticAPI:
    """Only used by this test. Fake bearer grants are isolated to its temporary database."""
    def __init__(self, database):
        self.database = database
        self.grants = {}

    def __call__(self, env, start):
        try:
            status, result = self.dispatch(env)
        except reference.Rejected as exc:
            status, result = exc.code, {"code":str(exc.code),"message":str(exc)}
        except (ValueError,UnicodeDecodeError):
            status, result = 400, {"code":"400","message":"Invalid JSON or length"}
        except sqlite3.OperationalError:
            status, result = 503, {"code":"503","message":"Temporary persistence failure"}
        encoded = json.dumps(result,allow_nan=False).encode()
        start(f"{status} {HTTPStatus(status).phrase}",[("Content-Type","application/json"),("Content-Length",str(len(encoded)))])
        return [encoded]

    def dispatch(self, env):
        match = re.fullmatch(r"/modules/([a-z0-9-]+)/records/([^/]+)/commands",env["PATH_INFO"])
        if not match or match[1] not in CATALOG:
            raise reference.Rejected(404,"Unknown route")
        if env["REQUEST_METHOD"] != "POST":
            raise reference.Rejected(405,"Use POST")
        grant=self.grants.get(env.get("HTTP_AUTHORIZATION",""))
        if not grant:
            raise reference.Rejected(401,"Unknown test principal")
        size=int(env.get("CONTENT_LENGTH") or "0")
        if size < 1 or size > 65536 or env.get("CONTENT_TYPE","").split(";")[0]!="application/json":
            raise reference.Rejected(400,"Expected a bounded JSON body")
        body=json.loads(env["wsgi.input"].read(size))
        if not isinstance(body,dict) or set(body)!={"action","expected_version","payload"}:
            raise reference.Rejected(422,"Command envelope mismatch")
        with closing(reference.connect(self.database)) as db:
            outcome=reference.execute(db,CATALOG,grant,module=match[1],record=match[2],tenant=grant.tenant,facility=grant.facility,
                                      command_id=env.get("HTTP_IDEMPOTENCY_KEY"),correlation_id=env.get("HTTP_X_CORRELATION_ID"),**body)
        return 200,outcome

class WireTests(TestCase):
    def test_every_documented_route(self):
        api=load_json(ROOT/"contracts/openapi.json")
        with TemporaryDirectory() as tmp:
            database=str(Path(tmp)/"workflow.sqlite")
            application=SyntheticAPI(database)
            with make_server("127.0.0.1",0,application,handler_class=SilentHandler) as server, closing(reference.connect(database)) as db:
                thread=Thread(target=server.serve_forever,daemon=True)
                thread.start()
                try:
                    for template,item in api["paths"].items():
                        name=template.split("/")[2]
                        contract=CATALOG[name]
                        with self.subTest(module=name):
                            example=Record(db,name)
                            initial=next(x for x in contract["actions"] if contract["initial"] in x[1])
                            grant,command=example.build(initial[0])
                            application.grants={"Bearer test-user":grant,"Bearer other-record":replace(grant,record="outside")}
                            url=template.replace("{recordId}",command["record"])
                            body={k:command[k] for k in ("action","payload","expected_version")}
                            headers={"Content-Type":"application/json","Authorization":"Bearer test-user",
                                     "Idempotency-Key":command["command_id"],"X-Correlation-Id":command["correlation_id"]}
                            def request(data, overrides=None):
                                with closing(HTTPConnection("127.0.0.1",server.server_port,timeout=5)) as client:
                                    client.request("POST",url,body=json.dumps(data),headers={**headers,**(overrides or {})})
                                    response=client.getresponse()
                                    self.assertIn(str(response.status),item["post"]["responses"])
                                    return response.status,json.loads(response.read())
                            self.assertEqual(request(body,{"Authorization":"Bearer no-session"})[0],401)
                            self.assertEqual(request(body,{"Authorization":"Bearer other-record"})[0],403)
                            self.assertEqual(request({**body,"payload":{"unexpected":True}})[0],422)
                            status,event=request(body)
                            self.assertEqual(status,200,event)
                            validators(name)[1].validate(event)
                            self.assertEqual(request(body),(200,event))
                            self.assertEqual(request(body,{"Idempotency-Key":"new-at-stale-version"})[0],409)
                finally:
                    server.shutdown()
                    thread.join()

if __name__=="__main__":
    main()
