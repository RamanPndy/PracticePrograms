Here is a **Kafka interview preparation guide for a Senior Backend Engineer / Tech Lead**, covering fundamentals, architecture, consumer groups, delivery guarantees, performance, failure handling, and practical coding/design questions.

# **Apache Kafka – Interview Questions & Answers**

## **1. Kafka fundamentals**

[All things Kafka - DEV Community](https://images.openai.com/static-rsc-4/DqEEx-xDjrg5xHA14DxSX52W9GJHkrUypD-yPUoFpY9KkD5eA8pCHjWW8I54BlPfiagvxaX8lEElYTxs50EEeem53qqfevYzhlpkp6boL7E9CPD5rkGHcNHDkgfd-AKMLzUnihPTo3CSJ-X1XPWUaQAlBORYa1hIhbB9zzW5SZY?purpose=inline)

[dev.to](https://dev.to/alamfatima1999/all-things-kafka-3cdb?utm_source=chatgpt.com)

**Q1. What is Apache Kafka?**

Kafka is a distributed event-streaming platform used to:

- Publish and subscribe to events.
- Store events durably.
- Process events in real time.
- Decouple microservices using asynchronous communication.

Example: In an e-commerce application:

`Order Service → Kafka → Payment Service → Notification Service → Analytics Service`

**Q2. What are the main Kafka components?**

| Component      | Responsibility                          |
| -------------- | --------------------------------------- |
| Producer       | Publishes messages                      |
| Consumer       | Reads messages                          |
| Broker         | Stores and serves messages              |
| Topic          | Logical message category                |
| Partition      | Unit of parallelism and ordering        |
| Offset         | Position of a message in a partition    |
| Consumer Group | Group of consumers sharing work         |
| Replication    | Copies partitions across brokers        |
| Controller     | Manages cluster metadata and leadership |

**Q3. What is a topic?**

A topic is a logical stream of events.

Examples:

- `orders`
- `payments`
- `user-events`
- `inventory-updates`

Topics are divided into partitions for scalability and parallel processing.

**Q4. What is a partition?**

A partition is an ordered, append-only log of messages.

[Kafka Topics, Partitions, and Brokers: Core Architecture | Conduktor](https://images.openai.com/static-rsc-4/s1rNvxnUeLI-esV4tBQGbbomCeJBVA_yAYUHWM2E6lwgrHstxPUxjLQl1UknMbF2nSoIbldCDUIPp9j0MIGSajcXuHIY2R21wX6vCuoGsRj8BUA2plqJn2kh66jlFwldV13M5i54FsR1Flqs8OuN4O2CqwlVr4RggwOdzDz8Q5E?purpose=inline)

[conduktor.io](https://www.conduktor.io/glossary/kafka-topics-partitions-brokers-core-architecture?utm_source=chatgpt.com)

Important points:

- Messages within a partition have an ordering guarantee.
- Each message gets an offset.
- Different partitions can be consumed in parallel.
- Ordering is not guaranteed across partitions.

**Q5. What is an offset?**

An offset identifies a message's position in a partition.

For example:

| Partition | Message | Offset |
| --------- | ------- | ------ |
| P0        | Order A | 0      |
| P0        | Order B | 1      |
| P0        | Order C | 2      |
| P1        | Order D | 0      |
| P1        | Order E | 1      |

Offsets are partition-specific, not globally unique.

**Q6. How does Kafka maintain message ordering?**

Kafka guarantees ordering within a single partition.

If messages need to be ordered by customer or order ID, use that identifier as the message key.

```
producer.send(    "orders",    key=b"customer-123",    value=b'{"order_id": 101}')
```

Messages with the same key are normally routed to the same partition, preserving their partition order.

## **2. Kafka producers**

**Q7. How does a Kafka producer work?**

1. Application creates a message.
2. Producer serializes the key and value.
3. Partitioner selects a partition.
4. Producer batches messages.
5. Messages are sent to the partition leader.
6. Broker acknowledges based on producer configuration.

**Q8. What is the difference between&#x20;**`acks=0`**,&#x20;**`acks=1`**, and&#x20;**`acks=all`**?**

| Configuration | Behavior                              | Reliability |
| ------------- | ------------------------------------- | ----------- |
| `acks=0`      | No broker acknowledgment              | Lowest      |
| `acks=1`      | Leader acknowledges the write         | Moderate    |
| `acks=all`    | Required in-sync replicas acknowledge | Highest     |

For critical business events, `acks=all` is generally preferred.

**Q9. What is an ISR?**

ISR stands for In-Sync Replicas.

These are replicas that are sufficiently caught up with the partition leader to participate in acknowledged writes.

Example:

- Replication factor = 3
- Leader = Broker 1
- Followers = Broker 2 and Broker 3

All three may be in the ISR.

If Broker 3 falls too far behind, it can be removed from the ISR.

**Q10. What is the difference between replication factor and partition count?**

- Partition count determines parallelism.
- Replication factor determines redundancy and fault tolerance.

Example:

Topic configuration:

- Partitions: 6
- Replication factor: 3

There are 18 partition replicas distributed across brokers.

**Q11. What is idempotent producer?**

An idempotent producer prevents duplicate writes caused by producer retries within Kafka's producer protocol.

```
producer = KafkaProducer(    bootstrap_servers=["localhost:9092"],    enable_idempotence=True,    acks="all")
```

Kafka uses producer IDs and sequence numbers to detect duplicate retries.

Important: Producer idempotence does not automatically make your entire business workflow exactly-once.

**Q12. What is the difference between synchronous and asynchronous publishing?**

- Synchronous: wait for broker acknowledgment before continuing.
- Asynchronous: send messages without blocking for every acknowledgment; callbacks/futures can report success or failure.

Batching asynchronous sends can improve throughput.

## **3. Kafka consumers and consumer groups**

[Kafka Consumer Config](https://images.openai.com/static-rsc-4/HLMepx6-7QNcM88xkKdA_uGYQKVu3qOcaR8tClkVqTq_KfEZWd-Q9FgSZYo4wrH1NhGusOt9x32gNWTFxCmtcqILDwITnaUx7SaJZMrPrl4hYquXZx8mZFOdtYOoP_X3Tr-cflgLaDjUcTgg2vGK9eI9kh8LwAWJIn_HoLHegyM?purpose=inline)

[redpanda.com](https://www.redpanda.com/guides/kafka-tutorial-kafka-consumer-config?utm_source=chatgpt.com)

**Q13. What is a consumer group?**

A consumer group is a group of consumers that cooperate to process messages from a topic.

Example:

Topic: `orders`

Partitions: P0, P1, P2

Consumer group: `payment-service`

| Consumer   | Assigned partition |
| ---------- | ------------------ |
| Consumer 1 | P0                 |
| Consumer 2 | P1                 |
| Consumer 3 | P2                 |

Each partition is assigned to at most one consumer within a group at a time.

**Q14. What happens if the number of consumers exceeds partitions?**

Example:

- Partitions = 3
- Consumers = 5

Only three consumers can actively consume partitions. Two consumers remain idle.

**Q15. Can multiple consumer groups read the same topic?**

Yes.

For example:

- `payment-service` consumes orders.
- `notification-service` consumes orders.
- `analytics-service` consumes orders.

Each group maintains its own offsets and consumes independently.

**Q16. What is a consumer rebalance?**

A rebalance happens when Kafka redistributes partitions among consumers in a group.

Typical triggers:

- Consumer joins.
- Consumer leaves.
- Consumer crashes.
- Topic partition count changes.

During a rebalance, consumption can temporarily pause.

**Q17. What is the difference between eager and cooperative rebalancing?**

| Eager rebalancing        | Cooperative rebalancing           |
| ------------------------ | --------------------------------- |
| Revokes all assignments  | Revokes only necessary partitions |
| More disruption          | Less disruption                   |
| Potentially longer pause | Generally smaller pause           |

Cooperative-sticky assignment can reduce unnecessary partition movement.

**Q18. What happens if a consumer crashes?**

1. Kafka detects the consumer is no longer participating in the group.
2. A rebalance occurs.
3. Its partitions are assigned to other consumers.
4. New consumers resume from committed offsets.

Messages processed but not committed may be delivered again.

**Q19. What is the difference between&#x20;**`poll()`**&#x20;and&#x20;**`commit()`**?**

- `poll()` fetches records from Kafka.
- `commit()` saves the consumer's progress.

Example:

```
for message in consumer:    process(message.value)    consumer.commit()
```

For production systems, manual commits after successful processing are often safer than committing before processing.

## **4. Message delivery semantics**

This is one of the most important interview topics.

**Q20. Explain at-most-once, at-least-once, and exactly-once delivery.**

| Semantics     | Behavior                                                          | Risk                          |
| ------------- | ----------------------------------------------------------------- | ----------------------------- |
| At-most-once  | Message processed zero or one time                                | Message loss                  |
| At-least-once | Message processed one or more times                               | Duplicate processing          |
| Exactly-once  | Exactly one logical result within supported processing boundaries | More coordination/constraints |

**At-most-once:**

Commit offset first, then process.

If the consumer crashes after committing but before processing, the message is lost from the application's perspective.

**At-least-once:**

Process first, then commit.

If the consumer crashes after processing but before committing, Kafka may deliver the message again.

**Exactly-once:**

Kafka transactions can atomically commit consumed offsets and produced Kafka records.

For external databases or APIs, additional mechanisms such as idempotency keys, deduplication, or transactional integration are required.

**Q21. How do you prevent duplicate processing?**

Use an idempotent consumer.

Example:

```
def process_order(event):    event_id = event["event_id"]    if already_processed(event_id):        return    with db.transaction():        update_order(event)        save_processed_event(event_id)
```

The business update and deduplication record must be committed atomically in the same database transaction.

**Q22. What is the difference between Kafka transactions and idempotent producers?**

| Idempotent producer                         | Kafka transaction                                           |
| ------------------------------------------- | ----------------------------------------------------------- |
| Prevents duplicate producer retries         | Provides atomicity across multiple Kafka writes and offsets |
| Producer-level protection                   | Transaction-level protection                                |
| Does not atomically commit consumer offsets | Can atomically commit offsets with output records           |

**Q23. What is a dead-letter queue (DLQ)?**

A DLQ is a separate topic where messages are sent when they cannot be processed successfully after configured retries.

Example:

`orders → payment-consumer → retry-topic → DLQ`

DLQ records should include:

- Original payload.
- Error details.
- Retry count.
- Original topic, partition, and offset.
- Timestamp.

## **5. Kafka architecture and internals**

**Q24. How does Kafka store messages?**

Kafka stores messages in append-only log segments on disk.

Important concepts:

- Segment files.
- Index files.
- Offsets.
- Retention policies.
- Log compaction.

Kafka uses sequential I/O and efficient transfer mechanisms, including zero-copy where supported, to achieve high throughput.

**Q25. What is log compaction?**

Log compaction retains the latest value for each key, rather than retaining every historical record indefinitely.

Example:

| Key    | Value    |
| ------ | -------- |
| user-1 | Active   |
| user-2 | Active   |
| user-1 | Inactive |

After compaction, the log can retain:

| Key    | Latest value |
| ------ | ------------ |
| user-1 | Inactive     |
| user-2 | Active       |

It is useful for:

- User profiles.
- Configuration state.
- Latest account information.

**Q26. What is retention policy?**

Kafka can delete old messages based on:

- Time (`retention.ms`).
- Size (`retention.bytes`).

Retention is independent of whether a consumer has read the messages.

**Q27. What is the difference between retention and compaction?**

- Retention deletes old data according to configured limits.
- Compaction preserves the latest record for each key.

**Q28. What is the role of the Kafka controller?**

The controller manages cluster metadata and partition leadership.

Modern Kafka uses KRaft mode, where controllers manage metadata using a Raft-based consensus mechanism instead of requiring ZooKeeper.

**Q29. What is the difference between ZooKeeper mode and KRaft mode?**

| ZooKeeper mode                     | KRaft mode                            |
| ---------------------------------- | ------------------------------------- |
| Depends on ZooKeeper               | No ZooKeeper dependency               |
| Metadata managed through ZooKeeper | Metadata managed by Kafka controllers |
| Older architecture                 | Modern Kafka architecture             |

**Q30. What is the difference between leader and follower replicas?**

- Leader handles reads and writes for a partition.
- Followers replicate data from the leader.
- If the leader fails, an eligible replica can become the new leader.

## **6. Kafka performance and scalability**

**Q31. How do you improve Kafka throughput?**

Common techniques:

1. Increase partition count where appropriate.
2. Enable producer batching.
3. Tune `batch.size` and `linger.ms`.
4. Use compression such as Snappy, LZ4, or Zstandard.
5. Tune consumer fetch settings.
6. Scale consumers up to partition count.
7. Avoid excessively large messages.
8. Monitor broker disk and network throughput.

**Q32. What is consumer lag?**

Consumer lag measures how far a consumer is behind the latest available records in a partition.

A simplified calculation:

\\[ \text{Lag} = \text{Log End Offset} - \text{Consumer Position} \\]

Example:

- Latest offset = 10,000
- Consumer position = 9,200
- Lag = 800 messages

A growing lag may indicate slow processing, insufficient consumers, or downstream bottlenecks.

**Q33. How do you handle high consumer lag?**

- Check whether processing is slow.
- Increase consumer parallelism if partitions permit.
- Optimize database/API calls.
- Batch processing where appropriate.
- Introduce bounded worker pools.
- Check rebalance frequency.
- Monitor partition-level lag, not just total lag.

**Q34. What is backpressure in Kafka consumers?**

Backpressure means controlling the rate at which messages are consumed or processed so downstream systems are not overloaded.

Example:

Kafka produces 10,000 events/sec, but the database can handle only 2,000 events/sec.

Solutions:

- Pause consumption temporarily.
- Use bounded queues.
- Limit concurrent processing.
- Scale downstream resources.
- Batch writes.

**Q35. What is a hot partition?**

A partition receiving disproportionately more traffic than others.

Causes:

- Poor key distribution.
- One extremely popular key.
- Low partition count.

Solutions:

- Improve partition key distribution.
- Use key salting where ordering constraints allow.
- Increase partitions if appropriate.

## **7. Kafka with microservices – practical scenarios**

These are particularly important for a senior backend interview.

| Scenario                          | Expected solution                                  |
| --------------------------------- | -------------------------------------------------- |
| Consumer crashes after DB write   | Idempotent consumer                                |
| Producer retries and duplicates   | Idempotent producer                                |
| Kafka unavailable                 | Retry with bounded backoff; transactional outbox   |
| Consumer processing fails         | Retry topic / DLQ                                  |
| Consumer lag increases            | Scale consumers, optimize processing               |
| Events arrive out of order        | Partition by business key, sequence/version checks |
| Database unavailable              | Pause/backpressure, bounded retries                |
| Consumer gets same event twice    | Event ID deduplication                             |
| Message is too large              | Store payload externally and publish reference     |
| Multiple services need same event | Independent consumer groups                        |

### **Q36. How do you guarantee ordering for an order lifecycle?**

Suppose these events are published:

```
ORDER_CREATED
PAYMENT_COMPLETED
ORDER_SHIPPED
ORDER_DELIVERED
```

Solution:

- Use `order_id` as Kafka message key.
- All events for the same order go to the same partition.
- Process messages sequentially for that partition.
- Use event sequence numbers to detect stale or out-of-order events.

Remember: Kafka preserves the order in which records are appended to a partition. It cannot automatically correct events published in the wrong business order.

### **Q37. How do you implement a reliable database-to-Kafka event publishing flow?**

Use the **Transactional Outbox Pattern**.

[Outbox Pattern for Reliable Event Publishing | Conduktor](https://images.openai.com/static-rsc-4/W5LVi_TQcPZQZ4LBWH_Pkz8ECnpW8pAsw3nbZjWkvK9bHc0D-XmfooOZovJzq4Z3uUOEpeWQlrT2vVdeBOCkRWTUAkKFu38pBHvCDAnfWfP8aI4NN8XSHYvfLh1dJ61nhL_S-DEEKr9kCNdKknmDbZ2xF1IeBcIMWrB2tMOuqC8?purpose=inline)

[conduktor.io](https://www.conduktor.io/glossary/outbox-pattern-for-reliable-event-publishing?utm_source=chatgpt.com)

Flow:

1. Application receives an order request.
2. In one database transaction:
   - Insert order.
   - Insert event into outbox table.
3. Background relay reads the outbox.
4. Relay publishes the event to Kafka.
5. Relay marks the event as published.

Why is this useful?

Without the outbox pattern:

- Database transaction succeeds.
- Kafka publishing fails.
- Database and Kafka become inconsistent.

The outbox makes the business update and event recording atomic. The relay may publish more than once, so consumers still need idempotency.

## **8. Python Kafka coding questions**

A senior Python backend interview may ask you to implement a Kafka producer or consumer using `confluent-kafka` or `kafka-python`.

**Q38. Write a Kafka producer in Python.**

```
from confluent_kafka import Producerimport jsonproducer = Producer({    "bootstrap.servers": "localhost:9092",    "enable.idempotence": True,    "acks": "all"})def delivery_report(err, msg):    if err:        print(f"Delivery failed: {err}")    else:        print(            f"Delivered to {msg.topic()} "            f"[{msg.partition()}] "            f"offset={msg.offset()}"        )event = {    "event_id": "evt-101",    "order_id": 101,    "status": "CREATED"}producer.produce(    "orders",    key=str(event["order_id"]),    value=json.dumps(event),    callback=delivery_report)producer.flush()
```

**Q39. Write a Kafka consumer in Python.**

```
from confluent_kafka import Consumerimport jsonconsumer = Consumer({    "bootstrap.servers": "localhost:9092",    "group.id": "payment-service",    "auto.offset.reset": "earliest",    "enable.auto.commit": False})consumer.subscribe(["orders"])try:    while True:        msg = consumer.poll(1.0)        if msg is None:            continue        if msg.error():            print(msg.error())            continue        event = json.loads(msg.value())        process_order(event)        # Commit only after successful processing        consumer.commit(message=msg)finally:    consumer.close()
```

Interview follow-up: What happens if `process_order()` succeeds but the commit fails?

Answer: Kafka may redeliver the message. Therefore, `process_order()` must be idempotent.

## **9. Advanced senior-level Kafka questions**

Make sure you can explain these:

1. How does Kafka achieve high throughput?
2. How does Kafka guarantee ordering?
3. What happens when a broker goes down?
4. What happens if all replicas fall out of ISR?
5. How does Kafka elect a new leader?
6. What is `min.insync.replicas`?
7. What is the difference between `auto.offset.reset=earliest` and `latest`?
8. What happens if a consumer takes longer than `max.poll.interval.ms` to process messages?
9. How do you avoid duplicate processing?
10. How do you implement retry topics with increasing delay?
11. How does Kafka handle consumer rebalancing?
12. How would you process millions of events per minute?
13. How do you monitor Kafka in production?
14. How do you handle schema evolution?
15. How do you implement exactly-once processing across Kafka and a relational database?

## **10. Quick revision – important Kafka configurations**

| Configuration           | Purpose                                           |
| ----------------------- | ------------------------------------------------- |
| `acks`                  | Producer acknowledgment level                     |
| `enable.idempotence`    | Prevent duplicate producer retries                |
| `retries`               | Producer retry attempts                           |
| `batch.size`            | Producer batch size                               |
| `linger.ms`             | Producer batching delay                           |
| `compression.type`      | Message compression                               |
| `group.id`              | Consumer group                                    |
| `enable.auto.commit`    | Automatic offset commits                          |
| `auto.offset.reset`     | Starting behavior when no valid offset exists     |
| `max.poll.records`      | Maximum records returned by poll                  |
| `max.poll.interval.ms`  | Maximum delay between consumer polls              |
| `session.timeout.ms`    | Consumer liveness timeout                         |
| `heartbeat.interval.ms` | Consumer heartbeat interval                       |
| `min.insync.replicas`   | Minimum ISR size for successful `acks=all` writes |

## **11. Test yourself – senior backend interview**

**Kafka knowledge check**

5 questions

**1. A consumer updates MySQL successfully, but crashes before committing the Kafka offset. What happens?**

Message is lost

Message can be processed again

Kafka automatically rolls back MySQL

Correct

Kafka can redeliver the uncommitted message. Use an idempotent consumer and atomic DB deduplication.

**2. A topic has 4 partitions and a consumer group has 7 consumers. How many can actively consume partitions?**

7

4

3

Correct

At most one consumer per partition within a group. Four consumers can be assigned work.

**3. You need all events for a particular order to be processed in order. What should you do?**

Use random keys

Use order_id as message key

Use a different consumer group for every event

Correct

The same key is routed to the same partition, preserving partition order.

**4. What does a transactional outbox solve?**

Kafka partition rebalancing

Atomic database update and event recording

Consumer lag

Correct

The business data and outbox event are inserted in the same DB transaction.

**5. What is the main purpose of min.insync.replicas?**

Set consumer count

Require a minimum number of in-sync replicas for an acks=all write

Set retention duration

Correct

It helps define the durability requirement for acknowledged writes.