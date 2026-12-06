# Shared engineering contract

Each skill describes a bounded piece of hospital software. Start from the locally approved task, the responsible person and the domain record. Review the actual application before changing its schema or user interface.

## Identity, roles and evidence

- Use authenticated roles with tenant, facility, record and purpose-of-use scope. Check that referenced patients, orders, result versions, staff, stock lots and destination systems belong to the authorized context.
- Populate identity, privilege, balance, release eligibility and clinical approval evidence from trusted server-side records. Validate the input under the same transaction or version condition as the change. A boolean entered by a client cannot authorize care or release of stock.
- Preserve signed clinical records and posted journals. Amendments and reversals identify the superseded record, reason, actor and receiving systems. Redact clinical values from routine diagnostics.
- Use approved local procedures and current evidence for clinical thresholds, transfusion exceptions, dose rules, formularies, terminology releases, insurance contracts and tariffs. Supply a local owner for each policy-controlled decision.
- Keep emergency access to care independent of ordinary payment collection and routine registration. A provisional record can carry an urgent handoff until the identity team reconciles it.

## Changes and handoffs

- Accept each command under its expected record version. An authorized exact retry returns its original receipt. Reusing a command key with changed intent must fail. Use domain identifiers to prevent duplicate physical or financial effects even across command keys.
- Persist state, audit evidence and outgoing notifications in one transaction. Scope recipient authorization and disclosure to the intended destination. Consumers retain the event ID, apply effects idempotently, and acknowledge receipt. The sender tracks delivery, acknowledgment and clinical completion separately.
- Design downtime capture, bounded retry, ownership of unresolved work and reconciliation after an outage. Show what was saved locally, committed centrally and accepted by the receiver.
- Before adopting a schema, identify existing records, historic versions, partial transactions, local extensions and records still in flight. Use reversible migrations and verify representative historical records.

## Clinical and operational interfaces

Keep patient and encounter identity visible in patient-facing workspaces. Display field units, time zones, provenance, lifecycle status, current task owner and pending work. Provide text for critical states and visible keyboard focus. Reuse the project's visual tokens. Verify layouts with realistic long names, French and English labels, 320 CSS px reflow and 200% zoom.

## Evidence

Use synthetic cases for development, record actual fixture/build identifiers and retain durable results for executed checks. Distinguish an accepted referral from treatment, an issued unit from a transfusion, and an authorized claim from received cash. A reference-model pass establishes only the behavior exercised by that test.

A pharmacy partial pickup is a state-preserving evidence command. In the authored module a null action destination means keep the current state. Published workflows and event schemas enumerate the permitted same-state transitions. Pharmacy event version 2.1.0 accepts earlier 2.0.0 events via the preserved schema. A past issue with no explicit pickup evidence remains unconfirmed.
