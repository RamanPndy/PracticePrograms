For your **Senior Backend Engineer / Tech Lead interviews**, I would prepare Python in four major areas:

1. Python fundamentals and internals.
2. Multithreading, multiprocessing and concurrency.
3. Asyncio and event-loop internals.
4. FastAPI, ASGI, request lifecycle and production architecture.

Below is a structured interview question bank with practical questions and the concepts interviewers expect you to understand.

# **1. Python basics and internals**

High priority

| Question                                      | Expected discussion                          |
| --------------------------------------------- | -------------------------------------------- |
| How does Python manage memory?                | Reference counting, garbage collection, heap |
| What is GIL?                                  | CPython interpreter lock                     |
| List vs tuple?                                | Mutability, memory, performance              |
| Dictionary internal implementation?           | Hash table, collisions, resizing             |
| How does Python handle hash collisions?       | Hashing and probing                          |
| Shallow copy vs deep copy?                    | Object references                            |
| What are decorators?                          | Function wrapping, closures                  |
| What are generators?                          | Lazy evaluation, `yield`                     |
| Iterator vs iterable?                         | `__iter__`, `__next__`                       |
| What is a context manager?                    | `__enter__`, `__exit__`                      |
| What is a metaclass?                          | Class creation and customization             |
| What is `__slots__`?                          | Object memory optimization                   |
| How does exception handling work?             | Exception propagation, custom exceptions     |
| What is monkey patching?                      | Runtime modification                         |
| What is the difference between `is` and `==`? | Identity vs equality                         |

**Practical coding questions**

- Implement a custom decorator to measure execution time.
- Implement a generator that reads a large file line by line.
- Implement a custom context manager.
- Implement an LRU cache.
- Implement a custom iterable class.
- Find memory leaks in a Python application.

# **2. Multithreading and multiprocessing**

Very high priority

## **Core concepts**

| Question                             | What you should know                                                                  |
| ------------------------------------ | ------------------------------------------------------------------------------------- |
| What is a thread?                    | Lightweight execution unit                                                            |
| Process vs thread?                   | Memory isolation and resource sharing                                                 |
| What is GIL?                         | Why Python threads don't generally parallelize CPU-bound bytecode in standard CPython |
| When should you use multithreading?  | I/O-bound workloads                                                                   |
| When should you use multiprocessing? | CPU-bound workloads                                                                   |
| What is a race condition?            | Concurrent access to shared state                                                     |
| What is a deadlock?                  | Circular wait                                                                         |
| What is starvation?                  | A thread never gets sufficient execution time/resources                               |
| What is thread safety?               | Correctness under concurrent access                                                   |
| What is a daemon thread?             | Background thread that doesn't keep the process alive                                 |
| What is thread synchronization?      | Locks and coordination                                                                |

## **Python synchronization primitives**

Know the purpose and usage of each:

- `threading.Lock`
- `threading.RLock`
- `threading.Semaphore`
- `threading.BoundedSemaphore`
- `threading.Condition`
- `threading.Event`
- `threading.Barrier`
- `queue.Queue`

### **Important interview questions**

**Q1. Difference between Lock and RLock?**

- Lock: can be acquired by one thread; reacquiring it from the same thread blocks.
- RLock: can be acquired multiple times by the same thread, with matching releases.

**Q2. Difference between Lock and Semaphore?**

- Lock permits one thread into a critical section.
- Semaphore permits up to N concurrent acquisitions.

**Q3. What is Condition?**

A Condition allows threads to wait until a particular condition becomes true. It combines a lock with wait/notify functionality.

**Q4. How do you implement producer-consumer?**

Use `queue.Queue`, which provides thread-safe insertion, removal and blocking operations.

**Q5. How can you prevent deadlocks?**

- Acquire locks in a consistent global order.
- Keep critical sections small.
- Avoid unnecessary nested locks.
- Use timeouts where appropriate.
- Avoid holding locks during network or database operations.

## **Practical multithreading coding questions**

1. Implement a thread-safe counter.
2. Implement producer-consumer using `queue.Queue`.
3. Implement a worker pool.
4. Execute 10 API requests using `ThreadPoolExecutor`.
5. Implement a reader-writer lock.
6. Implement a rate limiter shared across threads.
7. Implement a bounded blocking queue.
8. Implement a task scheduler using `threading.Condition`.
9. Detect and resolve a deadlock in sample code.
10. Implement graceful shutdown of worker threads.

# **3. Python asyncio and asynchronous programming**

Very high priority

## **Core concepts**

