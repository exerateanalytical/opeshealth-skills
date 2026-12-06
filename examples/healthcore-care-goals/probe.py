"""Replay the pinned HealthCore task/goal defect and a temporary counterfactual."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

BLOB = "9519e6c1f1996626cfadce262168b1c26b8380ed"
JAVA_PACKAGE = Path("com/opeshealth/healthcore/quickstart/service")
UPSTREAM = Path("healthcore-quickstart-host/src/main/java") / JAVA_PACKAGE / "CarePlanPathwayService.java"

# None of these substitutes implements a clinical or persistence decision.
STUBS = {
    "org.springframework.stereotype.Service": "public @interface Service {}",
    "org.springframework.beans.factory.annotation.Autowired":
        "public @interface Autowired { boolean required() default true; }",
    "com.opeshealth.healthcore.security.audit.ClinicalAudit":
        "public @interface ClinicalAudit { String action(); String resourceType(); }",
    "com.opeshealth.healthcore.service.PatientService":
        "public class PatientService { public static final java.util.UUID DEFAULT_FACILITY_ID = null; }",
    "com.opeshealth.healthcore.quickstart.service.FhirAuditLoggingService": """
public class FhirAuditLoggingService {
    public static class FhirAccessAuditCommand { public FhirAccessAuditCommand(Object... args) {} }
    public void recordFhirAccess(FhirAccessAuditCommand unused) {
        throw new AssertionError("The probe does not invoke the external audit logger");
    }
}""",
}


def prepare_sources(root, upstream):
    for name, body in STUBS.items():
        package = name.rsplit(".", 1)[0]
        target = root / (name.replace(".", "/") + ".java")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f"package {package};\n{body}\n", encoding="utf-8")
    target = root / JAVA_PACKAGE / UPSTREAM.name
    target.write_bytes(upstream)
    shutil.copyfile(Path(__file__).with_name("GoalCheck.java"), root / "GoalCheck.java")
    return target


def run_mode(root, mode):
    build = root / mode
    build.mkdir()
    files = sorted(root.rglob("*.java"))
    subprocess.run(["java", "--module", "jdk.compiler/com.sun.tools.javac.Main", "-d", build, *files], check=True)
    subprocess.run(["java", "-cp", build, "GoalCheck", mode], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="path to the external HealthCore checkout")
    args = parser.parse_args()
    upstream = (args.checkout / UPSTREAM).read_bytes()
    actual = hashlib.sha1(f"blob {len(upstream)}\0".encode() + upstream).hexdigest()
    if actual != BLOB:
        sys.exit(f"Unexpected upstream Git blob {actual}; expected {BLOB}.")
    with tempfile.TemporaryDirectory(prefix="opes-healthcore-goals-") as tmp:
        root = Path(tmp)
        target = prepare_sources(root, upstream)
        run_mode(root, "baseline")
        # Remove only the inference that completing tasks achieves every clinical goal.
        # The hash check above fixes the exact baseline to which this edit applies.
        original = upstream.decode("utf-8")
        start = original.index("        boolean allDone =")
        end = original.index("        return toSnapshot(state);", start)
        target.write_text(original[:start] + original[end:], encoding="utf-8")
        run_mode(root, "candidate")


if __name__ == "__main__":
    main()
