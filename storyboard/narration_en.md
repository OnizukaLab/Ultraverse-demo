## 01. Repair the past. Recompute the present.

Ultraverse repairs historical mistakes and reconstructs the database that should exist today. Let us see the principle, the technology, and two retail examples.

## 02. Example: a double-booked flight seat

Ordinary rollback cannot undo a committed transaction. Consider a double-booked flight seat: deleting one reservation does not fix later bookings or payments. We must identify the downstream effects and the refunds or rebooking required.

## 03. Go back → repair → return to a new present

Ultraverse first goes back to a state before the error. It then modifies, inserts, or deletes a historical transaction, and replays affected operations up to the present. This creates a new database universe. Comparing the two present states reveals what must change.

## 04. Technology 1: dependencies inside a transaction

Inside each transaction, dynamic symbolic execution tracks how database values influence calculations, branches, and updates. It preserves this logic in a compact SQL procedure. When corrected spending crosses a membership threshold, replay can take a different branch and update the tier.

## 05. Technology 2: dependencies between transactions

Between transactions, database read and write dependencies identify where changes can propagate. Ultraverse skips unaffected work and runs independent operations in parallel. Combining these two levels preserves application logic while scaling beyond what dynamic symbolic execution alone achieves.

## 06. Demo 1: correct a historical rice price

Our recorded retail demo covers 2,467 households and about 226,000 transactions after the checkpoint. First, correct the Tokyo rice price from 3,285 to 3,787 yen. Select Ultraverse replay and load the checkpoint. Purchase history stays fixed throughout this analysis.

## 07. Replay the price correction

Start replay. The recorded run processed 4,823 transactions in 10.352 seconds, changing 76 rows across six tables. Loading time is excluded. Waiting has been shortened in this video.

## 08. A correction reaches the following month

For household 1870, spending rises above twenty thousand yen. Bronze becomes Silver, a new 150-yen coupon appears, and the next month's payment falls from 5,022 to 4,860 yen. These are the downstream outcomes that require correction.

## 09. Demo 2: remove a duplicate coupon redemption

Next, delete a duplicate coupon redemption. We compare selective and full replay using the same checkpoint and correction.

## 10. Ultraverse replays just 68 transactions

Ultraverse replays only 68 transactions. Replay takes 0.174 seconds, or 1.26 seconds through result generation, excluding checkpoint loading.

## 11. Repair payments and manufacturer settlement

The discount changes from two hundred to one hundred yen. Payment becomes 8,787 yen, and spending and manufacturer settlement change too: four affected rows in total.

## 12. Performance depends on the timing boundary

Full replay produces the same four displayed changes. Through result generation, this single recorded comparison shows a 384-fold speedup. Including checkpoint loading, it is 9.1-fold. Pre-analysis and initial database creation are excluded; whole-database equality was not independently verified.

## 13. Go back. Repair. Return to a new present.

The benefit is identifying compensation targets from transaction history, within the recorded and replayable scope. Actual refunds, rebooking, and notifications still need separate execution. Ultraverse shows which database outcomes must be repaired.
