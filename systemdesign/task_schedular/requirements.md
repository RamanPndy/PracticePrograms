# **Design a Task Scheduler with Priorities and Retries — LLD + HLD in Python**

- **LLD:** Build an in-memory, thread-safe task scheduler with priority ordering, delayed execution, retry policies, worker threads and task lifecycle management.
- **HLD:** Extend it into a distributed scheduler that supports persistent storage, multiple scheduler instances, distributed workers, failure recovery and horizontal scaling.

The key design decision is to separate **task scheduling** from **task execution**. The scheduler decides which task is eligible to run; workers execute it.

## **1. Requirements**

### **Functional requirements**

1. Submit a task with a payload and priority.
2. Execute higher-priority tasks before lower-priority tasks.
3. Support scheduled execution at a future time.
4. Retry failed tasks with configurable retry limits.
5. Support exponential backoff between retries.
6. Track task status and execution history.
7. Support cancellation of pending tasks.
8. Execute multiple tasks concurrently.
9. Handle worker failures and graceful shutdown.

### **Non-functional requirements**

- Thread-safe task submission and execution.
- No duplicate execution under normal operation within one scheduler process.
- Configurable worker count.
- Fairness between priority levels.
- Recoverability and observability.
- Extensible task handlers.

### **Task lifecycle**

**PENDING**

**SCHEDULED / READY**

**RUNNING**

**COMPLETED**

**FAILED**

If retries exhausted

**RETRY WAIT**

After failure, if retries remain → READY again

## **2. LLD — Class design**

I would use the following components:

| Component       | Responsibility                                 |
| --------------- | ---------------------------------------------- |
| `Task`          | Task metadata, payload, priority and status    |
| `RetryPolicy`   | Retry count and backoff calculation            |
| `TaskQueue`     | Priority-based task selection                  |
| `TaskRegistry`  | Store task state and execution history         |
| `Worker`        | Execute task handlers                          |
| `TaskScheduler` | Submission, dispatch, retries and cancellation |

### **Priority ordering**

Use a heap (min-heap) with this ordering:

\\[ (priority,\ scheduled\\\_time,\ sequence) \\]

- Higher priority gets a smaller numeric value.
- Earlier scheduled time wins within the same priority.
- Sequence number provides deterministic FIFO ordering for ties.

For example, priority 1 is more important than priority 5.

## **3. LLD — Python implementation**

I will use Python 3 and the standard library (`heapq`, `threading`, `time`, `uuid`). This is an in-memory implementation, not yet a distributed scheduler.

The design uses **two heaps**:

- Delayed heap: orders tasks by their next execution time.
- Ready heap: orders eligible tasks by priority.

This separation is important. If we used only one heap ordered by execution time, a low-priority task could be selected before a higher-priority task that is already ready.

```
            name="task-dispatcher"        )        self.workers = [            threading.Thread(                target=self._worker_loop,                name="worker-" + str(i)            )            for i in range(worker_count)        ]        self.dispatcher.start()        for worker in self.workers:            worker.start()    def _next_sequence(self):        self.sequence += 1        return self.sequence    def submit(        self,        func,        args=(),        kwargs=None,        priority=5,        delay=0,        max_retries=3,        retry_backoff=1.0,        max_backoff=60.0,        task_id=None    ):        if kwargs is None:            kwargs = {}        if delay < 0 or max_retries < 0:            raise ValueError("Invalid delay or retry count")        if retry_backoff < 0 or max_backoff < 0:            raise ValueError("Invalid backoff")        with self.condition:            if not self.accepting:                raise RuntimeError("Scheduler is shutting down")            task_id = task_id or str(uuid.uuid4())            if task_id in self.tasks:                raise ValueError("Duplicate task ID")            task = Task(                task_id=task_id,                func=func,                args=args,                kwargs=kwargs,                priority=priority,                max_retries=max_retries,                retry_backoff=retry_backoff,                max_backoff=max_backoff,                scheduled_at=time.monotonic() + delay            )            task.history.append(("SUBMITTED", time.time()))            self.tasks[task_id] = task            self.unfinished += 1            self._schedule_locked(task)            self.condition.notify_all()            return task_id    def _schedule_locked(self, task):
```

## **4. Testing the implementation**

Let's test priority, concurrency and retries.

```
import timedef send_email(email):    print("Sending email:", email)    return "EMAIL_SENT"def generate_report(report_id):    print("Generating report:", report_id)    return "REPORT_GENERATED"attempt_counter = {"count": 0}def unreliable_task():    attempt_counter["count"] += 1    print("Attempt:", attempt_counter["count"])    if attempt_counter["count"] < 3:        raise Exception("Temporary failure")    return "SUCCESS"scheduler = TaskScheduler(worker_count=3)# Lower numeric value means higher priority.task1 = scheduler.submit(    send_email,    args=("user@example.com",),    priority=5)task2 = scheduler.submit(    generate_report,    args=("report-101",),    priority=1)task3 = scheduler.submit(    unreliable_task,    priority=2,    max_retries=3,    retry_backoff=1)# Execute after 5 seconds.task4 = scheduler.submit(    generate_report,    args=("report-102",),    priority=1,    delay=5)time.sleep(8)print(scheduler.get_task(task1))
```

