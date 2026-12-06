"""Checks against recorded clinical actions within the current synthetic aggregate."""
import json

ORDER_EVIDENCE = {"review_result": "result_id", "assign_pending_results": "followup_id"}


def outpatient_orders(db, scope):
    events = db.execute(
        "SELECT action, signature FROM events WHERE tenant=? AND facility=? "
        "AND module=? AND record=? ORDER BY version", scope
    )
    orders = {}
    evidence_orders = {}
    for action, signature in events:
        if action not in ("record_order", "assign_pending_results", "review_result"):
            continue
        evidence = json.loads(signature)[2]
        order = evidence["order_id"]
        if action == "record_order":
            orders[order] = None
        else:
            field = ORDER_EVIDENCE[action]
            key = (field, evidence[field])
            orders[order] = key
            evidence_orders.setdefault(key, set()).add(order)
    return orders, evidence_orders


def prior_field_matches(db, scope, action, field, expected):
    prior = db.execute(
        "SELECT signature FROM events WHERE tenant=? AND facility=? AND module=? AND record=? "
        "AND action=? ORDER BY version DESC LIMIT 1", (*scope, action)
    ).fetchone()
    return prior is not None and json.loads(prior[0])[2].get(field) == expected


def validate_clinical_history(db, scope, action, payload):
    from .reference import Rejected
    if scope[2] == "patient-discharge" and action == "withdraw_signed_discharge":
        if not prior_field_matches(db, scope, "authorize_discharge", "summary_id", payload["summary_id"]):
            raise Rejected(422, "The signed discharge withdrawal references a different summary")
        return
    if action == "confirm_followup_disposition":
        if not prior_field_matches(db, scope, "open_late_result_review", "result_id", payload["result_id"]):
            raise Rejected(422, "Disposition must reference the result that opened this follow-up")
        return
    if action not in ("record_order", "assign_pending_results", "review_result", "sign_and_close"):
        return
    orders, evidence_orders = outpatient_orders(db, scope)
    order = payload.get("order_id")
    if action == "record_order" and order in orders:
        raise Rejected(409, "This order is already tracked by the encounter")
    if action in ORDER_EVIDENCE:
        if order not in orders:
            raise Rejected(422, "The order does not belong to this encounter")
        field = ORDER_EVIDENCE[action]
        if evidence_orders.get((field, payload[field]), set()) - {order}:
            raise Rejected(422, f"The {field} is already bound to another order")
    if action == "sign_and_close":
        # Older histories can contain a follow-up recorded against multiple orders.
        # Require unambiguous current evidence for each affected order before closure.
        for order, key in orders.items():
            if key is None or evidence_orders[key] != {order}:
                raise Rejected(409, "Every order needs its own reviewed result or assigned follow-up")
