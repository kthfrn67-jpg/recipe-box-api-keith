import httpx
import time

start = time.perf_counter()

for i in range(1, 6):
    call_start = time.perf_counter()
    response = httpx.get("http://127.0.0.1:5001/nutrition/eggs")
    call_time = time.perf_counter() - call_start
    print(f"Call {i} : status {response.status_code},  {call_time:.2f} seconds")

print("Raw text:", response.text[:200])


end = time.perf_counter()
print(f"Total time for 5 calls: {end - start:.2f} seconds")
