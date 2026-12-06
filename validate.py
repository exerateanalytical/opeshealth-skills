from pathlib import Path
import json,re
root=Path(__file__).parent
manifest=json.loads((root/'manifest.json').read_text())
assert len(manifest)==40 and len({m['name'] for m in manifest})==40
count=0
for m in manifest:
 p=root/'skills'/m['name']; s=(p/'SKILL.md').read_text()
 assert s.startswith('---\nname: '+m['name']+'\n')
 assert re.fullmatch(r'[a-z0-9-]+',m['name'])
 w=json.loads((p/'references/workflow.json').read_text()); t=json.loads((p/'references/tests.json').read_text())
 assert len(w['transitions'])==m['workflow_steps']
 for i,x in enumerate(w['transitions']): assert x['from_state']==w['states'][i] and x['to_state']==w['states'][i+1]
 assert len(t['scenarios'])==m['acceptance_scenarios']
 assert len({x['id'] for x in t['scenarios']})==len(t['scenarios'])
 for f in (p/'references').glob('*.json'): json.loads(f.read_text())
 count+=len(t['scenarios'])
print(f'PASS: {len(manifest)} skills; {count} acceptance scenario specifications; structural checks only')
# Additional cross-file and exception contracts.
names={m['name'] for m in manifest}
assert names=={p.name for p in (root/'skills').iterdir() if p.is_dir()}
for m in manifest:
 p=root/'skills'/m['name']; r=p/'references'
 load=lambda f: json.loads((r/f).read_text())
 w=load('workflow.json'); s=load('security.json'); u=load('ui.json'); c=load('operational-contract.json'); t=load('tests.json'); e=w['exception_lifecycle']
 assert e==c['exception_lifecycle'] and c['version']=='1.2.0'
 assert set(c['dependent_skills'])<=names-{m['name']}
 assert set(e['allowed_from_states'])==set(w['states'])
 assert len(set(w['states']))==len(w['states'])
 assert len({x['id'] for x in w['transitions']})==len(w['transitions'])
 assert set(e['required_resolution_fields'])=={x['key'] for x in u['field_contract']}
 assert {x['action'] for x in s['action_permissions']}=={x['action'] for x in w['transitions']}|{e['trigger'],e['resolution']}
 assert len({x['permission'] for x in s['action_permissions']})==len(s['action_permissions'])
 assert {'EX-%02d'%i for i in range(1,8)}<={x['id'] for x in t['scenarios']}
 assert e['blocking']!=e['emergency_bypass']
 assert len((p/'SKILL.md').read_text().splitlines())<500
print('PASS: 40 cross-file exception, action-permission, dependency and field contracts')
