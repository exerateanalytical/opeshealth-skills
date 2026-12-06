"""Check whether a plan and its goals survive a fresh JVM on the repair candidate."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid

from probe import UPSTREAM, prepare_sources

CANDIDATE_BLOB = "ad3289e9e8ab208f97788e083fb716af52dc9309"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="HealthCore checkout of goal repair e4b3a64")
    args = parser.parse_args()
    upstream = (args.checkout / UPSTREAM).read_bytes()
    actual = hashlib.sha1(f"blob {len(upstream)}\0".encode() + upstream).hexdigest()
    if actual != CANDIDATE_BLOB:
        parser.error(f"Expected candidate Git blob {CANDIDATE_BLOB} but received {actual}")

    with tempfile.TemporaryDirectory(prefix="healthcore-goal-lifetime-") as tmp:
        scratch = Path(tmp)
        prepare_sources(scratch, upstream)
        shutil.copy2(Path(__file__).with_name("GoalLifetimeCheck.java"), scratch)
        classes = scratch / "classes"
        classes.mkdir()
        subprocess.run(["java", "--module", "jdk.compiler/com.sun.tools.javac.Main", "-d", classes,
                        *sorted(scratch.rglob("*.java"))], check=True)
        subjects_and_reference = [str(uuid.uuid4()), str(uuid.uuid4()), str(scratch / "expected-identifiers")]
        java = ["java", "-cp", classes, "GoalLifetimeCheck"]
        subprocess.run([*java, "enroll", *subjects_and_reference], check=True)
        return subprocess.run([*java, "read", *subjects_and_reference]).returncode


if __name__ == "__main__":
    sys.exit(main())