| Question                              | Expected discussion                         |
| ------------------------------------- | ------------------------------------------- |
| How does asyncio work?                | Event loop and cooperative scheduling       |
| What is a coroutine?                  | `async def`                                 |
| What does `await` do?                 | Suspends coroutine                          |
| What is an event loop?                | Schedules asynchronous tasks                |
| What is a Future?                     | Placeholder for a future result             |
| What is a Task?                       | Scheduled coroutine, subclass of Future     |
| `gather()` vs `wait()`?               | Result aggregation vs completion conditions |
| `create_task()` vs `ensure_future()`? | Task scheduling and awaitable handling      |
| What is `asyncio.Semaphore`?          | Limit concurrent operations                 |
| What is `asyncio.Lock`?               | Async mutual exclusion                      |
| What is `asyncio.Queue`?              | Async producer-consumer queue               |
| What is `asyncio.wait_for()`?         | Timeout around awaitable                    |
| What is cancellation propagation?     | Task cancellation behavior                  |
| How do you handle async exceptions?   | Awaiting tasks and exception handling       |
| Can asyncio use multiple CPU cores?   | Not through a single event loop             |

## **Advanced asyncio questions**

These are especially useful for senior interviews:

1. What happens if a synchronous blocking function is called inside an async function?
2. How does the event loop know when a network socket is ready?
3. What happens when a coroutine is cancelled?
4. How do you implement a timeout for an async API?
5. How do you limit concurrent API requests to 10?
6. How do you handle exceptions from multiple concurrent tasks?
7. What is the difference between `asyncio.gather()` and `TaskGroup`?
8. What happens if you create a task but never await it?
9. How do you gracefully shut down an event loop?
10. How do you combine asyncio with a thread pool?

### **Important coding example: Limit concurrency**

```
import asynciosemaphore = asyncio.Semaphore(10)async def fetch(url):    async with semaphore:        return await call_api(url)async def main():    results = await asyncio.gather(        *(fetch(url) for url in urls)    )    return results
```

Even if there are 1,000 URLs, at most 10 calls are inside the semaphore-protected section at once.

# **4. FastAPI and ASGI**

Very high priority for backend roles

## **Framework fundamentals**

| Question                             | Expected discussion                                             |
| ------------------------------------ | --------------------------------------------------------------- |
| What is FastAPI?                     | Modern Python API framework                                     |
| Flask vs FastAPI vs Django?          | Framework architecture and use cases                            |
| What is ASGI?                        | Asynchronous server interface                                   |
| WSGI vs ASGI?                        | Sync vs async application interface                             |
| What is Uvicorn?                     | ASGI server                                                     |
| What is Gunicorn?                    | Process manager / WSGI server, also usable with Uvicorn workers |
| What is Pydantic?                    | Data validation and serialization                               |
| What is dependency injection?        | `Depends()`                                                     |
| What is middleware?                  | Request/response processing                                     |
| What are background tasks?           | Post-response task execution                                    |
| How do you implement authentication? | JWT, OAuth2                                                     |
| How do you handle exceptions?        | Exception handlers                                              |
| How do you implement API versioning? | Routing and compatibility                                       |
| How do you implement rate limiting?  | Middleware / distributed counters                               |

## **FastAPI concurrency questions**

**Q1. How does FastAPI handle 1,000 concurrent requests?**

Expected discussion:

- Uvicorn runs an ASGI application.
- Async endpoints run as coroutines on an event loop.
- During asynchronous I/O waits, other requests can progress.
- Multiple worker processes can use multiple CPU cores.
- Sync endpoints are run in a thread pool by Starlette, rather than blocking the event loop directly.
- Actual throughput depends on CPU, connection pools, downstream services and resource limits.

**Q2. Difference between these two endpoints?**

```
@app.get("/sync")def sync_api():    return requests.get("https://example.com").text
```

```
@app.get("/async")async def async_api():    async with httpx.AsyncClient() as client:        response = await client.get("https://example.com")    return response.text
```

The first uses blocking I/O. The second uses asynchronous I/O and allows the event loop to serve other work while waiting.

**Q3. What happens if you write&#x20;**`async def`**&#x20;but use synchronous database queries?**

The synchronous database call blocks the event loop. Use an async-compatible database driver or offload the blocking operation appropriately.

**Q4. How do you handle CPU-intensive work in FastAPI?**

Use a process pool or external task queue such as Celery. Avoid performing long CPU-heavy operations directly on the event loop.

## **5. FastAPI advanced and production-level questions**

These are architecture-oriented questions that distinguish senior engineers from candidates who only know framework syntax.

