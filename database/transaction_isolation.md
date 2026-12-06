# **Database Transaction Isolation Levels**

**Transaction isolation levels** define how much one transaction is isolated from other concurrent transactions.

They control what data a transaction can see when multiple transactions read and modify the database simultaneously.

There are four standard SQL isolation levels:

1. Read Uncommitted
2. Read Committed
3. Repeatable Read
4. Serializable

The key interview topic is understanding the anomalies each level prevents.

## **1. Four types of concurrency problems**

Before understanding isolation levels, learn these four terms.

### **A. Dirty Read**

A transaction reads data written by another transaction that has not committed yet.

Example:

**Transaction T1**

Writer

`UPDATE accounts SET balance = 500 WHERE id = 1;`

**Transaction T2**

Reader

`SELECT balance FROM accounts WHERE id = 1;`

T2 reads ₹500 before T1 commits.

T1 eventually rolls back, so the actual balance returns to ₹1,000.

T2 read data that was never committed. This is a dirty read.

### **B. Non-Repeatable Read**

The same transaction reads the same row twice but gets different values because another transaction updated and committed it.

Example:

| Step | Transaction T1         | Transaction T2         |
| ---- | ---------------------- | ---------------------- |
| 1    | Reads balance = ₹1,000 |                        |
| 2    |                        | Updates balance = ₹500 |
| 3    |                        | Commits                |
| 4    | Reads balance = ₹500   |                        |

T1 gets different values for the same row within one transaction.

### **C. Phantom Read**

A transaction executes the same query twice but gets a different set of rows because another transaction inserted or deleted matching rows.

Example:

T1:

```
SELECT * FROM employees WHERE salary > 50000;
```

Returns 5 rows.

T2:

```
INSERT INTO employees (name, salary)
VALUES ('John', 70000);

COMMIT;
```

T1 executes the same query again and gets 6 rows.

The additional row is called a phantom row.

### **D. Lost Update**

Two transactions read the same value and independently update it. One transaction overwrites the other's change.

Initial balance = ₹1,000.

| Step | Transaction T1     | Transaction T2     |
| ---- | ------------------ | ------------------ |
| 1    | Reads ₹1,000       |                    |
| 2    |                    | Reads ₹1,000       |
| 3    | Adds ₹100 → ₹1,100 |                    |
| 4    |                    | Adds ₹200 → ₹1,200 |
| 5    | Writes ₹1,100      |                    |
| 6    |                    | Writes ₹1,200      |

Final balance = ₹1,200 instead of ₹1,300.

This is a lost update.

## **2. Four isolation levels explained**

## **Isolation level comparison**

| Isolation level  | Dirty read | Non-repeatable read | Phantom read |
| ---------------- | ---------- | ------------------- | ------------ |
| Read Uncommitted | Possible   | Possible            | Possible     |
| Read Committed   | Prevented  | Possible            | Possible     |
| Repeatable Read  | Prevented  | Prevented           | Possible\*   |
| Serializable     | Prevented  | Prevented           | Prevented    |

\*This is the standard SQL classification. PostgreSQL's Repeatable Read also prevents phantom reads.

### **1. Read Uncommitted**

Lowest isolation level.

- Transactions can potentially read uncommitted changes.
- Dirty reads are possible in databases that implement this behavior.
- Non-repeatable reads and phantom reads are possible.

Example:

```
SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;
```

PostgreSQL treats this as READ COMMITTED, so dirty reads are still prevented.

### **2. Read Committed**

A transaction sees only committed data.

- Dirty reads are prevented.
- Non-repeatable reads are possible.
- Phantom reads are possible.

Example:

```
BEGIN;

SELECT balance FROM accounts WHERE id = 1;
-- 1000

-- Another transaction updates and commits 500

SELECT balance FROM accounts WHERE id = 1;
-- 500

COMMIT;
```

Each SQL statement gets a new snapshot in PostgreSQL.

PostgreSQL default

### **3. Repeatable Read**

A transaction sees a consistent snapshot throughout its execution.

- Dirty reads are prevented.
- Non-repeatable reads are prevented.
- Phantom reads are permitted by the SQL standard, but PostgreSQL prevents them through snapshot isolation.
- Concurrent updates to the same row can result in a serialization failure.

Example:

```
BEGIN ISOLATION LEVEL REPEATABLE READ;

SELECT balance FROM accounts WHERE id = 1;
-- 1000

-- Another transaction updates and commits 500

SELECT balance FROM accounts WHERE id = 1;
-- Still 1000

COMMIT;
```

PostgreSQL maintains the same transaction snapshot.

### **4. Serializable**

Highest standard isolation level.

The database ensures that concurrent transactions produce results equivalent to some serial execution order.

- Dirty reads prevented.
- Non-repeatable reads prevented.
- Phantom reads prevented.
- Serialization anomalies prevented.

Example:

```
BEGIN ISOLATION LEVEL SERIALIZABLE;

SELECT balance FROM accounts WHERE id = 1;

UPDATE accounts
SET balance = balance - 100
WHERE id = 1;

COMMIT;
```

