# Find overdue diagnostic orders with no result and no follow-up

Start with the order register. A report inbox contains only messages that arrived. At a fixed instant, compare independently obtained order items, final results, authorized cancellations and the responsible team's active follow-up queue. A preliminary result, a chart closure, an alert in a log or receipt by an interface cannot settle an outstanding item. Choose the expected time from the facility-approved policy used in the test. [SAFER Guide, recommended practice 2.1 and order tracking guidance](https://healthit.gov/wp-content/uploads/2025/06/SAFER-Guide-8.-Test-Results-Reporting-Final.pdf)

## Exercise the application

1. Freeze the target revision, effective policy, test clock, facility and a synthetic patient. Order two individually identifiable test items. Return a final report for only the first. Advance time beyond the second item's approved deadline. Discharge or transfer the patient before that deadline in a second run.
2. Open the designated receiving team's queue as its actual test user. Record a source locator for the row, owner, receipt time and next review. For a handoff replay, obtain the current responsible owner and effective time from the independently accepted assignment and put both on the expected order item. A visit transfer alone cannot establish a transfer of result responsibility. Check both queues, including expired, unacknowledged or missing work.
3. Normalize the four authoritative extracts to the format below. Scope all four to the same case, build and instant. Each expected row represents one independently owed final result. Namespace patient and order-item IDs by issuer where necessary. For panel, reflex, corrected or replacement orders, reconcile item lineage and status with the laboratory before exporting. Export each current follow-up or cancellation only after checking its authority, latest version, scope and visibility. Unverified provenance, partial feeds and ambiguous lineage make the result inconclusive.
4. Run the checker. To verify a repair, retain the failed replay, apply the scoped fix to the application, then repeat the identical synthetic case. Capture the queue before and after, including the first item to detect an incorrect sibling match. For a transfer, check both teams. Separately verify subsequent clinical review, patient contact and a final disposition.

```sh
python scripts/check_expected_results.py references/expected-results-example.json
```

Run inside the installed clinical-workflow-testing skill directory. The bundled fixture is intentionally defective and exits 1. A controlled, complete overdue case with current owned follow-up exits 0. Incomplete evidence or a run with no overdue case exits 2. The program reads local evidence and prints synthetic identifiers. It cannot establish that a connector's completeness declaration is true or that the assigned person actually followed up.

For a handoff replay, run `python scripts/check_expected_results.py --require-assignment transfer-snapshot.json` with your normalized synthetic evidence. This mode requires independent owner and effective-time evidence for every outstanding overdue item. An overdue item can be matched across facilities by retaining its originating order identifiers.

## Evidence fields

| Feed | Required fields in addition to facility, patient and item |
|---|---|
| expected | ordered_at and due, with timezone offsets. For an ownership or transfer check also supply responsible_owner and responsible_since from the authoritative assignment. |
| reports | at, evidence locator, status (preliminary or final) |
| cancellations | at, evidence locator, authorized_by and reason |
| worklist | at, evidence locator, owner, queue_receipt and next_review. Use at for the time of the current receipt, or the recorded assignment time if a receipt is absent. |

Use a top-level object with synthetic set to true, revision, policy, as_of, arrays named as above, and complete with one boolean per feed. Use synthetic opaque identifiers and offset-aware timestamps at microsecond precision or coarser. Preserve the originating facility key across handoffs and namespace team identifiers across facilities. Match order item and patient independently of the patient's current location.

Export at most one current primary follow-up row per item. Record a confirmed absence of owner, receipt or next review as JSON null. An omitted field leaves the extract incomplete. If an active cancellation and final report both claim the same item, or multiple records claim to be its current primary follow-up, reconcile the source records before drawing a conclusion. Preserve historical and backup tasks as supporting evidence outside this normalized snapshot.

An unresolved item is due when the test clock reaches its deadline. Current tracking requires an identified owner, a receiving queue receipt and a review time after the test clock. When responsible_owner and responsible_since are supplied, the receipt must belong to that owner and must date from the current assignment. When assignment evidence is missing, the default run tests queue coverage and the handoff command returns inconclusive.

Keep an item visible to the auditor until the service can substantiate resolution. For a preliminary, amended, retracted or superseded report, first establish which verified final result, if any, currently settles each obligation. The checker tests the outstanding-result surveillance step only. It does not assess report content, escalation timing before the snapshot, appropriateness of an order, or clinical care.
