"""Correlate decisions with the preceding business evidence on this scoped record."""
import json


def validate_workflow_evidence(db, scope, state, action, payload):
    from .reference import Rejected

    def latest(prior):
        row = db.execute(
            "SELECT signature FROM events WHERE tenant=? AND facility=? AND module=? AND record=? "
            "AND action=? ORDER BY version DESC LIMIT 1", (*scope, prior)
        ).fetchone()
        return json.loads(row[0])[2] if row else {}

    def match(field, prior, prior_field=None):
        if payload[field] != latest(prior).get(prior_field or field):
            raise Rejected(422, f"{field} must match the recorded {prior} evidence")

    def previously_used(prior, field):
        events = db.execute(
            "SELECT signature FROM events WHERE tenant=? AND facility=? AND module=? AND record=? AND action=?",
            (*scope, prior)
        )
        return any(json.loads(row[0])[2][field] == payload[field] for row in events)

    module = scope[2]
    if module == "health-information-exchange":
        if action == "commit_disclosure":
            match("basis_id", "authorize_scope")
            if previously_used(action, "delivery_id"):
                raise Rejected(409, "A newly authorized delivery needs a new delivery identity")
        elif action in {"accept_receipt", "mark_receipt_missing", "reconcile_absent_delivery"}:
            match("delivery_id", "commit_disclosure")
    elif module == "clinical-referrals":
        if action == "close_loop":
            match("outcome_id", "send_outcome")
        elif action == "record_no_show":
            match("appointment_id", "book_visit")
    elif module == "clinical-workflow-testing":
        if action == "start_run":
            match("fixture_id", "scope_run")
            if state == "retest_ready":
                match("build_id", "submit_fix", "fix_build_id")
            else:
                match("build_id", "scope_run")
            if previously_used(action, "run_id"):
                raise Rejected(409, "A new test attempt needs a new run identity")
        elif action == "submit_fix":
            match("defect_id", "collect_failure")
            if payload["fix_build_id"] == latest("start_run").get("build_id"):
                raise Rejected(422, "The remediation needs a distinguishable build or configuration revision")
        elif action == "accept_evidence":
            match("evidence_id", "collect_pass")
            scoped, run, fix = latest("scope_run"), latest("start_run"), latest("submit_fix")
            expected_build = fix.get("fix_build_id", scoped.get("build_id"))
            if run.get("build_id") != expected_build or run.get("fixture_id") != scoped.get("fixture_id"):
                raise Rejected(422, "The recorded pass belongs to another build or fixture")
