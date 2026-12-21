
import heapq
import threading
import time
import uuid

from dataclasses import dataclass, field
from enum import Enum


class TaskStatus(Enum):
    SCHEDULED = "SCHEDULED"
    READY = "READY"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


@dataclass
class Task:
    task_id: str
    func: object
    args: tuple = ()
    kwargs: dict = field(default_factory=dict)

    priority: int = 5
    max_retries: int = 3
    retry_backoff: float = 1.0
    max_backoff: float = 60.0

    status: TaskStatus = TaskStatus.SCHEDULED
    attempts: int = 0
    scheduled_at: float = 0.0
    result: object = None
    error: str = None
    history: list = field(default_factory=list)

    # Invalidates stale heap entries after cancellation/rescheduling.
    version: int = 0


class TaskScheduler:

    def __init__(self, worker_count=4):
        self.lock = threading.RLock()
        self.condition = threading.Condition(self.lock)

        self.tasks = {}

        # (scheduled_at, sequence, task_id, version)
        self.delayed_heap = []

        # (priority, sequence, task_id, version)
        self.ready_heap = []

        self.sequence = 0
        self.worker_count = worker_count

        self.accepting = True
        self.stopping = False
        self.unfinished = 0

        self.dispatcher = threading.Thread(
            target=self._dispatch_loop,
            name="task-dispatcher"
        )
        self.workers = [
            threading.Thread(
                target=self._worker_loop,
                name="worker-" + str(i)
            )
            for i in range(worker_count)
        ]

        self.dispatcher.start()

        for worker in self.workers:
            worker.start()

    def _next_sequence(self):
        self.sequence += 1
        return self.sequence

    def submit(
        self,
        func,
        args=(),
        kwargs=None,
        priority=5,
        delay=0,
        max_retries=3,
        retry_backoff=1.0,
        max_backoff=60.0,
        task_id=None
    ):
        if kwargs is None:
            kwargs = {}

        if delay < 0 or max_retries < 0:
            raise ValueError("Invalid delay or retry count")

        if retry_backoff < 0 or max_backoff < 0:
            raise ValueError("Invalid backoff")

        with self.condition:
            if not self.accepting:
                raise RuntimeError("Scheduler is shutting down")

            task_id = task_id or str(uuid.uuid4())

            if task_id in self.tasks:
                raise ValueError("Duplicate task ID")

            task = Task(
                task_id=task_id,
                func=func,
                args=args,
                kwargs=kwargs,
                priority=priority,
                max_retries=max_retries,
                retry_backoff=retry_backoff,
                max_backoff=max_backoff,
                scheduled_at=time.monotonic() + delay
            )

            task.history.append(("SUBMITTED", time.time()))

            self.tasks[task_id] = task
            self.unfinished += 1

            self._schedule_locked(task)
            self.condition.notify_all()

            return task_id

    def _schedule_locked(self, task):
        task.version += 1
        seq = self._next_sequence()

        task.status = TaskStatus.SCHEDULED

        heapq.heappush(
            self.delayed_heap,
            (
                task.scheduled_at,
                seq,
                task.task_id,
                task.version
            )
        )

        task.history.append(("SCHEDULED", time.time()))

    def _dispatch_loop(self):
        while True:
            with self.condition:

                if self.stopping:
                    return

                now = time.monotonic()

                while self.delayed_heap:
                    run_at, seq, task_id, version = (
                        self.delayed_heap[0]
                    )

                    task = self.tasks.get(task_id)

                    # Discard stale entries.
                    if (
                        task is None or
                        task.version != version or
                        task.status != TaskStatus.SCHEDULED
                    ):
                        heapq.heappop(self.delayed_heap)
                        continue

                    if run_at > now:
                        break

                    heapq.heappop(self.delayed_heap)

                    task.status = TaskStatus.READY
                    task.history.append(("READY", time.time()))

                    heapq.heappush(
                        self.ready_heap,
                        (
                            task.priority,
                            self._next_sequence(),
                            task.task_id,
                            task.version
                        )
                    )

                self.condition.notify_all()

                if self.delayed_heap:
                    next_run = self.delayed_heap[0][0]
                    timeout = max(0, next_run - time.monotonic())
                else:
                    timeout = None

                self.condition.wait(timeout=timeout)

    def _worker_loop(self):
        while True:
            with self.condition:
                while not self.ready_heap and not self.stopping:
                    self.condition.wait()

                if self.stopping:
                    return

                _, _, task_id, version = heapq.heappop(
                    self.ready_heap
                )

                task = self.tasks.get(task_id)

                if (
                    task is None or
                    task.version != version or
                    task.status != TaskStatus.READY
                ):
                    continue

                task.status = TaskStatus.RUNNING
                task.attempts += 1
                task.history.append(("RUNNING", time.time()))

            # Execute outside the lock.
            try:
                result = task.func(*task.args, **task.kwargs)

                with self.condition:
                    task.result = result
                    task.status = TaskStatus.COMPLETED
                    task.history.append(("COMPLETED", time.time()))

                    self.unfinished -= 1
                    self.condition.notify_all()

            except Exception as exc:
                with self.condition:
                    task.error = repr(exc)
                    task.history.append(("FAILED_ATTEMPT", time.time()))

                    if task.attempts <= task.max_retries:
                        # Exponential backoff with a maximum.
                        backoff = min(
                            task.retry_backoff *
                            (2 ** (task.attempts - 1)),
                            task.max_backoff
                        )

                        task.scheduled_at = (
                            time.monotonic() + backoff
                        )

                        self._schedule_locked(task)

                    else:
                        task.status = TaskStatus.FAILED
                        task.history.append(("TERMINAL_FAILURE", time.time()))

                        self.unfinished -= 1

                    self.condition.notify_all()

    def cancel(self, task_id):
        with self.condition:
            task = self.tasks.get(task_id)

            if task is None:
                return False

            if task.status not in (
                TaskStatus.SCHEDULED,
                TaskStatus.READY
            ):
                return False

            task.status = TaskStatus.CANCELLED
            task.version += 1
            task.history.append(("CANCELLED", time.time()))

            self.unfinished -= 1
            self.condition.notify_all()

            return True

    def get_task(self, task_id):
        with self.lock:
            task = self.tasks.get(task_id)

            if task is None:
                return None

            return {
                "task_id": task.task_id,
                "status": task.status.value,
                "priority": task.priority,
                "attempts": task.attempts,
                "result": task.result,
                "error": task.error,
                "history": list(task.history)
            }

    def shutdown(self, wait=True):
        with self.condition:
            self.accepting = False

            if not wait:
                # Cancel all pending and ready tasks.
                for task in self.tasks.values():
                    if task.status in (
                        TaskStatus.SCHEDULED,
                        TaskStatus.READY
                    ):
                        task.status = TaskStatus.CANCELLED
                        task.version += 1
                        task.history.append(
                            ("CANCELLED", time.time())
                        )
                        self.unfinished -= 1

            else:
                # Allow all accepted work to finish.
                while self.unfinished > 0:
                    self.condition.wait()

            self.stopping = True
            self.condition.notify_all()

        if wait:
            self.dispatcher.join()

            for worker in self.workers:
                worker.join()
