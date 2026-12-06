---
name: clinical-terminology
description: Implement, audit and test clinical terminology workflows for healthcare software; use when designing CodeSystemVersion lifecycle, permissions, screens or integration.
---
# Clinical Terminology

Primary actor: terminology steward. Domain entity: CodeSystemVersion.

## Workflow
1. register source.
2. verify license.
3. import version.
4. validate concepts.
5. publish.
6. retire.

## Non-negotiable invariants
- Never conflate ICD-10 and ICD-10-CM
- reject missing system
- preserve inactive concepts and expansion metadata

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
- Candidate standards: FHIR CodeSystem,ValueSet,ConceptMap;SNOMED CT;LOINC. Verify applicable edition, license and local adoption before implementation.
- `references/workflow.json`: logical workflow and exceptions.
- `references/security.json`: proposed permissions.
- `references/ui.json`: task-specific interface contract.
- `references/tests.json`: acceptance scenarios.

## Operational hardening (v1.1.0)
Read `references/operational-contract.json` before implementation. Map context keys and implement the named exception as a separate resolution lifecycle; never rewind a committed record. Require evidence for the specific exception and integration envelope.

## Domain exception contract (v1.2.0)
- Never conflate WHO ICD-10 and ICD-10-CM; reject missing system; preserve inactive codes, designations and nested/paginated expansion provenance.
- Report `source_or_license_mismatch`; resolve via `review_import_quarantine` by terminology steward. Read the action-level permission map and required resolution fields before implementation.
- Coordinate with: fhir-interoperability, clinical-decision-support. Keep emergency routing independent of administrative and routine documentation gates.
- Read `references/operational-contract.json` and `references/ui.json` for the exception payload, dependency and screen contract. The executable model is an illustrative engineering test, not a clinical algorithm.
