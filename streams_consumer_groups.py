"""
Demonstrates Redis Streams consumer groups with 2 consumers sharing a stream.
Each message is delivered to only one consumer — they divide the work.
"""
import threading
import time
import random
from redis import Redis
from redis.exceptions import ResponseError

STREAM = "events"
GROUP = "demo-group"


def ensure_group(r):
    try:
        r.xgroup_create(STREAM, GROUP, id="$", mkstream=True)
    except ResponseError as e:
        if "BUSYGROUP" not in str(e):
            raise


def consumer(name, r):
    while True:
        results = r.xreadgroup(GROUP, name, {STREAM: ">"}, count=1, block=1000)
        if not results:
            break
        for _stream, messages in results:
            for msg_id, data in messages:
                print(f"[{name}] ✓ [{msg_id}] value={data['value']}")
                r.xack(STREAM, GROUP, msg_id)


def main():
    r = Redis(decode_responses=True)
    ensure_group(r)

    t_c1 = threading.Thread(target=consumer, args=("consumer-1", r))
    t_c2 = threading.Thread(target=consumer, args=("consumer-2", r))

    t_c1.start()
    t_c2.start()

    t_c1.join()
    t_c2.join()

    print("\nDone — each message was handled by exactly one consumer.")


if __name__ == "__main__":
    main()
