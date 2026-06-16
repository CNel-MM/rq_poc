import sys
from redis import Redis

r = Redis(decode_responses=True)
last_id = "0"

print("Listening for events — Ctrl-C to stop")
try:
    while True:
        results = r.xread({"events": last_id}, block=0)
        for _stream, messages in results:
            for msg_id, data in messages:
                print(f"consumed [{msg_id}] value={data['value']}")
                last_id = msg_id
except KeyboardInterrupt:
    sys.exit(0)