**Important implementation notes:**

- Priority determines which ready task is selected, not which task starts first. With multiple workers, tasks can execute concurrently and complete out of order.
- The sequence number provides FIFO ordering for equal priorities.
- `time.monotonic()` is used for delays so system clock adjustments do not affect scheduling.
- A cancelled or rescheduled task may leave an old heap entry. The version field makes those entries harmless when they are later popped.
- A running task cannot be forcibly cancelled by this implementation.
- This implementation is thread-safe within one Python process, but it does not survive process crashes.

## **5. HLD — Distributed task scheduler**

The in-memory implementation works for a single process. For production, we need persistence, distributed coordination, fault tolerance and horizontal scalability.

### **High-level architecture**

\#chatgpt-mermaid-\_r_1rb\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(13, 13, 13);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_1rb\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_1rb\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_1rb\_ .error-icon{fill:rgb(243, 243, 243);}#chatgpt-mermaid-\_r_1rb\_ .error-text{fill:rgb(13, 13, 13);stroke:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_1rb\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_1rb\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_1rb\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_1rb\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_1rb\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_1rb\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_1rb\_ .marker{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_1rb\_ .marker.cross{stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_1rb\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_1rb\_ p{margin:0;}#chatgpt-mermaid-\_r_1rb\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_1rb\_ .cluster-label text{fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_1rb\_ .cluster-label span{color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_1rb\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_1rb\_ .label text,#chatgpt-mermaid-\_r_1rb\_ span{fill:rgb(13, 13, 13);color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_1rb\_ .node rect,#chatgpt-mermaid-\_r_1rb\_ .node circle,#chatgpt-mermaid-\_r_1rb\_ .node ellipse,#chatgpt-mermaid-\_r_1rb\_ .node polygon,#chatgpt-mermaid-\_r_1rb\_ .node path{fill:rgb(222, 234, 251);stroke:rgb(83, 154, 248);stroke-width:1px;}#chatgpt-mermaid-\_r_1rb\_ .rough-node .label text,#chatgpt-mermaid-\_r_1rb\_ .node .label text,#chatgpt-mermaid-\_r_1rb\_ .image-shape .label,#chatgpt-mermaid-\_r_1rb\_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-\_r_1rb\_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-\_r_1rb\_ .rough-node .label,#chatgpt-mermaid-\_r_1rb\_ .node .label,#chatgpt-mermaid-\_r_1rb\_ .image-shape .label,#chatgpt-mermaid-\_r_1rb\_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-\_r_1rb\_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_1rb\_ .root .anchor path{fill:rgb(143, 143, 143)!important;stroke-width:0;stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_1rb\_ .arrowheadPath{fill:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_1rb\_ .edgePath .path{stroke:rgb(143, 143, 143);stroke-width:1px;}#chatgpt-mermaid-\_r_1rb\_ .flowchart-link{stroke:rgb(143, 143, 143);fill:none;}#chatgpt-mermaid-\_r_1rb\_ .edgeLabel{background-color:rgb(252, 252, 252);text-align:center;}#chatgpt-mermaid-\_r_1rb\_ .edgeLabel p{background-color:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_1rb\_ .edgeLabel rect{opacity:0.5;background-color:rgb(252, 252, 252);fill:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_1rb\_ .labelBkg{background-color:rgba(252, 252, 252, 0.5);}#chatgpt-mermaid-\_r_1rb\_ .cluster rect{fill:rgb(243, 243, 243);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_1rb\_ .cluster text{fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_1rb\_ .cluster span{color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_1rb\_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgb(243, 243, 243);border:1px solid rgba(0, 0, 0, 0.1);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-\_r_1rb\_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_1rb\_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-\_r_1rb\_ .icon-shape,#chatgpt-mermaid-\_r_1rb\_ .image-shape{background-color:rgb(252, 252, 252);text-align:center;}#chatgpt-mermaid-\_r_1rb\_ .icon-shape p,#chatgpt-mermaid-\_r_1rb\_ .image-shape p{background-color:rgb(252, 252, 252);padding:2px;}#chatgpt-mermaid-\_r_1rb\_ .icon-shape .label rect,#chatgpt-mermaid-\_r_1rb\_ .image-shape .label rect{opacity:0.5;background-color:rgb(252, 252, 252);fill:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_1rb\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_1rb\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_1rb\_ .node .neo-node{stroke:rgb(83, 154, 248);}#chatgpt-mermaid-\_r_1rb\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_1rb\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_1rb\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_1rb\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_1rb\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_1rb\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_1rb\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_1rb\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_1rb\_ [data-look="neo"].node .neo-line path{stroke:rgb(83, 154, 248);filter:none;}#chatgpt-mermaid-\_r_1rb\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_1rb\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_1rb\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_1rb\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_1rb\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_1rb\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_1rb\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_1rb\_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(0, 79, 153);}#chatgpt-mermaid-\_r_1rb\_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(0, 79, 153);}#chatgpt-mermaid-\_r_1rb\_ .node tspan[font-weight="normal"],#chatgpt-mermaid-\_r_1rb\_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-\_r_1rb\_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(245, 250, 255);stroke:rgb(206, 219, 229);stroke-width:1px;}#chatgpt-mermaid-\_r_1rb\_ .node rect,#chatgpt-mermaid-\_r_1rb\_ .node circle,#chatgpt-mermaid-\_r_1rb\_ .node ellipse,#chatgpt-mermaid-\_r_1rb\_ .node polygon,#chatgpt-mermaid-\_r_1rb\_ .node path{fill:rgb(229, 243, 255);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_1rb\_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-\_r_1rb\_ .mermaid-decision .label-container{fill:rgb(245, 250, 255);stroke:rgb(206, 219, 229);stroke-dasharray:2,2;}#chatgpt-mermaid-\_r_1rb\_ .edgePaths .flowchart-link{stroke:rgb(143, 143, 143);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-\_r_1rb\_ .marker{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_1rb\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}Client / APITask Submission ServiceTask Metadata DBTask QueueScheduler / DispatcherReady Queues by PriorityWorker Group 1Worker Group 2Worker Group NExternal ServicesRecovery / ReconciliationDead Letter QueueObservability

