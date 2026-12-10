import threading
import time


def cpu_work(n):
    total = 0
    for i in range(n):
        total += i
    return total


if __name__ == "__main__":
    n = 50_000_000
    runs = 3

    start = time.perf_counter()

    threads = [threading.Thread(target=cpu_work, args=(n,)) for _ in range(runs)]

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    end = time.perf_counter()

    print(f"n = {n:,}")
    print(f"Total time for {runs} threaded CPU runs: {end - start:.2f} seconds")
    