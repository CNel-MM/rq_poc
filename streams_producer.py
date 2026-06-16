import os
import time
import random
from redis import Redis

r = Redis.from_url(os.environ.get("REDIS_URL", "redis://localhost:6379"), decode_responses=True)

while True:
    value = round(random.uniform(20.0, 100.0), 2)
    msg_id = r.xadd("events", {"value": str(value)})
    print(f"produced [{msg_id}] value={value}")
    time.sleep(3)