1. How does FastAPI dependency injection work internally?
2. What is the lifecycle of a FastAPI request?
3. Difference between middleware and dependencies?
4. How do you implement global exception handling?
5. How do you manage database sessions per request?
6. How do you share an HTTP client across requests?
7. What are startup and shutdown events? How does lifespan work?
8. How do you implement graceful shutdown?
9. How do you handle long-running requests?
10. How do you implement distributed rate limiting?
11. How do you handle authentication and authorization?
12. How do you implement caching with Redis?
13. How do you prevent duplicate requests?
14. How do you handle connection pool exhaustion?
15. How do you scale FastAPI horizontally?

### **Important architecture question**

**Design a FastAPI service that handles 10,000 concurrent requests.**

Discuss:

- Multiple Uvicorn worker processes.
- Async endpoints and non-blocking I/O.
- Database connection pooling.
- HTTP connection pooling.
- Redis caching.
- Load balancing.
- Rate limiting.
- Backpressure and timeouts.
- Monitoring and distributed tracing.

Remember: 10,000 concurrent connections do not mean 10,000 requests should simultaneously execute database queries. Control downstream concurrency.

# **6. Advanced concurrency patterns**

These topics are worth studying beyond basic locks and asyncio.

| Topic             | Interview question                                      |
| ----------------- | ------------------------------------------------------- |
| Producer-consumer | How do you coordinate multiple producers and consumers? |
| Thread pool       | How does `ThreadPoolExecutor` manage workers?           |
| Process pool      | How are objects passed between processes?               |
| Work stealing     | How can idle workers take tasks from busy workers?      |
| Backpressure      | How do you prevent consumers from being overwhelmed?    |
| Bounded queues    | How do you limit memory usage?                          |
| Future callbacks  | How do you execute code when work completes?            |
| Cancellation      | How do you cancel pending and running tasks?            |
| Timeouts          | How do you enforce operation deadlines?                 |
| Synchronization   | How do barriers, events and conditions differ?          |
| Atomicity         | How do you avoid race conditions?                       |
| Lock contention   | How do you diagnose performance degradation?            |

## **7. Practical coding round: questions I would prioritize**

These are particularly relevant to your backend experience.

## **Concurrency coding checklist**

0 of 12 completed

0%

Implement a thread-safe counter using Lock

Implement producer-consumer using Condition

Implement a fixed-size thread pool

Implement a bounded blocking queue

Implement a task scheduler using PriorityQueue and Condition

Execute 100 async HTTP requests with maximum concurrency of 10

Implement async retry with exponential backoff

Implement timeout and cancellation for async tasks

Implement a rate limiter using asyncio.Semaphore

Run CPU-bound tasks using ProcessPoolExecutor

Propagate exceptions from worker threads to the main thread

Implement graceful shutdown of worker threads and async tasks

# **8. Most important differences to remember**

| Concepts                        | Key distinction                                            |
| ------------------------------- | ---------------------------------------------------------- |
| Thread vs Process               | Shared memory vs isolated memory                           |
| Concurrency vs Parallelism      | Overlapping progress vs simultaneous execution             |
| Lock vs RLock                   | Reentrant vs non-reentrant                                 |
| Lock vs Semaphore               | One holder vs limited N holders                            |
| Event vs Condition              | Signalling state vs waiting on a predicate                 |
| Coroutine vs Task               | Async computation vs scheduled computation                 |
| Task vs Future                  | Task executes coroutine; Future represents eventual result |
| `gather()` vs `TaskGroup`       | Aggregate awaitables vs structured task lifetime           |
| WSGI vs ASGI                    | Synchronous interface vs asynchronous-capable interface    |
| `def` vs `async def` in FastAPI | Sync endpoint vs coroutine endpoint                        |

Yes. For a **Senior Python Backend Engineer / Tech Lead interview**, concurrency is a major topic. Beyond `asyncio`, Futures, Tasks and the GIL, I would prepare the following areas.

The important thing is to understand not just Python APIs, but also race conditions, synchronization, failure handling and designing concurrent systems.

# **1. Threading and synchronization**

Very high priority

| Topic               | What you should understand     |
| ------------------- | ------------------------------ |
| `threading.Thread`  | Creating and managing threads  |
| `Lock`              | Mutual exclusion               |
| `RLock`             | Reentrant locking              |
| `Semaphore`         | Limiting concurrent access     |
| `BoundedSemaphore`  | Detecting excess releases      |
| `Condition`         | Waiting and notifying threads  |
| `Event`             | Signaling between threads      |
| `Barrier`           | Synchronizing multiple threads |
| `threading.local()` | Thread-local storage           |
| `join()`            | Waiting for thread completion  |
| Daemon threads      | Background thread lifecycle    |

