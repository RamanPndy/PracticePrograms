
import time
from systemdesign.task_schedular.lld import TaskScheduler, TaskStatus

def send_email(email):
    print("Sending email:", email)
    return "EMAIL_SENT"


def generate_report(report_id):
    print("Generating report:", report_id)
    return "REPORT_GENERATED"


attempt_counter = {"count": 0}


def unreliable_task():
    attempt_counter["count"] += 1

    print("Attempt:", attempt_counter["count"])

    if attempt_counter["count"] < 3:
        raise Exception("Temporary failure")

    return "SUCCESS"


scheduler = TaskScheduler(worker_count=3)

# Lower numeric value means higher priority.
task1 = scheduler.submit(
    send_email,
    args=("user@example.com",),
    priority=5
)

task2 = scheduler.submit(
    generate_report,
    args=("report-101",),
    priority=1
)

task3 = scheduler.submit(
    unreliable_task,
    priority=2,
    max_retries=3,
    retry_backoff=1
)

# Execute after 5 seconds.
task4 = scheduler.submit(
    generate_report,
    args=("report-102",),
    priority=1,
    delay=5
)

time.sleep(8)

print(scheduler.get_task(task1))
print(scheduler.get_task(task2))
print(scheduler.get_task(task3))
print(scheduler.get_task(task4))

scheduler.shutdown()
