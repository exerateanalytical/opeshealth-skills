# Auditing a high-census doctor’s desk

The MEDICABRIA doctor’s desk uses first-in, first-out order, with a stable item ID breaking equal arrival times. Immediate and urgent are separate clinical indicators. On the pinned baseline the front page was ordered correctly. The desk displayed the wrong number of waiting patients and missed both priority indicators because it stopped fetching at 200. [Application repair and regression tests](https://github.com/Opesware-Technologies/mobileclinic/pull/407)

| Frozen synthetic observation | Baseline | Repair |
|---|---:|---:|
| Authorized active patients in the independent database census | 205 | 205 |
| Correctly ordered items on the first rendered page | 20 | 20 |
| Waiting counter | 200 | 205 |
| Immediate counter | 0 | 1 |
| Urgent counter | 0 | 1 |
| Last five patients reachable from the desk | No | Yes |

The database contained 209 entries. One closed item, one item from a different desk, one from another tenant and one from another facility fell outside this doctor's queue. The API returned two pages of 200 and five in the expected order. A pharmacist could not open the doctor endpoint. Chromium 149 opened the actual React component through a same-origin proxy to the Java worklist endpoint, with a fixed synthetic staff session and PostgreSQL row-level access controls. The baseline offered ten pages, stopped at item 200 and returned no search result for item 205. On the candidate, page 11 included items 201–205. Searching for the last immediate case opened the expected synthetic patient. Test controls also cover a failed continuation, a repeated cursor, a changed roster on retry and a session change during loading.

A second Chromium run used a different disposable database. A simulated HTTP 503 on a continuation kept the known first twenty patients visible, marked the queue incomplete and withheld all three totals. Retry restored 205 waiting, one immediate and one urgent. Staff then closed two items and added an earlier-arriving urgent patient. A refresh correctly showed that patient first, removed the completed immediate case from search, and matched the new independent census of 204 waiting, zero immediate and two urgent. After the native endpoint denied permission on a subsequent continuation, the desk removed the rows and counts.

For the clinical work that follows the queue, the [same-visit outpatient audit](../medicabria-outpatient-visit/) traces an examination, clinician-signed note, prescription, issue and follow-up contact for one patient. Queue visibility, clinical attendance, supply and physical collection have separate evidence.

## Repeat the comparison

Run these commands from the skills checkout with Python 3. The baseline prints three findings and exits with status 1. The candidate exits with status 0. Both read the same independently captured census and the separately captured screen for their revision.

```sh
python examples/medicabria-doctor-desk/replay.py baseline
python examples/medicabria-doctor-desk/replay.py candidate
```

To repeat it with an individual skill's shipped checker, export the normalized evidence and pipe it to that checker.

```sh
python examples/medicabria-doctor-desk/replay.py candidate --export | python skills/clinical-triage/scripts/check_consultation_queue.py --input -
```

The CSV and JSON projections contain synthetic test identifiers and recorded counts. They reproduce the comparison from the frozen observations. To exercise the current application, repeat the high-census regression against its normal authenticated receiving screen, freeze or version the independently scoped census, and trace the last case into consultation. In a changing live queue, check whether counter and page queries refer to the same moment. The repair follows the existing authorized cursors in successive transactions. Its counts describe the completed refresh. The shared traversal stops at 1,000 pages of up to 200 entries each. At the limit or on an interrupted continuation, the desk marks the list incomplete and withholds totals. A new refresh starts from the first cursor. At a large deployment, measure refresh cost and latency before choosing between cursor traversal and server-calculated counts tied to the same scoped snapshot. [Baseline](https://github.com/Opesware-Technologies/mobileclinic/tree/cb0641ee54771ca025578b1ea855781bb4425f34) · [Tested repair](https://github.com/Opesware-Technologies/mobileclinic/tree/fa002156c246fd0b4e42592a0136b473440c0fa3)
