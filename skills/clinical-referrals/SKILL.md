---
name: clinical-referrals
description: Implement, audit and test clinical referrals workflows for healthcare software; use when designing Referral lifecycle, permissions, screens or integration.
---
# Clinical Referrals

Primary actor: referring clinician. Domain entity: Referral.

## Workflow
1. document reason.
2. select destination.
3. verify consent basis.
4. send.
5. acknowledge receipt.
6. record outcome.

## Non-negotiable invariants
- Track nonattendance and rejection
- minimum data
- receipt not treatment

## Execution
Read the shared engineering contract (embedded below) and the JSON references. Map logical states and roles to existing domain models; do not treat these illustrative states as a mandatory database enum. Resolve local policy and clinical review gates before activation. Implement and test normal, cancellation, correction, denial, outage and concurrency paths.

# Shared engineering contract
- Inspect existing architecture, migrations, APIs, screens and tests before changing code. Reuse canonical domain entities; do not create parallel modules.
- Use server-enforced authorization, facility/tenant scope and object-level access checks. Default deny. Separate emergency clinical access from administrative privileges; audit break-glass access with reason and review.
- Persist state transitions transactionally with optimistic concurrency, idempotency keys and outbox events where integrations exist. Never silently discard failed messages. Use retry with bounded backoff and dead-letter review.
- Store timestamps with timezone, stable identifiers, versioned clinical content, provenance and actor identity. Keep signed clinical records immutable with linked amendments.
- Use synthetic data only in development. Minimize PHI in logs and exports. Verify backup restoration, offline behavior and failure recovery.
- UI: semantic design tokens, Lucide icons, no glow or decorative gradients, readable typography, keyboard navigation, visible focus, responsive tables and explicit empty/loading/error states. Patient-specific screens show verified identity and encounter context. WCAG 2.2 AA target.
- Never invent clinical thresholds, drug doses, consent rules, billing tariffs or legal requirements. Use versioned locally approved configuration. Emergency care must not depend on payment clearance. Do not treat guidance as medical advice or clinical validation.
- Default stack when compatible: Java Spring Boot, PostgreSQL, React/Next.js; preserve existing stack when different. No production deployment, data access or destructive migrations without authorization.
- Deliver implementation diff, migrations, API contract, tests, screenshots where relevant, and evidence report. Report untested gates as NOT_RUN, not PASS.

## References
- Candidate standards: FHIR ServiceRequest,Task;IHE XDR. Verify applicable edition, license and local adoption before implementation.
- `references/workflow.json`: logical workflow and exceptions.
- `references/security.json`: proposed permissions.
- `references/ui.json`: task-specific interface contract.
- `references/tests.json`: acceptance scenarios.

## Operational hardening (v1.1.0)
Read `references/operational-contract.json` before implementation. Map context keys and implement the named exception as a separate resolution lifecycle; never rewind a committed record. Require evidence for the specific exception and integration envelope.

## Domain exception contract (v1.2.0)
- Track sent, received, accepted, declined, attended and outcome separately; acknowledgment is not proof of treatment.
- Report `referral_rejected`; resolve via `reroute_referral` by referring clinician. Read the action-level permission map and required resolution fields before implementation.
- Coordinate with: health-information-exchange, outpatient-encounter. Keep emergency routing independent of administrative and routine documentation gates.
- Read `references/operational-contract.json` and `references/ui.json` for the exception payload, dependency and screen contract. The executable model is an illustrative engineering test, not a clinical algorithm.
