Microservices design patterns are a very important topic for **Senior Backend Engineer / Tech Lead interviews**, particularly at companies like Innovaccer.

Interviewers generally expect you to understand not just the pattern definition, but also:

- What problem it solves.
- How to implement it.
- Its trade-offs.
- How it handles failures.
- When you should avoid using it.

Here are the most important patterns, with examples and Python/Go-oriented implementation concepts.

# **1. Decomposition patterns**

These patterns help decide how to split a monolithic application into microservices.

### **A. Decompose by business capability**

Split services according to business functionality.

Example: E-commerce application.

**E-commerce application**

Business domain

User Service

Order Service

Payment Service

Inventory Service

Notification Service

Shipping Service

Each service owns its business functionality and data.

### **B. Decompose by subdomain**

Based on Domain-Driven Design (DDD).

For example, a healthcare platform could have:

- Patient management.
- Provider management.
- Appointment management.
- Clinical records.
- Billing and insurance.

Each subdomain becomes a bounded context with its own domain model.

**Interview question:** Why shouldn't all microservices share one database?

Because shared database ownership creates tight coupling, schema dependencies and independent deployment problems. Prefer database-per-service ownership, with controlled APIs or events for communication.

# **2. Communication patterns**

These determine how microservices communicate.

### **A. API Gateway pattern**

