## 01. Repair the past. Recompute the present.

What would the database look like today if a past mistake had been corrected? Ultraverse goes back to the past, repairs a transaction, and recomputes its consequences up to the present. We first explain the principle and the technology, then demonstrate repairs to a rice price registration and a duplicate coupon redemption.

## 02. Commit is the boundary of ordinary rollback

In conventional transaction processing, rollback can undo changes before commit. Once a transaction has committed, an ordinary rollback cannot cancel it retroactively. This does not mean that a database can never be repaired. Applications instead issue new corrective or compensating transactions. The difficult part is keeping later, dependent business results consistent.

## 03. Example: a double-booked flight seat

Suppose an application defect causes two reservations for the same seat to commit. Billing, seat allocation, and notifications follow. Deleting one reservation row does not automatically repair those downstream consequences. Conventional applications need business-specific compensation, such as refunds and rebooking.

## 04. 1. Go back in the past

First, go back to a past state. The upper timeline shows the original history, from an erroneous transaction to the present. Below it, we construct an alternative history starting before that transaction. Time travel here operates on the database and its recorded business transaction history.

## 05. 2. Repair the past transaction

Next, modify, insert, or delete a transaction in the past. Correct an erroneous price registration, insert a missing corrective operation, or remove a fraudulent coupon redemption. This repair point creates a branch in the database history.

## 06. 3. Go back to the future

Then recompute the affected later operations according to the business logic. Changing the past can change present-day payments and membership tiers. The result is a new database universe. Comparing it with the original present lets us inspect a repair or explore a what-if scenario.

## 07. Technology 1: dependencies inside a transaction

The first key is inside a single transaction. Ultraverse uses dynamic symbolic execution to capture how values read from the database influence calculations, branches, and updates. It represents this business logic as a compact SQL procedure that preserves its effect on persistent database state.

## 08. Re-evaluate branches, not just values

For example, a household becomes a Silver member when monthly spending reaches twenty thousand yen. If a price correction pushes spending over that threshold, the membership decision must change too. Replaying only the originally recorded update statements can miss this change in control flow. Preserving the calculations and branches inside the transaction is essential for correct recomputation.

## 09. Technology 2: dependencies between transactions

The second key is dependency tracking between transactions. If one transaction writes data that a later transaction reads, the change can propagate. Ultraverse analyzes the columns and rows that queries may read or write to track these dependencies. It excludes unaffected work and replays mutually independent operations in parallel.

## 10. Two levels of analysis enable scalability

Dynamic symbolic execution alone does not automatically make replay over a long transaction history scalable. Ultraverse combines application semantics within a transaction with database dependency analysis across transactions. The first preserves business logic; the second reduces the amount of work to replay. Selective replay and safe parallelism are what turn this combination into a scalable approach.

## 11. Demo: repairing retail transaction history

We now demonstrate retail database repair. The dataset combines real shopping histories with official Japanese rice prices and modeled rice purchases. It covers 2,467 households and 225,613 transactions after the checkpoint. Holding purchase history fixed, we recompute accounting, points, and membership outcomes. This is not a demand forecasting experiment.

## 12. Demo 1: correct a historical rice price

Here is the recorded application. We correct a rice price registered for a Tokyo store in October. Select Ultraverse replay, then load the checkpoint.

## 13. Select the transactions that need replay

After loading, the application shows the transactions selected for replay. We then start replay to recompute the effects of the correction. Checkpoint loading took 77.73 seconds and is measured separately from replay.

## 14. Replay the price correction

This replay completed in 10.352 seconds. It executed 4,823 transactions, or 2.14 percent of the history. The correction changed 76 rows across six tables.

## 15. A correction reaches the following month

For one household, monthly spending crosses twenty thousand yen. Its tier changes from Bronze to Silver, generating a new 150-yen coupon. The payment for a purchase in the following month changes too. This illustrates the business consequences of a corrected historical input.

## 16. Demo 2: remove a duplicate coupon redemption

Next, remove a fraudulent duplicate redemption from the past. We compare Ultraverse and full replay using the same checkpoint and the same correction.

## 17. Ultraverse replays just 68 transactions

Ultraverse replayed just 68 transactions out of roughly 226,000. Replay took 0.174 seconds. The displayed time from replay start to results was 1.26 seconds. These figures exclude checkpoint loading.

## 18. Repair payments and manufacturer settlement

The duplicate discount is corrected from two hundred to one hundred yen. The payment, monthly spending, and manufacturer settlement are updated. Four rows in four tables change. There is no changed points row in this particular case.

## 19. Full replay executes 225,612 transactions

Full replay processes all 225,612 transactions remaining after the deletion, including unrelated work. It takes several minutes. This video speeds through the captured progress screens and omits waiting time; the elapsed times shown by the application are the recorded measurements.

## 20. Full replay produces the same four displayed changes

Full replay finished in 459.107 seconds, or 483.78 seconds through result generation. The four changed rows shown in the interface match the Ultraverse result. This is a comparison of displayed changes, not an independent verification of the entire database.

## 21. Performance depends on the timing boundary

In this recorded case, the speedup was about 384 times from replay start through result generation, and about 2,639 times for replay alone. Including checkpoint loading reduces the speedup to about 9.1 times. These are measurements for this localized repair, not a universal performance guarantee. Pre-analysis and initial database construction are excluded.

## 22. Go back. Repair. Return to a new present.

Ultraverse goes back to the past, repairs it, and constructs a new present-day database. Dynamic symbolic execution captures dependencies within a transaction. Database reads and writes capture dependencies between transactions. Together, they preserve business logic while making recomputation selective and fast. This does not reverse real-world events such as sent notifications or completed payments; those require separate compensation.