PostgreSQL may abort a transaction with:

```
ERROR: could not serialize access due to
concurrent update
```

The application must retry the entire transaction when appropriate.

## **3. PostgreSQL-specific behavior**

Since you asked about PostgreSQL MVCC earlier, this distinction is important.

PostgreSQL implements isolation levels using MVCC and snapshots.

| Isolation level  | PostgreSQL implementation                                   |
| ---------------- | ----------------------------------------------------------- |
| Read Uncommitted | Behaves as Read Committed                                   |
| Read Committed   | New snapshot for each statement                             |
| Repeatable Read  | Snapshot established at first relevant statement and reused |
| Serializable     | Snapshot isolation plus SSI conflict detection              |

**Important PostgreSQL interview point:**

PostgreSQL Repeatable Read prevents phantom reads, even though the SQL standard permits them at that level.

However, Repeatable Read is not equivalent to Serializable because write-skew anomalies can still occur.

## **4. Write skew – an advanced interview topic**

Consider a hospital with two doctors on duty.

Business rule: At least one doctor must remain on duty.

Initial state:

| Doctor   | On duty |
| -------- | ------- |
| Doctor A | Yes     |
| Doctor B | Yes     |

Two transactions execute concurrently.

- T1 checks that Doctor B is on duty and takes Doctor A off duty.
- T2 checks that Doctor A is on duty and takes Doctor B off duty.

Both transactions see one other doctor on duty.

Both commit.

Final state:

| Doctor   | On duty |
| -------- | ------- |
| Doctor A | No      |
| Doctor B | No      |

The business rule is violated.

This is called **write skew**.

- PostgreSQL Repeatable Read can allow this anomaly.
- PostgreSQL Serializable detects the dangerous dependency and can abort one transaction.

A solution is to use SERIALIZABLE or explicit locking, such as locking a common coordination row.

## **5. How to choose an isolation level**

| Use case                                     | Suggested approach                             |
| -------------------------------------------- | ---------------------------------------------- |
| Typical CRUD APIs                            | Read Committed                                 |
| Reports requiring consistent snapshot        | Repeatable Read                                |
| Financial operations with complex invariants | Serializable or explicit locking               |
| Inventory reservation                        | Conditional UPDATE, row locks, or Serializable |
| Multiple concurrent updates                  | Atomic SQL updates / optimistic locking        |
| Read-heavy workloads                         | Read Committed often works well                |

For example, avoid implementing a balance update like this:

```
SELECT balance FROM accounts WHERE id = 1;
-- Application calculates new balance
UPDATE accounts SET balance = 900 WHERE id = 1;
```

Prefer an atomic update:

```
UPDATE accounts
SET balance = balance - 100
WHERE id = 1 AND balance >= 100;
```

Then check the number of affected rows.

This avoids the classic read-modify-write lost-update problem for this operation.

## **6. Important interview questions**

**Q1. What is the default isolation level in PostgreSQL?**

READ COMMITTED.

**Q2. Does PostgreSQL support dirty reads?**

No. READ UNCOMMITTED behaves like READ COMMITTED.

**Q3. Difference between Repeatable Read and Serializable?**

Repeatable Read provides a stable snapshot, but can permit write skew. Serializable additionally detects serialization anomalies and may abort transactions.

**Q4. Does MVCC eliminate locking?**

No. MVCC allows readers and writers to coexist more efficiently, but conflicting writes still require coordination.

**Q5. What is optimistic concurrency control?**

Transactions proceed without locking every row upfront, but conflicts are detected when writing or committing. PostgreSQL Serializable uses SSI, a form of optimistic serialization conflict detection.

**Q6. How do you handle serialization failures?**

Retry the entire transaction with bounded retries and backoff. Do not retry only the failed SQL statement.

## **7. Test your understanding**

**Isolation levels quiz**

5 questions

**1. Which isolation level prevents dirty reads but allows non-repeatable reads?**

Read Uncommitted

Read Committed

Repeatable Read

Serializable

Correct

Read Committed sees only committed data, but each statement can see a newer snapshot.

**2. What is PostgreSQL's default isolation level?**

Read Uncommitted

Read Committed

Repeatable Read

Serializable

Incorrect

PostgreSQL defaults to Read Committed.

**3. Which anomaly can occur under PostgreSQL Repeatable Read?**

Dirty read

Non-repeatable read

Write skew

All dirty reads

Correct

PostgreSQL Repeatable Read uses snapshot isolation and can permit write skew.

**4. What happens when PostgreSQL detects a serialization conflict?**

It silently overwrites data

It may abort one transaction

It automatically changes isolation level

Correct

The application should retry the entire transaction when appropriate.

**5. Two transactions read the same balance and overwrite each other's updates. What is this called?**

Dirty read

Phantom read

Lost update

Deadlock

Correct

One transaction's update is lost because it overwrites the other transaction's result.