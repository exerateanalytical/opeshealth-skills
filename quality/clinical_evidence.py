"""Checks against recorded clinical actions within the current synthetic aggregate."""
import json


def outpatient_orders(db, scope):
    events = db.execute(
        "SELECT action, signature FROM events WHERE tenant=? AND facility=? "
        "AND module=? AND record=? ORDER BY version", scope
    )
    orders = {}
    result_owners = {}
    for action, signature in events:
        if action not in ("record_order", "assign_pending_results", "review_result"):
            continue
        evidence = json.loads(signature)[2]
        order = evidence["order_id"]
        orders[order] = action
        if action == "review_result":
            result_owners[evidence["result_id"]] = order
    return orders, result_owners


def validate_clinical_history(db, scope, action, payload):
    from .reference import Rejected
    if scope[2] == "patient-discharge" and action == "withdraw_signed_discharge":
        prior = db.execute(
            "SELECT signature FROM events WHERE tenant=? AND facility=? AND module=? AND record=? "
            "AND action='authorize_discharge' ORDER BY version DESC LIMIT 1", scope
        ).fetchone()
        if prior is None or json.loads(prior[0])[2]["summary_id"] != payload["summary_id"]:
            raise Rejected(422, "The signed discharge withdrawal references a different summary")
        return
    if action not in ("record_order", "assign_pending_results", "review_result", "sign_and_close"):
        return
    orders, result_owners = outpatient_orders(db, scope)
    order = payload.get("order_id")
    if action == "record_order" and order in orders:
        raise Rejected(409, "This order is already tracked by the encounter")
    if action in ("review_result", "assign_pending_results") and order not in orders:
        raise Rejected(422, "The order does not belong to this encounter")
    if action == "review_result":
        previous_owner = result_owners.get(payload["result_id"])
        if previous_owner is not None and previous_owner != order:
            raise Rejected(422, "A reviewed result version belongs to a different order")
    if action == "sign_and_close" and "record_order" in orders.values():
        raise Rejected(409, "Every order needs a reviewed result or an assigned follow-up")