### **Component responsibilities**

| Component          | Responsibility                    | Possible technology  |
| ------------------ | --------------------------------- | -------------------- |
| API Gateway        | Accept task submissions           | FastAPI              |
| Submission Service | Validate and persist tasks        | Python               |
| Metadata Store     | Task status, retries, history     | PostgreSQL           |
| Message Broker     | Distribute ready tasks            | Kafka / RabbitMQ     |
| Scheduler          | Dispatch tasks when eligible      | Python workers       |
| Worker Pool        | Execute tasks                     | Python / Go          |
| Retry Manager      | Calculate retry schedule          | Scheduler service    |
| DLQ                | Store permanently failed tasks    | Kafka / RabbitMQ     |
| Cache              | Frequently accessed task metadata | Redis                |
| Observability      | Metrics, logs, tracing            | Prometheus / Grafana |

### **6. Database design**

I would use PostgreSQL as the source of truth.

**Tasks table**

| Column          | Type      | Description                     |
| --------------- | --------- | ------------------------------- |
| task_id         | UUID      | Primary key                     |
| task_type       | VARCHAR   | Handler identifier              |
| payload         | JSONB     | Task input                      |
| priority        | INT       | Priority level                  |
| status          | VARCHAR   | Current state                   |
| attempts        | INT       | Number of attempts              |
| max_retries     | INT       | Maximum retries                 |
| scheduled_at    | TIMESTAMP | Next execution time             |
| created_at      | TIMESTAMP | Submission time                 |
| updated_at      | TIMESTAMP | Last update                     |
| idempotency_key | VARCHAR   | Duplicate submission prevention |
| locked_by       | VARCHAR   | Worker ID holding lease         |
| lease_until     | TIMESTAMP | Lease expiry                    |

**Task execution history**

| Column         | Type      |
| -------------- | --------- |
| execution_id   | UUID      |
| task_id        | UUID      |
| worker_id      | VARCHAR   |
| attempt_number | INT       |
| status         | VARCHAR   |
| error_message  | TEXT      |
| started_at     | TIMESTAMP |
| completed_at   | TIMESTAMP |

Useful indexes:

```
CREATE INDEX idx_tasks_ready
ON tasks(priority, scheduled_at)
WHERE status = 'PENDING';

CREATE INDEX idx_tasks_lease
ON tasks(lease_until)
WHERE status = 'RUNNING';

CREATE UNIQUE INDEX idx_task_idempotency
ON tasks(idempotency_key)
WHERE idempotency_key IS NOT NULL;
```

For large volumes, partition execution history by date and consider partitioning the task table by tenant or another workload dimension.

### **7. Distributed scheduling and execution flow**

**Step 1: Submit task**

Client calls:

```
POST /tasks
```

```
{
  "task_type": "SEND_EMAIL",
  "payload": {
    "email": "user@example.com"
  },
  "priority": 1,
  "scheduled_at": "2026-12-19T10:00:00Z",
  "max_retries": 3
}
```

The service validates the request and persists it.

