import redis
import json
import time


r = redis.Redis(host='127.0.0.1', port=6379, db=0, decode_responses=True)

print("Начинаю работу. Жду задачи.")

while True:

    queue_name, task_data_json = r.brpop("task_queue")
    task_data = json.loads(task_data_json)
    p = time.time()
    time.sleep(2)
    r.incr("tasks_completed")