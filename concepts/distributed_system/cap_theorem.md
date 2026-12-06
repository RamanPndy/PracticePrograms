# **CAP Theorem in Distributed Systems**

The **CAP theorem** states that a distributed data system cannot simultaneously guarantee all three properties during a network partition:

1. **Consistency (C)**
2. **Availability (A)**
3. **Partition Tolerance (P)**

In simple terms, when a network failure prevents nodes from communicating, a distributed system must choose between **Consistency and Availability**.

## **1. Understanding the three properties**

### **Consistency (C)**

Every read receives the most recent successful write, or an error.

Example:

- User updates account balance from ₹1,000 to ₹500.
- All nodes must return ₹500 after the successful update.
- No node should return stale data of ₹1,000.

This is *strong consistency* in the CAP sense.

### **Availability (A)**

Every request received by a non-failing node gets a response, even if that response might contain stale data.

Example:

- Node A and Node B are disconnected.
- A user updates data on Node A.
- Node B continues serving read requests using its local data.

The system remains available, but the response might be stale.

### **Partition Tolerance (P)**

The system continues operating despite network communication failures between nodes.

Example:

- A distributed database has three nodes.
- A network issue isolates Node C from Nodes A and B.
- The system must handle requests despite this communication failure.

## **2. CAP theorem visualized**

[The Distributed Systems Dilemma: Consistency vs. Availability | by Amit Kumar Tiwari | Medium](https://images.openai.com/static-rsc-4/bz1HMU42QDhKDXDcXD7dg3ailr4SAkeQQ9L-Hm8YYg7iZJcHYG03okmIstppsswC26uUjmPNcr6Jckeo7ej0RdcQ-V9kvz9H2crMr4xW7NmhakwUV4lGBAmETGq3YbxTnvgdQDA0tET_9Rr7s62YKtWU69Kq71yP8TvI8-MHoNk?purpose=inline)

[medium.com](https://medium.com/%40amitkumartiwari_24120/the-great-dilemma-between-consistency-and-availability-40dbffc22a42?utm_source=chatgpt.com)

Consider two database replicas:

**Normal operation**

Connected

**Node A**

# **₹500**

Updated balance

**Node B**

# **₹500**

Updated balance

Both nodes are synchronized.

**Network partition**

Disconnected

**Node A**

# **₹500**

Latest value

**Node B**

# **₹1,000**

Stale value

The system must decide whether to reject requests on Node B or serve potentially stale data.

## **3. CP vs AP systems**

During a network partition, systems generally choose one of these behaviors:

| Property            | CP system                                    | AP system                    |
| ------------------- | -------------------------------------------- | ---------------------------- |
| Consistency         | Prioritized                                  | May be temporarily relaxed   |
| Availability        | May reject/block requests                    | Prioritized                  |
| Partition tolerance | Yes                                          | Yes                          |
| Behavior            | Reject requests that cannot be safely served | Serve potentially stale data |

### **CP – Consistency + Partition Tolerance**

When nodes cannot communicate, the system may reject requests rather than return inconsistent data.

**Examples:**

- etcd – uses Raft consensus.
- ZooKeeper – uses quorum-based coordination.
- HBase – commonly categorized as CP.

Use cases:

- Distributed locks.
- Configuration management.
- Financial transactions where stale reads are unacceptable.

### **AP – Availability + Partition Tolerance**

When nodes cannot communicate, the system continues accepting requests, potentially allowing temporary inconsistencies.

**Examples:**

- Apache Cassandra – configurable consistency levels; commonly used in AP-oriented configurations.
- Amazon DynamoDB – offers configurable consistency behavior.

Use cases:

- Social media feeds.
- Product recommendations.
- Shopping cart data.
- High-availability applications where temporary inconsistency is acceptable.

*Important:* These are simplified classifications. Actual behavior depends on configuration, operation, and consistency level.

## **4. Real-world example: E-commerce order system**

Suppose an e-commerce application has two database replicas.

- Node A is in Bangalore.
- Node B is in Mumbai.
- A customer purchases the last available item.

A network partition occurs between the nodes.

**Option 1: CP approach**

- Node A processes the purchase.
- Node B cannot verify the latest inventory.
- Node B rejects or delays new purchases.
- Prevents overselling but sacrifices availability.

**Option 2: AP approach**

- Both nodes continue accepting purchases.
- Both might sell the same last item.
- Inventory becomes inconsistent.
- Reconciliation is required later.

For inventory and payment systems, you generally prioritize correctness over accepting every request.

## **5. CAP vs PACELC**

A common senior-level interview follow-up is PACELC.

CAP explains the trade-off during a network partition. PACELC extends the discussion:

- **P**: If there is a Partition,
- **A or C**: choose Availability or Consistency.
- **E**: Else, during normal operation,
- **L or C**: choose lower Latency or stronger Consistency.

In other words, even when there is no network partition, stronger consistency can introduce latency due to coordination between nodes.

## **6. Common interview questions**

**Q1. Can a distributed system achieve CA?**

Yes, if we assume there are no network partitions. But in a genuinely distributed system, partitions must be considered, so CA cannot be guaranteed alongside P.

**Q2. Is MongoDB CP or AP?**

MongoDB replica sets generally prioritize consistency for majority writes and reads configured with appropriate read concerns. During partitions, a minority partition may become unable to accept writes. Its behavior depends on read/write concern and configuration.

**Q3. Is eventual consistency the same as availability?**

No. Availability is about receiving a response. Eventual consistency is about replicas converging if no new updates occur and communication is restored.

**Q4. Can we switch between CP and AP?**

Some databases allow consistency levels or operational configurations to be adjusted. However, switching behavior has correctness implications and is not simply a free runtime toggle.

**Q5. Does CAP mean we can only choose two out of three at all times?**

No. This is a common misconception. When there is no partition, a system can provide both consistency and availability. The trade-off becomes unavoidable when a partition occurs.

## **7. Test your understanding**

**1. A network partition occurs. A database rejects writes on the isolated minority node to prevent conflicting updates. Which approach is this?**

AP

CP

CA

Correct

The system sacrifices availability on the isolated side to preserve consistency.

**2. A social media feed serves stale data during a network partition rather than rejecting reads. Which approach is this?**

CP

AP

CA

Correct

It prioritizes availability while accepting temporary inconsistency.

**3. What does PACELC add to CAP?**

Database indexing

Latency vs consistency during normal operation

Replication factor

Correct

PACELC also considers the latency-consistency trade-off when there is no partition.