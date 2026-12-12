import asyncio
import time


async def good_worker(name):
    await asyncio.sleep(3)
    print(f"{name} done")


async def bad_worker(name):
    time.sleep(3)
    print(f"{name} done")


async def run(worker):
    start = time.perf_counter()
    await asyncio.gather(worker("A"), worker("B"))
    print(f"{worker.__name__}: {time.perf_counter() - start:.2f} seconds\n")


async def main():
    await run(good_worker)
    await run(bad_worker)


asyncio.run(main())