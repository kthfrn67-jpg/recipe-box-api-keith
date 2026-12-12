import asyncio
import time


async def wait_a_bit(name: str, delay: float):
    print(f"{name} starting")
    await asyncio.sleep(delay)
    print(f"{name} done after {delay} seconds")
    return name

async def main():
    start = time.perf_counter()

    await wait_a_bit("first", 1)
    await wait_a_bit("second", 2)
    await wait_a_bit("third", 3)

    end = time.perf_counter()
    print(f"Sequential total: {end - start:.2f} seconds")

    print("\n--- now with gather ---")
    start = time.perf_counter()

    results = await asyncio.gather(
        wait_a_bit("first", 1),
        wait_a_bit("second", 2),
        wait_a_bit("third", 3),
    )

    end = time.perf_counter()
    print(f"Gather total: {end - start:.2f} seconds")
    print("Results:", results)

    print("\n--- now with tasks + gather ---")
    start = time.perf_counter()

    t1 = asyncio.create_task(wait_a_bit("first", 1))
    t2 = asyncio.create_task(wait_a_bit("second", 2))
    t3 = asyncio.create_task(wait_a_bit("third", 3))

    results_with_tasks = await asyncio.gather(t1, t2, t3)

    end = time.perf_counter()
    print(f"Tasks + gather total: {end - start:.2f} seconds")
    print("Results with tasks:", results_with_tasks)

if __name__ == "__main__":
    asyncio.run(main())