**Step 2: Scheduler selects eligible tasks**

The scheduler finds tasks whose scheduled time has arrived.

For example:

```
SELECT task_id
FROM tasks
WHERE status = 'PENDING'
  AND scheduled_at <= NOW()
ORDER BY priority ASC, scheduled_at ASC
LIMIT 100
FOR UPDATE SKIP LOCKED;
```

It atomically claims selected tasks and publishes them to the appropriate ready queue.

`SKIP LOCKED` allows multiple scheduler instances to claim different rows without waiting on each other.

**Step 3: Workers consume tasks**

Workers consume from priority queues:

- High priority queue
- Medium priority queue
- Low priority queue

Each worker claims the task using a lease or broker acknowledgement mechanism.

**Step 4: Successful execution**

On success:

```
RUNNING → COMPLETED
```

Update the task status and execution history.

**Step 5: Failed execution**

Suppose the task fails temporarily.

Use exponential backoff:

\\[ delay = \min(base \times 2^{attempt-1}, max\\\_delay) \\]

Example with a base delay of 5 seconds:

| Attempt | Retry delay |
| ------- | ----------- |
| 1       | 5 seconds   |
| 2       | 10 seconds  |
| 3       | 20 seconds  |
| 4       | 40 seconds  |

Add random jitter to avoid thousands of tasks retrying simultaneously.

After retries are exhausted:

```
RUNNING → FAILED → DLQ
```

The DLQ supports investigation and controlled replay.

## **8. Critical distributed systems challenges**

These are particularly important Staff Engineer interview follow-ups.

### **A. What happens if a worker crashes?**

Suppose a worker picks up a task and crashes before completing it.

Solution:

1. Worker claims the task with a lease.
2. Worker periodically renews the lease while processing.
3. If the worker crashes, the lease expires.
4. A recovery service identifies expired leases.
5. The task is returned to the ready queue or scheduled for retry.

Do not rely only on worker acknowledgements; persist task ownership and lease information.

### **B. How do you prevent duplicate execution?**

A distributed scheduler generally provides **at-least-once delivery**, not guaranteed exactly-once execution.

Consider:

1. Worker performs a payment operation.
2. Payment succeeds.
3. Worker crashes before acknowledging the message.
4. Task gets delivered again.

The operation could happen twice.

Solutions:

- Give every task a unique idempotency key.
- Make handlers idempotent.
- Store execution results transactionally where possible.
- Use downstream idempotency support for external operations.

For payments, the downstream payment provider's idempotency mechanism is especially important.

### **C. How do you guarantee priority?**

Use separate queues:

```
HIGH_PRIORITY
MEDIUM_PRIORITY
LOW_PRIORITY
```

Workers can consume high-priority tasks more frequently.

However, strict priority can starve low-priority tasks.

A better approach may be weighted fair scheduling:

```
HIGH   : 5 tasks
MEDIUM : 3 tasks
LOW    : 1 task
```

Alternatively, implement priority aging so tasks waiting longer gradually receive higher priority.

### **D. What if the scheduler crashes after saving a task but before publishing it?**

This is the classic database/message-broker dual-write problem.

Use the **Transactional Outbox Pattern**:

1. Save the task and an outbox event in the same database transaction.
2. A separate publisher reads unpublished outbox events.
3. Publish them to Kafka or RabbitMQ.
4. Mark the event as published.
5. Make consumers idempotent because publication may be repeated.

This avoids losing tasks between database persistence and message publication.

### **E. How do you scale the system?**

| Bottleneck            | Scaling strategy                                      |
| --------------------- | ----------------------------------------------------- |
| API requests          | Horizontal API instances                              |
| Database writes       | Batch inserts, connection pooling, partitioning       |
| Scheduler throughput  | Multiple scheduler instances using atomic claiming    |
| Queue throughput      | Partitioned queues                                    |
| Task execution        | Add worker instances                                  |
| High-priority backlog | Dedicated worker capacity                             |
| Retry storms          | Backoff, jitter and retry queues                      |
| Large task payloads   | Store payload in object storage and queue a reference |

## **9. Important HLD design trade-offs**

| Decision       | Option A           | Option B                   |
| -------------- | ------------------ | -------------------------- |
| Task storage   | PostgreSQL         | DynamoDB                   |
| Message broker | Kafka              | RabbitMQ                   |
| Scheduling     | Database polling   | Time-wheel / delayed queue |
| Execution      | Pull-based workers | Push-based dispatch        |
| Delivery       | At-most-once       | At-least-once              |
| Retry          | Same queue         | Dedicated retry queues     |
| Coordination   | Database locks     | Distributed leases         |

For a healthcare SaaS workload, I would start with PostgreSQL, a durable broker and stateless workers. I would introduce more specialized scheduling infrastructure only when measured throughput or scheduling precision requires it.