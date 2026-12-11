# WS08 Transactions and Data Integrity

## Checkpoint A

### What data was created for the workshop?

For this workshop, I created two allocation pools called WS08 Source and WS08 Destination. The source pool started with 10 available units, and the destination pool started with 2 available units.

---

## Checkpoint B

### Record the results of a successful transfer.

I performed a transfer of 3 units from WS08 Source to WS08 Destination.

Before the transfer:

| Pool | Available |
|--------|--------|
| WS08 Source | 10 |
| WS08 Destination | 2 |

After the transfer:

| Pool | Available |
|--------|--------|
| WS08 Source | 7 |
| WS08 Destination | 5 |

The transfer completed successfully and both pools were updated correctly.

---

## Checkpoint C

### Why should both updates occur within the same transaction?

Both updates should happen in the same transaction so the data stays accurate. If one update succeeded and the other failed, the available amounts would no longer match what actually happened.

---

## Checkpoint D

### Record the results of the failed transfer test.

I attempted to transfer 100 units from WS08 Source to WS08 Destination.

The transfer failed and produced the following error:

```text
TransferError: Insufficient available allocation.
```

This happened because there were not enough units available in the source pool.

---

## Checkpoint E

### Verify balances after the failed transfer.

After the failed transfer, I checked both pool balances again.

| Pool | Available |
|--------|--------|
| WS08 Source | 7 |
| WS08 Destination | 5 |

The values stayed the same, which shows that the transaction was rolled back correctly.

---

## Checkpoint F

### How does transaction rollback help maintain data integrity?

Rollback helps prevent partial updates from being saved. If something goes wrong during a transaction, any changes that were made are undone automatically so the data stays consistent.

---

## Checkpoint G

### What business rule prevented the failed transfer?

The application checks whether the source pool has enough available units before allowing a transfer. Since I tried to move more units than were available, the transfer was blocked.

---

# Reflection Questions

## Why are database transactions important when multiple updates are related?

Transactions are important because they make sure all related changes succeed together. If an error happens partway through, none of the changes are saved.

---

## What would happen if the source pool was updated but the destination pool was not?

The source pool would lose units, but the destination pool would never receive them. This would cause inaccurate data and could make it look like units disappeared.

---

## What role does `transaction.atomic()` play in Django?

`transaction.atomic()` groups several database operations into a single transaction. If any part fails, Django rolls everything back automatically.

---

## Why should validation occur before modifying database values?

Validation helps catch problems before data is changed. This prevents invalid transfers and helps keep the database accurate.

---

## What evidence showed that rollback worked correctly?

When I attempted the transfer of 100 units, a `TransferError` was raised. After checking the pools again, the balances were still 7 and 5, showing that no changes were saved.

---

## How could transaction-based services be useful in a real business application?

Transactions would be useful anywhere multiple records need to be updated together, such as inventory systems, banking applications, reservation systems, or payroll software.

---

## What additional validation would improve this service?

One improvement would be checking that the transfer amount is greater than zero. Another would be preventing users from transferring units to the same pool they are transferring from.

---

# Summary

In this workshop, I tested both successful and failed allocation transfers. A successful transfer moved 3 units from WS08 Source to WS08 Destination, changing the balances from 10 and 2 to 7 and 5. When I attempted an invalid transfer of 100 units, the application raised a TransferError and the balances remained unchanged, showing that transaction rollback worked correctly.