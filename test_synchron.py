import requests
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
import redis
URL = "http://127.0.0.1:1000/process"
N_REQUESTS = [10, 50, 100]   # последовательные тесты
PARALLEL = 20                # параллельный тест (желательно)

def send_request(i):
    start = time.time()
    resp = requests.post(URL, json={"request_id": i})
    end = time.time()
    return end - start, resp.status_code


def sequential_test(n):
    times = []
    start_all = time.time()
    for i in range(n):
        t, code = send_request(i)
        times.append(t)
    total = time.time() - start_all
    avg = statistics.mean(times)
    return total, avg, times

def parallel_test(n_workers, n_requests):
    times = []
    start_all = time.time()
    with ThreadPoolExecutor(max_workers=n_workers) as executor:
        futures = [executor.submit(send_request, i) for i in range(n_requests)]
        for future in as_completed(futures):
            t, code = future.result()
            times.append(t)
    total = time.time() - start_all
    avg = statistics.mean(times)
    return total, avg, times


print("=== Синхронный API ===")

for n in N_REQUESTS:
    total, avg, _ = sequential_test(n)
    print(f"Последовательно {n}: total={total:.2f}s, avg_response={avg:.3f}s")
    

total_p, avg_p, _ = parallel_test(20, 20)
print(f"Параллельно 20 запросов (workers=20): total={total_p:.2f}s, avg_response={avg_p:.3f}s")


print("Broker API")
URL = "http://127.0.0.1:1000/process_broker"
r = redis.Redis(host='127.0.0.1', port=6379, db=0, decode_responses=True)
for n in N_REQUESTS:
    r.set("tasks_completed", 0)
    start = time.time()
    total, avg, _ = sequential_test(n)
    print(f"Последовательно  {n}: total response={total:.2f}s, avg_response={avg:.3f}s")
    while int(r.get("tasks_completed") or 0) < n:
        time.sleep(0.1)
    global_total = time.time() - start
    print(f"ОБЩЕЕ ВРЕМЯ (API + Воркер): {global_total:.2f}s\n")

r.set("tasks_completed", 0)
start = time.time()
total_p, avg_p, _ = parallel_test(20, 20)
print(f"Параллельно 20 запросов (workers=20): total api response={total_p:.2f}s, avg_response={avg_p:.3f}s")
while int(r.get("tasks_completed") or 0) < 20:
    time.sleep(0.1)
global_total = time.time() - start
print(f"ОБЩЕЕ ВРЕМЯ (API + Воркер): {global_total:.2f}s\n")