**Important interview questions:**

1. What is a race condition? How do you prevent it?
2. Difference between Lock and RLock?
3. Difference between Lock and Semaphore?
4. How does Condition work internally?
5. What is a deadlock? How do you prevent it?
6. What is starvation?
7. What is thread contention?
8. What happens if an exception occurs inside a worker thread?
9. How do you gracefully shut down multiple threads?

### **Example: Race condition**

```
import threadingcounter = 0def increment():    global counter    for _ in range(100000):        counter += 1threads = [    threading.Thread(target=increment)    for _ in range(5)]for t in threads:    t.start()for t in threads:    t.join()print(counter)
```

The expected value is 500,000, but shared mutable state needs synchronization. Do not rely on the GIL to make compound operations atomic.

A safe implementation:

```
import threadingcounter = 0lock = threading.Lock()def increment():    global counter    for _ in range(100000):        with lock:            counter += 1
```

# **2. Asyncio advanced concepts**

Very high priority

You already covered coroutines, Tasks, Futures and the event loop. Now prepare:

| Topic                   | What to understand                               |
| ----------------------- | ------------------------------------------------ |
| `asyncio.gather()`      | Running multiple awaitables                      |
| `asyncio.wait()`        | Waiting with different completion conditions     |
| `asyncio.TaskGroup`     | Structured concurrency (Python 3.11+)            |
| `asyncio.create_task()` | Scheduling coroutines                            |
| `asyncio.wait_for()`    | Timeout handling                                 |
| `asyncio.timeout()`     | Timeout context manager                          |
| `asyncio.Semaphore`     | Limiting concurrent requests                     |
| `asyncio.Queue`         | Async producer-consumer                          |
| `asyncio.Lock`          | Async mutual exclusion                           |
| `asyncio.Event`         | Async signaling                                  |
| `asyncio.shield()`      | Protecting an awaitable from caller cancellation |
| `asyncio.to_thread()`   | Offloading blocking I/O functions                |

### **Example: Limit concurrent API requests**

Suppose you have 1,000 URLs but want only 10 concurrent requests.

```
import asynciosemaphore = asyncio.Semaphore(10)async def fetch(url):    async with semaphore:        print(f"Fetching {url}")        await asyncio.sleep(1)        return f"Response: {url}"async def main():    urls = [f"url-{i}" for i in range(1000)]    results = await asyncio.gather(        *(fetch(url) for url in urls)    )    print(len(results))asyncio.run(main())
```

Only 10 coroutines can be inside the semaphore-protected section at a time.

# **3. Multiprocessing and executors**

High priority

Understand how Python handles CPU-intensive work.

| Topic                     | What to understand                         |
| ------------------------- | ------------------------------------------ |
| `multiprocessing.Process` | Creating separate processes                |
| `multiprocessing.Pool`    | Managing process workers                   |
| `ProcessPoolExecutor`     | High-level process pool                    |
| `ThreadPoolExecutor`      | High-level thread pool                     |
| `Future.result()`         | Getting results and propagating exceptions |
| `Future.exception()`      | Retrieving worker exceptions               |
| `as_completed()`          | Processing tasks as they finish            |
| `map()` vs `submit()`     | Bulk execution vs individual submission    |
| IPC                       | Communication between processes            |
| Shared memory             | Sharing data across processes              |

### **Example: ThreadPoolExecutor**

```
from concurrent.futures import ThreadPoolExecutordef process_request(request_id):    return f"Processed {request_id}"with ThreadPoolExecutor(max_workers=5) as executor:    futures = [        executor.submit(process_request, i)        for i in range(10)    ]    for future in futures:        print(future.result())
```

### **Important questions**

- When would you choose a thread pool over a process pool?
- How does a process communicate with another process?
- What is serialization/pickling?
- What happens when a worker process crashes?
- How do you limit the number of pending jobs?
- How do you propagate exceptions from worker processes?

# **4. Producer-consumer pattern**

This is a very common concurrency design problem.

Imagine an application where:

- Producers receive incoming jobs.
- Consumers process jobs.
- A queue buffers jobs between them.

**Producer threads**

Generate jobs

**Thread-safe Queue**

Buffers jobs and handles synchronization

**Worker 1**

Process job

**Worker 2**

Process job

**Worker 3**

Process job

Python implementation:

