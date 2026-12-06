"""Scoped business effects and pharmacy balances for disposable synthetic integration databases."""
from decimal import Decimal, localcontext
import sqlite3

from .contracts import value_valid


class BusinessError(Exception):
    def __init__(self, status, message):
        self.status = status
        super().__init__(message)


def initialize(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS business_effects (
            tenant TEXT NOT NULL, facility TEXT NOT NULL, family TEXT NOT NULL,
            effect_id TEXT NOT NULL, module TEXT NOT NULL, record TEXT NOT NULL,
            PRIMARY KEY(tenant, facility, family, effect_id)
        );
        CREATE TABLE IF NOT EXISTS prescription_authorities (
            tenant TEXT NOT NULL, facility TEXT NOT NULL, prescription_id TEXT NOT NULL,
            line_id TEXT NOT NULL, order_version TEXT NOT NULL, product TEXT NOT NULL,
            unit TEXT NOT NULL, authorized TEXT NOT NULL, opening_supplied TEXT NOT NULL,
            remaining TEXT NOT NULL, active INTEGER NOT NULL, predecessor TEXT,
            PRIMARY KEY(tenant, facility, prescription_id, line_id, order_version)
        );
        CREATE UNIQUE INDEX IF NOT EXISTS active_prescription_authority ON prescription_authorities
            (tenant,facility,prescription_id,line_id) WHERE active=1;
        CREATE TABLE IF NOT EXISTS pharmacy_lots (
            tenant TEXT NOT NULL, facility TEXT NOT NULL, lot_id TEXT NOT NULL,
            product TEXT NOT NULL, unit TEXT NOT NULL, initial_stock TEXT NOT NULL,
            available TEXT NOT NULL, releasable INTEGER NOT NULL,
            PRIMARY KEY(tenant,facility,lot_id,product,unit)
        );
    """)


def distance(left, right):
    # Subtracting a large integer and a tiny fraction can require nearly twice
    # the maximum length of either wire value before bounds are checked.
    with localcontext() as ctx:
        ctx.prec = 112
        result = Decimal(left) - Decimal(right)
    if result < 0:
        raise BusinessError(422, "Insufficient balance")
    encoded = format(result, "f")
    if "." in encoded:
        encoded = encoded.rstrip("0").rstrip(".")
    if not value_valid("nonnegative-decimal", encoded):
        raise BusinessError(422, "Result exceeds wire precision")
    return encoded


def authorize_line(db, *, tenant, facility, prescription_id, line_id, order_version,
                   product, unit, authorized, opening_supplied="0", replaces=None):
    """Trusted synthetic order-feed adapter. Quantities are exact strings in one stock unit.

    A new version explicitly replaces the active version and carries forward all consumed
    quantity. A repeated feed for a superseded or cancelled version never reactivates it.
    """
    ids = [tenant, facility, prescription_id, line_id, order_version]
    if (not all(value_valid("id", v) for v in ids) or
            (replaces is not None and not value_valid("id", replaces)) or
            not all(value_valid("code", v) for v in (product, unit)) or
            not value_valid("positive-decimal", authorized) or
            not value_valid("nonnegative-decimal", opening_supplied)):
        raise BusinessError(422, "Invalid trusted prescription authority")
    db.execute("BEGIN IMMEDIATE")
    try:
        old = db.execute("""SELECT product, unit, authorized, opening_supplied, predecessor
            FROM prescription_authorities WHERE tenant=? AND facility=? AND prescription_id=?
            AND line_id=? AND order_version=?""", ids).fetchone()
        if old:
            if (old[0:2] != (product, unit) or Decimal(old[2]) != Decimal(authorized)
                    or Decimal(old[3]) != Decimal(opening_supplied) or old[4] != replaces):
                raise BusinessError(409, "Conflicting feed for immutable order version")
            db.commit()
            return
        line_scope = ids[:4]
        current = db.execute("""SELECT order_version,product,unit,authorized,remaining
            FROM prescription_authorities WHERE tenant=? AND facility=? AND prescription_id=?
            AND line_id=? AND active=1""", line_scope).fetchone()
        issued = opening_supplied
        if current:
            if (replaces != current[0] or (product, unit) != current[1:3]
                    or Decimal(opening_supplied) != 0):
                raise BusinessError(409, "Amendment requires the active predecessor, product and unit")
            issued = distance(current[3], current[4])
            db.execute("""UPDATE prescription_authorities SET active=0 WHERE tenant=? AND
                facility=? AND prescription_id=? AND line_id=? AND active=1""", line_scope)
        else:
            prior = db.execute("""SELECT 1 FROM prescription_authorities WHERE tenant=?
                AND facility=? AND prescription_id=? AND line_id=? LIMIT 1""", line_scope).fetchone()
            if replaces is not None or prior is not None:
                raise BusinessError(409, "Cannot revive a cancelled or unknown predecessor")
        remaining = distance(authorized, issued)
        db.execute("INSERT INTO prescription_authorities VALUES(?,?,?,?,?,?,?,?,?,?,1,?)",
                   (*ids, product, unit, authorized, opening_supplied, remaining, replaces))
        db.commit()
    except BaseException:
        db.rollback()
        raise


def register_lot(db, *, tenant, facility, lot_id, product, unit, opening):
    """Initialize a reviewed synthetic stock bucket once. Replaying never replenishes it."""
    if (not all(value_valid("id", v) for v in (tenant, facility, lot_id)) or
            not all(value_valid("code", v) for v in (product, unit)) or
            not value_valid("nonnegative-decimal", opening)):
        raise BusinessError(422, "Invalid opening lot inventory")
    scope = (tenant, facility, lot_id, product, unit)
    db.execute("BEGIN IMMEDIATE")
    try:
        existing = db.execute("""SELECT initial_stock FROM pharmacy_lots WHERE
            tenant=? AND facility=? AND lot_id=? AND product=? AND unit=?""", scope).fetchone()
        if existing and Decimal(existing[0]) != Decimal(opening):
            raise BusinessError(409, "Conflicting opening lot inventory")
        if not existing:
            db.execute("INSERT INTO pharmacy_lots VALUES(?,?,?,?,?,?,?,1)",
                       (*scope, opening, opening))
        db.commit()
    except BaseException:
        db.rollback()
        raise


def authorize_issue(db, scope, action, payload):
    tenant, facility, _, _ = scope
    line = (tenant, facility, payload["prescription_id"], payload["line_id"], payload["order_version"])
    match = "tenant=? AND facility=? AND prescription_id=? AND line_id=? AND order_version=?"
    authority = db.execute(f"SELECT product,unit,remaining FROM prescription_authorities WHERE {match} AND active=1", line).fetchone()
    if not authority:
        raise BusinessError(409, "Active signed prescription line and version required")
    if action == "cancel_remainder":
        db.execute(f"UPDATE prescription_authorities SET active=0 WHERE {match}", line)
        return
    product, unit, remaining = authority
    if (product, unit) != (payload["medication_code"], payload["quantity_unit"]):
        raise BusinessError(422, "Medication or unit differs from signed authority")
    if action == "review_order":
        return
    stock_key = (tenant, facility, payload["lot_id"], product, unit)
    bucket = "tenant=? AND facility=? AND lot_id=? AND product=? AND unit=?"
    stock = db.execute(f"SELECT available,releasable FROM pharmacy_lots WHERE {bucket}", stock_key).fetchone()
    if not stock or not stock[1]:
        raise BusinessError(422, "Lot unavailable for issue")
    if Decimal(payload["outstanding"]) != Decimal(remaining) or Decimal(payload["available"]) != Decimal(stock[0]):
        raise BusinessError(409, "Displayed balances differ from the current order or stock ledger")
    after_authority = distance(remaining, payload["fill"])
    after_stock = distance(stock[0], payload["fill"])
    if (action == "dispense_balance") != (Decimal(after_authority) == 0):
        raise BusinessError(422, "Chosen action differs from actual remaining balance")
    db.execute(f"UPDATE prescription_authorities SET remaining=? WHERE {match}", (after_authority, *line))
    db.execute(f"UPDATE pharmacy_lots SET available=? WHERE {bucket}", (after_stock, *stock_key))


def apply(db, contract, scope, action, payload):
    """Invoked inside command transaction, after exact replay and state checks."""
    identity = contract.get("effect_keys", {}).get(action)
    if identity:
        family, field = identity
        try:
            db.execute("INSERT INTO business_effects VALUES(?,?,?,?,?,?)",
                       (scope[0], scope[1], family, payload[field], scope[2], scope[3]))
        except sqlite3.IntegrityError as exc:
            raise BusinessError(409, "Physical or financial transaction identifier already committed") from exc
    if scope[2] == "pharmacy-management" and action in {"record_partial_pickup", "record_pickup"}:
        # New partial pickup receipts are unique per witnessed issue. Check the
        # event history too, so previously recorded final receipts remain attributable.
        prior_receipt = db.execute("""SELECT 1 FROM events WHERE tenant=? AND facility=? AND module=?
            AND (action='record_partial_pickup' OR (? AND action='record_pickup'))
            AND json_extract(signature,'$[2].receipt_id')=? LIMIT 1""",
            (*scope[:3], action == "record_partial_pickup", payload["receipt_id"])).fetchone()
        if prior_receipt:
            raise BusinessError(409, "Receipt already attached to a pickup")
    if scope[2] == "pharmacy-management" and action == "record_partial_pickup":
        issued = db.execute("""SELECT json_extract(signature,'$[2].fill'), json_extract(signature,'$[2].quantity_unit')
            FROM events WHERE tenant=? AND facility=? AND module=? AND record=? AND action='dispense_partial'
            AND json_extract(signature,'$[2].issue_id')=?""", (*scope, payload["issue_id"])).fetchone()
        if not issued or (Decimal(issued[0]), issued[1]) != (Decimal(payload["fill"]), payload["quantity_unit"]):
            raise BusinessError(422, "Pickup must match a committed partial issue, amount and unit in this record")
    if scope[2] == "pharmacy-management" and action == "record_pickup":
        # The final handover must refer to the supply that exhausted this
        # record's authorization, even if the same record has earlier partial fills.
        final = db.execute("""SELECT json_extract(signature, '$[2].issue_id')
            FROM events WHERE tenant=? AND facility=? AND module=? AND record=?
            AND action='dispense_balance' ORDER BY version DESC LIMIT 1""", scope).fetchone()
        if not final or payload["issue_id"] != final[0]:
            raise BusinessError(422, "Receipt must identify this record's committed final supply")
    if scope[2] == "pharmacy-management" and action in {
            "review_order", "dispense_partial", "dispense_balance", "cancel_remainder"}:
        authorize_issue(db, scope, action, payload)


def set_lot_releasable(db, *, tenant, facility, lot_id, product, unit, releasable):
    """Apply a trusted reviewed stock hold/release. Ordinary workflow commands cannot lift holds."""
    if type(releasable) is not bool:
        raise BusinessError(422, "Invalid lot eligibility")
    result = db.execute("""UPDATE pharmacy_lots SET releasable=? WHERE tenant=? AND facility=?
        AND lot_id=? AND product=? AND unit=?""", (int(releasable), tenant, facility, lot_id, product, unit))
    if result.rowcount != 1:
        raise BusinessError(409, "Unknown scoped lot")