[API Gateway System Design (Routing, Auth & Scale)](https://images.openai.com/static-rsc-4/8191Wxz7o_WbvGx_pc1hfV61SAu5dPNrez2gfMIIijt1QLSIPvIUeqtHEPQIJZcl-7L5Zwbyf83MoZmKH58VG1qEanZOWHoQM3eZtzoEuRfQu4uzbGDrH1iL4KVtgp8f-VXzmyBvjEz3XstTIo-byfpQDMho1LZboz4zJEx7qrk?purpose=inline)

[interviewcrafted.com](https://interviewcrafted.com/practice-system-design/design-api-gateway?utm_source=chatgpt.com)

A single entry point for clients.

Responsibilities:

- Request routing.
- Authentication and authorization.
- Rate limiting.
- TLS termination.
- Request aggregation.
- Logging and tracing.

Example:

```
Client
  |
API Gateway
  |
  +---- User Service
  |
  +---- Order Service
  |
  +---- Payment Service
```

**Interview question:** API Gateway vs Load Balancer?

- API Gateway understands application-level routing, authentication, rate limits and request aggregation.
- Load Balancer distributes traffic across service instances.

They can coexist.

### **B. Service Discovery pattern**

Services dynamically discover other service instances.

Two types:

| Type                  | Explanation                                             |
| --------------------- | ------------------------------------------------------- |
| Client-side discovery | Client queries service registry and selects an instance |
| Server-side discovery | Load balancer or proxy resolves the service             |

Examples:

- Kubernetes DNS.
- Consul.
- Eureka.

In Kubernetes:

```
order-service
     |
     v
payment-service.default.svc.cluster.local
```

Kubernetes Service DNS provides a stable name even when underlying Pods change.

### **C. Synchronous communication**

REST or gRPC.

```
Order Service
     |
     | HTTP/gRPC
     v
Payment Service
     |
     v
Payment Response
```

Advantages:

- Simple request-response flow.
- Immediate result.
- Easy to understand.

Disadvantages:

- Runtime dependency.
- Increased latency.
- Cascading failures.

### **D. Asynchronous messaging pattern**

[Redis + Kafka: что нужно знать для системного дизайна](https://images.openai.com/static-rsc-4/mvHd6Xg4ecxMRxL9v-tazLKz06sIhuCtKpnpF8S9shYUuIHVg4jiboT5GrMyX2WF43240vCvWjSpmkxenwTIV4pTBBIuEM2gxU7TOC73J4wshllBIpDb8j4iwJ1yFlOll3MnBnv1aHc5Z3MPY3L0yA7Ztgr0HwS5HznAEu9lu0Q?purpose=inline)

[wiki.merionet.ru](https://wiki.merionet.ru/articles/redis-kafka-cto-nuzno-znat-dlia-sistemnogo-dizaina?utm_source=chatgpt.com)

Services communicate through Kafka, RabbitMQ, or another message broker.

Example:

```
Order Service
     |
     | OrderCreated
     v
    Kafka
     |
     +---- Inventory Service
     |
     +---- Notification Service
     |
     +---- Analytics Service
```

Advantages:

- Loose coupling.
- Better buffering during traffic spikes.
- Independent consumers.
- Improved resilience to temporary downstream outages.

Trade-offs:

- Eventual consistency.
- Duplicate message handling.
- Event ordering.
- More complicated debugging.

# **3. Reliability and fault-tolerance patterns**

Very important for senior interviews

These are among the most frequently discussed microservices patterns.

### **A. Circuit Breaker pattern**

Prevents repeated calls to a failing service.

Three states:

CLOSED

Requests flow normally. Failures are monitored.

Failure threshold exceeded

OPEN

Requests fail fast without calling the downstream service.

After recovery timeout

HALF-OPEN

A limited number of trial requests are allowed.

Trial succeeds → Closed; fails → Open

Example: Order Service calls Payment Service.

If Payment Service repeatedly fails, the circuit breaker opens and prevents further calls from exhausting Order Service resources.

### **B. Retry pattern**

Retry failed operations with exponential backoff.

```
import asyncioasync def retry_operation(operation, retries=3):    for attempt in range(retries):        try:            return await operation()        except TemporaryError:            if attempt == retries - 1:                raise            delay = 2 ** attempt            await asyncio.sleep(delay)
```

A production implementation should also include:

- Random jitter.
- Overall deadline.
- Retryable error classification.
- Maximum retry budget.
- Idempotency protection.

Never blindly retry payment operations or non-idempotent POST requests.

### **C. Timeout pattern**

Every network call should have a bounded timeout.

```
import asyncioasync def call_payment_service():    try:        return await asyncio.wait_for(            payment_api(),            timeout=3        )    except asyncio.TimeoutError:        raise ServiceUnavailableError()
```

Use deadlines across service boundaries where possible. A downstream call should not outlive the caller's remaining deadline.

### **D. Bulkhead pattern**

Isolates resources so failure in one dependency doesn't affect the entire application.

Example:

```
Order Service
  |
  +---- Payment Worker Pool (10)
  |
  +---- Inventory Worker Pool (20)
  |
  +---- Notification Worker Pool (5)
```

If Notification Service becomes slow, its worker pool gets exhausted, but Payment processing can continue.

### **E. Rate Limiting pattern**

Controls how many requests a service accepts.

Common algorithms:

- Fixed Window Counter.
- Sliding Window Log.
- Sliding Window Counter.
- Token Bucket.
- Leaky Bucket.

Example: Allow 100 requests per minute per customer.

For distributed systems, Redis with atomic operations or Lua scripts can coordinate limits across multiple instances.

# **4. Data consistency and transaction patterns**

This is another major interview area.

### **A. Database per service**

Each microservice owns its database.

```
Order Service     -> Order DB
Payment Service   -> Payment DB
Inventory Service -> Inventory DB
```

No service directly accesses another service's tables.

For cross-service data requirements, use APIs, events, or read models.

### **B. Saga pattern**

Saga handles distributed transactions across multiple microservices without requiring one global ACID transaction.

Example: E-commerce order.

[How to use Saga Pattern with Spring Boot? by C. Barkin Ozer | CodeX](https://images.openai.com/static-rsc-4/uDNXKIRPGJ1k-j8GgylFVXMBAhf7pQ4sFNuaveUeRFfmZpIBlJnYFfVpCWlk4QTMVI47ZOSPYUsXFUpvnqPi50H2KZfRhMDWq18QEUj-AfuzB5DC1H_3cQt6B3B-pkjO-ek35biTLfvMzOBqzUvhl5Ugzp-o1LKgvQ0iguZXhTc?purpose=inline)

[medium.com](https://medium.com/codex/how-to-use-saga-pattern-with-spring-boot-67c3428810f1?utm_source=chatgpt.com)

Transaction sequence:

1. Create Order.
2. Reserve Inventory.
3. Process Payment.
4. Confirm Order.

Suppose payment fails after inventory reservation.

Compensating transaction:

1. Release reserved Inventory.
2. Cancel Order.

Two implementation styles:

| Choreography              | Orchestration                               |
| ------------------------- | ------------------------------------------- |
| Services react to events  | Central Saga orchestrator controls workflow |
| Less centralized          | Centralized workflow logic                  |
| Can become hard to debug  | Easier to visualize workflow                |
| Good for simple workflows | Good for complex workflows                  |

**Interview question:** Is Saga equivalent to database rollback?

No. A Saga uses compensating business operations. These are not necessarily exact reversals and can themselves fail.

### **C. Transactional Outbox pattern**

Problem:

A service updates its database and publishes an event to Kafka.

What if the database transaction succeeds but Kafka publishing fails?

You end up with inconsistent state.

Solution: Store the business update and event in the same database transaction.

```
BEGIN TRANSACTION

UPDATE orders
SET status = 'CREATED';

INSERT INTO outbox_events
(event_type, payload, published)
VALUES ('OrderCreated', ..., false);

COMMIT
```

A separate publisher reads the outbox and publishes events to Kafka.

This prevents the database-update/event-publish dual-write problem, provided the outbox publisher and consumer handle retries and duplicates correctly.

### **D. CQRS pattern**

Command Query Responsibility Segregation.

Separates write and read models.

[System Design Interview Cheat Sheet: The 12 API Design Patterns You Need to Know](https://images.openai.com/static-rsc-4/Ej1xrRAbaNBc_feaxADql1gkqaP06hZgJeeMV7xP2OTSGEYZ3qgdnSWYmGU-eUlVJvS9zFAZPHP2yE_FafmAAfFA7_caO14aeJ5-lIkDOXfUOYZJrBb-UYm6FOjE4nLM9-f_3NsVQyD8Gk_O5TkQDIaeqWpDbSrhqMdVJ4N_dVA?purpose=inline)

[designgurus.substack.com](https://designgurus.substack.com/p/12-essential-api-design-patterns?utm_source=chatgpt.com)

Example:

- Command side: Create Order, Update Order.
- Query side: Get Order History, Get Sales Dashboard.

Useful when read and write workloads have significantly different requirements.

### **E. Event Sourcing pattern**

Instead of storing only the latest state, store a sequence of events.

Example:

```
AccountCreated
MoneyDeposited(1000)
MoneyWithdrawn(200)
MoneyDeposited(500)
```

Current balance = 1300.

Advantages:

- Complete audit history.
- Ability to rebuild projections.
- Historical state reconstruction.

Disadvantages:

- Event schema evolution.
- Event replay complexity.
- Storage growth.
- Eventual consistency in projections.

# **5. Scalability and performance patterns**

| Pattern                    | Purpose                                              |
| -------------------------- | ---------------------------------------------------- |
| Caching                    | Reduce database and service load                     |
| Read Replicas              | Scale database reads                                 |
| Sharding                   | Distribute data across databases                     |
| Materialized View          | Precompute expensive queries                         |
| Sidecar                    | Add supporting functionality alongside a service     |
| Ambassador                 | Proxy outbound communication                         |
| Strangler Fig              | Gradually replace a monolith                         |
| Backend for Frontend (BFF) | Dedicated API layer for each client                  |
| Scatter-Gather             | Query multiple services and aggregate results        |
| Fan-out                    | Distribute an event or request to multiple consumers |

### **Sidecar pattern**

[Implementing Native Sidecars in Kubernetes | SigNoz](https://images.openai.com/static-rsc-4/a5Aav3IQwqLWkLzlLwToEXsXIcMavB-7TzG5qO4ZoHrKPcYJgwp-T_i4-36D_hrafU-MEp3UYJFbKmlVdG9uKLxR-SdiiBc4qQek22xSTNi_JNFG5XqQ7ZaFvsf4Ykco4j43F17cYiu00EMlT9jibFWxwXsEPbUU7r8dAnCfas0?purpose=inline)

[signoz.io](https://signoz.io/guides/kubernetes-sidecar/?utm_source=chatgpt.com)

A supporting component runs alongside the main application container, usually in the same Pod.

Examples:

- Log collection.
- Service mesh proxy.
- Metrics collection.
- Traffic management.

In Kubernetes, containers in a Pod share the Pod network namespace and can communicate over localhost.

# **6. Patterns particularly relevant to Kubernetes and Go/Python backend**

Since you have experience with Kubernetes and backend services, prepare these practical questions:

1. How does a service discover another service in Kubernetes?
2. How does a service mesh implement circuit breaking?
3. What is the difference between sidecar and ambassador?
4. How would you implement graceful shutdown in Go or Python?
5. How do you prevent cascading failures?
6. How do you handle Kafka consumer rebalancing?
7. How do you ensure idempotency in message consumers?
8. How do you handle duplicate Kafka events?
9. How do you maintain event ordering?
10. How do you implement distributed locks?
11. How do you manage schema evolution?
12. How do you implement health checks and readiness probes?

# **7. Important microservices interview scenarios**

These are the questions I would practice explaining on a whiteboard.

| Scenario                             | Patterns to discuss                          |
| ------------------------------------ | -------------------------------------------- |
| Payment service is down              | Circuit breaker, retry, timeout, Saga        |
| Kafka is unavailable                 | Outbox, retry, durable storage               |
| Consumer processes duplicate events  | Idempotent consumer, deduplication           |
| One service is overloaded            | Bulkhead, rate limiter, backpressure         |
| Order and payment data disagree      | Saga, reconciliation                         |
| Database is overwhelmed              | Caching, read replicas, CQRS                 |
| Need to migrate a monolith           | Strangler Fig                                |
| API needs multiple backend responses | API Gateway, BFF, scatter-gather             |
| Events arrive out of order           | Partition keys, sequence numbers, versioning |
| Distributed transaction is required  | Saga, outbox                                 |

## **9. The 10 patterns I would memorize first**
1. API Gateway
2. Service Discovery
3. Circuit Breaker
4. Retry + Timeout
5. Bulkhead
6. Saga
7. Transactional Outbox
8. CQRS
9. Event Sourcing
10. Strangler Fig