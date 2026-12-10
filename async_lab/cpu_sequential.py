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
    for _ in range(runs):
        cpu_work(n)
    end = time.perf_counter()

    print(f"n = {n:,}")
    print(f"Total time for {runs} CPU runs: {end - start:.2f} seconds")