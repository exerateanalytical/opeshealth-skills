# Can a completed task change a patient’s goal?

Run the six synthetic control cases against the HealthCore quickstart service at commit `399ab037a13deb11d11707111b8b98a3578bbcdb`. Supply a checkout of the [HealthCore repository](https://github.com/exerateanalytical/resuseable-emr-ehr-hie-features). The script verifies the upstream Java source against Git blob `9519e6c1f1996626cfadce262168b1c26b8380ed`. It requires Python 3.8+ and Java 21 with the `jdk.compiler` module. Run from this skill repository’s root.

```bash
python3 examples/healthcore-care-goals/probe.py /path/to/healthcore-checkout
```

The first run compiles the unmodified service. Four of six clinical expectations pass. Completing every task changes both an unassessed goal and an explicitly unmet goal to achieved. The other controls cover a partial task list, a previously achieved goal, recorded task completion and an unrelated patient. A separate check observes two overdue tasks before completion and zero afterwards. No clinical measurement is submitted. The two previously assessed goal states are seeded directly in memory because this revision exposes no goal assessment API.

The second run compiles a temporary copy with the blanket goal update removed. All six expectations and the overdue check pass. This comparison tests one repair hypothesis. Full remediation also requires a clinician-authorised goal assessment with evidence, identity and time, and verification through the host application. In both runs the script uses the service’s own in-memory implementation, supplies an explicit facility and clinician, and leaves the optional external audit logger disabled. Spring, HTTP, authentication, database durability and deployed clinical behaviour require separate checks.

The command exits successfully only when both runs reproduce the expected failure sets and overdue counts. Only the temporary directory receives generated sources and compiled classes.
