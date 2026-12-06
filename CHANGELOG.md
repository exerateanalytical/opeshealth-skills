# Changes

## 2.0.0

All 40 skill names remain available. Install by plugin or by individual directory. Branching statecharts, typed inputs, per-action evidence requirements, local command/event schemas and scenario paths replace the older workflow format. The release adds an OpenAPI contract, a synthetic transactional adapter, concurrent replay tests and a clean Claude Code installation check.

### Migrating from 1.2.0

Existing consumers that parse the JSON must migrate explicitly. Start with a separate checkout. Match the old action by meaning and responsible role, then map each outstanding record into a locally reviewed state. Capture who makes the decision for ambiguous or partially processed records. Reconcile previously emitted messages and keep the original version on receipts. A bulk renaming of state strings loses clinical and financial history.

| Previous consumer input | Current equivalent |
| --- | --- |
| Linear workflow states and numeric transition IDs | `references/workflow.json` provides named actions, allowed source states, outcomes and actor roles |
| Generic transition permission | `references/security.json` maps procedure-specific permissions and independent reviewers |
| Logical exception field names | `references/ui.json` and `references/command.schema.json` define typed data and conditional forms |
| Generic exception notification | `references/event.schema.json` and `references/operational-contract.json` specify named events and consumers |
| 844 written acceptance specifications and 800 in-memory examples | Current `references/tests.json` gives named business journeys; executable tests also exercise every authored source/action edge, wire format, retry and transaction. Test counts between versions measure different things. |

The exact earlier source, tests, acceptance specifications and audit remain available at [v1.2.0 commit 13d09f9](https://github.com/exerateanalytical/opeshealth-skills/tree/13d09f9872088f8fb822cf6728f73add34e815b5).

## 1.2.0

Introduced one named exception per skill, action permissions and local reference-model checks.

## 1.1.0

Added module-specific operational contracts, review ownership, recovery checkpoints and an in-memory model.

## 1.0.0

Initial 40 skills and engineering requirements.
