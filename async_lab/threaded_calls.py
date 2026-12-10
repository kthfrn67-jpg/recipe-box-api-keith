import threading
import time

import httpx

URL = "http://127.0.0.1:5001/nutrition/eggs"
N = 3


def do_one_call(label):
    call_start = time.perf_counter()
    response = httpx.get(URL)
    call_time = time.perf_counter() - call_start
    print(f"{label}: status {response.status_code}, {call_time:.2f} seconds")


start = time.perf_counter()

threads = []
for i in range(1, N + 1):
    t = threading.Thread(target=do_one_call, args=(f"Call {i}",))
    threads.append(t)

for t in threads:
    t.start()

for t in threads:
    t.join()

end = time.perf_counter()
print(f"Total time for {N} threaded calls: {end - start:.2f} seconds")
