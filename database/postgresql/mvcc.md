# **MVCC in PostgreSQL (Multi-Version Concurrency Control)**

**MVCC is a concurrency control mechanism used by PostgreSQL that allows multiple transactions to read and write data simultaneously without blocking readers and writers unnecessarily.**

Instead of updating a row in place, PostgreSQL maintains multiple versions of a row. Each transaction sees the version that was valid when its snapshot was taken.

This helps PostgreSQL provide transaction isolation while maintaining high concurrency.

## **1. Why does PostgreSQL use MVCC?**

Imagine two transactions accessing the same account.

- Transaction T1 reads an account balance.
- Transaction T2 updates the account balance.
- T1 is still running.

Without MVCC, T1 might have to wait for T2's update lock, or T2 might have to wait for T1's read lock.

With MVCC:

- T1 continues reading the old committed version.
- T2 creates a new version with the updated balance.
- Neither needs to block the other for an ordinary read/write operation.

## **2. How MVCC works internally**

PostgreSQL stores metadata with each row version.

Two important internal fields are:

| Field  | Meaning                                                    |
| ------ | ---------------------------------------------------------- |
| `xmin` | Transaction ID that created this row version               |
| `xmax` | Transaction ID that deleted or superseded this row version |

Consider this example:

Initially:

**Account table**

| id | balance | xmin | xmax |
| -- | ------- | ---- | ---- |
| 1  | ₹1,000  | 100  | 0    |

Current visible version

Transaction T2 updates the balance to ₹500.

PostgreSQL creates a new row version rather than overwriting the old one:

**After UPDATE**

**Old row version**\
`id=1, balance=1000, xmin=100, xmax=200`

Superseded

**New row version**\
`id=1, balance=500, xmin=200, xmax=0`

New version

Here:

- Transaction 100 created the original version.
- Transaction 200 updated it.
- `xmax=200` marks the old version as superseded by transaction 200.
- The new version has `xmin=200`.

The exact visibility depends on transaction status and the reader's snapshot, not just these two fields.

## **3. How concurrent transactions see different versions**

Suppose:

1. T1 starts and reads balance ₹1,000.
2. T2 updates the balance to ₹500 and commits.
3. T1 reads the same row again.

The result depends on the isolation level.

### **READ COMMITTED (PostgreSQL default)**

Each SQL statement gets a new snapshot.

```
BEGIN;

SELECT balance FROM accounts WHERE id = 1;
-- 1000

-- Another transaction updates balance to 500 and commits

SELECT balance FROM accounts WHERE id = 1;
-- 500

COMMIT;
```

T1 can see the updated value in its second query because that query gets a fresh snapshot.

### **REPEATABLE READ**

The transaction keeps the same snapshot.

```
BEGIN ISOLATION LEVEL REPEATABLE READ;

SELECT balance FROM accounts WHERE id = 1;
-- 1000

-- Another transaction updates balance to 500 and commits

SELECT balance FROM accounts WHERE id = 1;
-- Still 1000

COMMIT;
```

T1 continues seeing the old committed version.

The example assumes T1's snapshot was established before T2 committed.

## **4. What happens to old row versions?**

This is an important PostgreSQL-specific interview question.

PostgreSQL does not immediately remove old row versions after an UPDATE or DELETE.

These old versions are called **dead tuples** once they are no longer visible to any active transaction.

PostgreSQL uses a process called **VACUUM** to reclaim space and make dead tuple storage reusable.

