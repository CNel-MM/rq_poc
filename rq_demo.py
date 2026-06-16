import time
from redis import Redis
from rq import Queue

from my_tasks import add


def main():
    redis_conn = Redis()
    q = Queue(connection=redis_conn)

    job1 = q.enqueue(add, 10, 20, 5)
    job2 = q.enqueue(add, 3, 7, 2)
    print(f"Enqueued jobs: {job1.id}, {job2.id}")
    print("Waiting for results...")

    while not (job1.is_finished and job2.is_finished):
        time.sleep(1)
        job1.refresh()
        job2.refresh()

        if job1.is_finished:
            print(f"add(10, 20) = {job1.return_value()}")

        if job2.is_finished:
            print(f"add(3, 7) = {job2.return_value()}")

    print("All done!")


if __name__ == "__main__":
    main()
