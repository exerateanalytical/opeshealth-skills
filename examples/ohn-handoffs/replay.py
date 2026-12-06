"""Replay synthetic OHN referral and triage tests against a fresh local PostgreSQL cluster."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent


def prepare_sources(checkout, scratch, notification_receipt):
    entries = json.loads((HERE / "upstream-blobs.json").read_text())
    if notification_receipt:
        entries.update(json.loads((HERE / "notification-receipt-blobs.json").read_text()))
    project = scratch / "project"
    source = scratch / "upstream"
    for path, expected in entries.items():
        data = (checkout / path).read_bytes()
        if hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() != expected:
            raise ValueError(f"Source differs from the reviewed revision: {path}")
        if path.endswith(".java") or path.endswith("/relay/event-schemas.json"):
            target = project / "src" / path.split("/src/", 1)[1]
        else:
            target = source / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    shutil.copy2(HERE / "pom.xml", project)
    test_dir = project / "src/test/java"
    for filename, package in (
        ("ExchangeProbeTest.java", ""),
        ("TriageHandoffProbeTest.java", "org/opes/ohn/m61"),
        ("DurableFixture.java", "org/opes/ohn/probe"),
    ):
        target = test_dir / package
        target.mkdir(parents=True, exist_ok=True)
        shutil.copy2(HERE / filename, target)
    if notification_receipt:
        shutil.copy2(HERE / "CrossOrganizationReceiptTest.java", test_dir)
    return project, source


def available_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--pg-bin", required=True, type=Path, help="PostgreSQL 18 bin directory")
    parser.add_argument("--maven-settings", type=Path, help="optional Maven settings.xml")
    parser.add_argument("--offline", action="store_true", help="use previously cached Maven dependencies")
    parser.add_argument("--notification-receipt", action="store_true",
                        help="also exercise the referral decision, event hub and personal inbox together")
    args = parser.parse_args()
    pg_bin = args.pg_bin.resolve()
    version = subprocess.check_output([pg_bin / "postgres", "--version"], text=True)
    if not re.search(r"\b18\.", version):
        parser.error("PostgreSQL 18 is required")
    maven = shutil.which("mvn")
    if not maven:
        parser.error("Maven is required on PATH")
    settings = args.maven_settings.resolve() if args.maven_settings else None
    with tempfile.TemporaryDirectory(prefix="opes-ohn-handoff-") as work:
        scratch = Path(work)
        project, source = prepare_sources(args.checkout.resolve(), scratch, args.notification_receipt)
        password = secrets.token_urlsafe(28)
        secret = scratch / "cluster-password"
        secret.write_text(password + "\n")
        secret.chmod(0o600)
        database = scratch / "pgdata"
        subprocess.run([pg_bin / "initdb", "-D", database, "-A", "scram-sha-256", "-U", "workflow_probe",
                        f"--pwfile={secret}", "-E", "UTF8", "--no-locale"], check=True)
        secret.unlink()
        port = available_port()
        pg_ctl = [pg_bin / "pg_ctl", "-D", database]
        subprocess.run([*pg_ctl, "-l", scratch / "postgres.log", "-o",
                        f"-h 127.0.0.1 -p {port} -c unix_socket_directories=''", "-w", "start"], check=True)
        try:
            opts = (["-s", settings] if settings else []) + (["-o"] if args.offline else [])
            env = dict(os.environ, OHN_PROBE_SOURCE=str(source), OPES_PROBE_PORT=str(port), OPES_PROBE_PASSWORD=password)
            subprocess.run([maven, *opts, "-B", "-ntp", "test"], cwd=project, env=env, check=True)
        finally:
            subprocess.run([*pg_ctl, "-m", "fast", "-w", "stop"], check=True)


if __name__ == "__main__":
    main()