[The Day Our Database Started Slowing Down (And What We Did About It) | by Sneha Maurya | Mar, 2026 | Medium](https://images.openai.com/static-rsc-4/iiDxjQ_pv9z6AO6FouCMAwms1lkW_UtO3Gitu3Tg_MYu75eVPX03ZQpzz3MNRgtRmTU7qjN8TIieanL61PpYPB1ehpyTTJEUP6JGFLlFx8Ckgs_yoqWXcCCsijC-Em8wBouMH97cLcIMlMFVBMGikTixQI1xlVa8dDo032km6qY?purpose=inline)

[medium.com](https://medium.com/%40simaurya96/the-day-our-database-started-slowing-down-and-what-we-did-about-it-7b23b115fa1f?utm_source=chatgpt.com)

### **VACUUM**

```
VACUUM accounts;
```

- Removes dead tuples that are no longer needed.
- Makes space reusable.
- Updates visibility information.
- Helps prevent transaction ID wraparound when appropriate.

### **AUTOVACUUM**

PostgreSQL runs autovacuum automatically based on table activity and configured thresholds.

It performs:

- Vacuuming.
- Analyze/statistics updates.

**Important:** VACUUM generally makes space reusable within the table; it does not necessarily return that space to the operating system.

## **5. MVCC and row-level locking**

A common misconception is that MVCC means PostgreSQL never uses locks.

It absolutely uses locks.

| Operation         | Typical behavior                                   |
| ----------------- | -------------------------------------------------- |
| SELECT            | Reads a snapshot; normally no row lock             |
| UPDATE            | Creates a new version and locks the affected row   |
| DELETE            | Marks the row version as deleted and locks the row |
| SELECT FOR UPDATE | Acquires row locks                                 |
| INSERT            | Creates a new row version                          |

Example:

```
BEGIN;

SELECT *
FROM accounts
WHERE id = 1
FOR UPDATE;
```

This locks the selected row against conflicting modifications until the transaction ends.

Ordinary SELECT queries can generally continue reading an older visible version.

## **6. MVCC and transaction isolation levels**

PostgreSQL supports four standard isolation-level names:

| Isolation level  | PostgreSQL behavior                                  |
| ---------------- | ---------------------------------------------------- |
| READ UNCOMMITTED | Behaves like READ COMMITTED                          |
| READ COMMITTED   | New snapshot per statement                           |
| REPEATABLE READ  | Transaction-level snapshot                           |
| SERIALIZABLE     | Repeatable Read plus serialization anomaly detection |

PostgreSQL's SERIALIZABLE implementation uses Serializable Snapshot Isolation (SSI). It can abort transactions that would otherwise create a serialization anomaly.

## **7. MVCC performance problems in PostgreSQL**

This is particularly relevant for senior backend interviews.

**Problem 1: Table bloat**

Frequent UPDATE and DELETE operations create dead tuples.

Solution:

- Tune autovacuum.
- Monitor dead tuple counts.
- Use appropriate fillfactor for update-heavy tables.
- Avoid unnecessary updates.

**Problem 2: Long-running transactions**

Long-running transactions can prevent VACUUM from removing old row versions.

Example:

```
BEGIN;

SELECT * FROM accounts;

-- Application leaves transaction open for 2 hours
```

This can cause:

- Dead tuple accumulation.
- Table bloat.
- Increased storage usage.
- Increased transaction ID maintenance pressure.

**Problem 3: High update contention**

Two transactions updating the same row must coordinate through row-level locks.

MVCC does not eliminate write-write conflicts.

## **8. Important PostgreSQL interview questions**

| Question                               | Key answer                                                      |
| -------------------------------------- | --------------------------------------------------------------- |
| What is MVCC?                          | Multiple row versions for concurrent transactions               |
| What is xmin?                          | Transaction ID that inserted the row version                    |
| What is xmax?                          | Transaction ID that deleted or superseded the version           |
| Does UPDATE overwrite a row?           | Normally creates a new tuple version                            |
| What are dead tuples?                  | Old row versions no longer visible to transactions              |
| What cleans dead tuples?               | VACUUM / AUTOVACUUM                                             |
| Does MVCC eliminate locks?             | No                                                              |
| Why can long transactions cause bloat? | They hold old snapshots that prevent cleanup                    |
| What is a snapshot?                    | Information determining which transactions' changes are visible |
| Does PostgreSQL support dirty reads?   | No, even READ UNCOMMITTED behaves as READ COMMITTED             |

## **9. Test your understanding**

**PostgreSQL MVCC quiz**

**1. In PostgreSQL, what happens during a normal UPDATE?**

Existing row is always overwritten in place

A new row version is created

The entire table is locked

Correct

PostgreSQL normally creates a new tuple version and marks the old version as superseded.

**2. What happens if a long-running transaction holds an old snapshot?**

VACUUM may be unable to remove some dead tuples

All writes stop

Indexes are automatically deleted

Correct

Old snapshots can require old tuple versions to remain available.

**3. What is the default PostgreSQL isolation level?**

READ UNCOMMITTED

READ COMMITTED

REPEATABLE READ

SERIALIZABLE

Correct

READ COMMITTED is PostgreSQL's default. Each statement gets a fresh snapshot.

**4. Does MVCC prevent two transactions from updating the same row simultaneously?**

Yes, always without locks

No, conflicting writes are coordinated using row locks

Yes, using table locks

Correct

MVCC helps readers and writers coexist, but conflicting writers still need coordination.