```
import queueimport threadingimport timejob_queue = queue.Queue(maxsize=10)def producer():    for i in range(20):        job_queue.put(i)        print("Produced:", i)    for _ in range(3):        job_queue.put(None)  # Shutdown signaldef consumer():    while True:        job = job_queue.get()        try:            if job is None:                return            print("Processing:", job)            time.sleep(1)        finally:            job_queue.task_done()producer_thread = threading.Thread(target=producer)consumers = [    threading.Thread(target=consumer)    for _ in range(3)]producer_thread.start()for t in consumers:
```

Important concepts:

- Bounded vs unbounded queues.
- Backpressure.
- Blocking vs non-blocking queue operations.
- Poison pills / shutdown signals.
- Graceful worker shutdown.
- Handling failed jobs and retries.

# **5. Deadlocks, race conditions and synchronization problems**

These concepts are frequently tested through coding exercises.

| Problem            | Meaning                                     | Typical prevention               |
| ------------------ | ------------------------------------------- | -------------------------------- |
| Race condition     | Result depends on execution timing          | Locks / atomic operations        |
| Deadlock           | Threads wait forever for each other         | Consistent lock ordering         |
| Starvation         | A thread never gets sufficient resources    | Fair scheduling                  |
| Livelock           | Threads keep reacting but make no progress  | Backoff / coordination           |
| Priority inversion | Low-priority task blocks high-priority task | Priority inheritance or redesign |
| Lost update        | Concurrent updates overwrite one another    | Locking / transactions           |

### **Classic deadlock example**

```
import threadinglock_a = threading.Lock()lock_b = threading.Lock()def task1():    with lock_a:        with lock_b:            print("Task 1")def task2():    with lock_b:        with lock_a:            print("Task 2")
```

Potential problem:

- Thread 1 acquires `lock_a`.
- Thread 2 acquires `lock_b`.
- Thread 1 waits for `lock_b`.
- Thread 2 waits for `lock_a`.

Neither can proceed.

**Solution:** Always acquire locks in a consistent order.

# **6. Advanced concepts often missed**

These can distinguish a senior candidate from someone who knows only basic threading.

| Topic                    | Why it matters                                                 |
| ------------------------ | -------------------------------------------------------------- |
| Structured concurrency   | Managing child tasks and their lifetimes                       |
| Cancellation propagation | Handling interrupted operations safely                         |
| Timeouts                 | Preventing indefinite waiting                                  |
| Backpressure             | Preventing consumers from being overwhelmed                    |
| Context variables        | Maintaining request context across async execution             |
| Thread safety            | Safely sharing objects                                         |
| Reentrancy               | Whether code can safely be entered again                       |
| Cooperative scheduling   | Understanding when async tasks yield                           |
| Work stealing            | Load balancing between worker queues                           |
| Graceful shutdown        | Completing or cancelling in-flight work                        |
| Bounded concurrency      | Controlling resource consumption                               |
| Free-threaded Python     | Understanding newer CPython builds without the traditional GIL |

For example, `contextvars` is useful in an asynchronous web server to propagate request IDs, trace IDs and other request-scoped information without manually passing them through every function.

# **7. Most important concurrency coding problems**

I would practise these in this order:

| Priority | Coding problem                    | Concepts tested              |
| -------- | --------------------------------- | ---------------------------- |
| 1        | Thread-safe counter               | Lock                         |
| 2        | Producer-consumer                 | Queue, Condition             |
| 3        | Rate limiter                      | Lock, time, synchronization  |
| 4        | Thread pool implementation        | Worker lifecycle, queue      |
| 5        | Task scheduler                    | Heap, Condition, concurrency |
| 6        | Concurrent API calls with a limit | asyncio, Semaphore           |
| 7        | Async producer-consumer           | asyncio.Queue                |
| 8        | Thread-safe LRU cache             | Lock, data structures        |
| 9        | Concurrent file downloader        | ThreadPoolExecutor           |
| 10       | Graceful worker shutdown          | Events, cancellation         |

# **8. My recommended preparation priority**

For your senior backend interviews, I would prioritize:

1. **Threading:** Lock, RLock, Condition, Semaphore, Event.
2. **Asyncio:** Event loop, Task, Future, gather, TaskGroup, cancellation.
3. **Executors:** ThreadPoolExecutor vs ProcessPoolExecutor.
4. **Synchronization:** Race conditions, deadlocks, starvation.
5. **Design patterns:** Producer-consumer, rate limiter, task scheduler.
6. **Advanced:** Backpressure, contextvars, graceful shutdown, GIL.

A particularly important distinction to remember:

- `threading.Lock` synchronizes OS threads.
- `asyncio.Lock` synchronizes coroutines running on an event loop; it is not thread-safe.
- `threading.Condition` and `asyncio.Condition` serve similar purposes but belong to different concurrency models.