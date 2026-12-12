import asyncio
import time

async def get_number():
    print("running get_number")
    return 42

async def use_number():
    print("in use_number, before await")
    value = await get_number()
    print("in use_number, after await, value is:", value)

async def other_work():
    print("doing other work")
    await asyncio.sleep(3)
    #time.sleep(1)  # Simulate blocking work
    # RULE: One blocking call like time.sleep in async code
    # will block all coroutines on this event loop until it finishes.
    print("done with other work")

async def main():
    start = time.perf_counter()

    await use_number()
    await other_work()

    end = time.perf_counter()
    print(f"Total time: {end - start:.2f} seconds")


asyncio.run(main())
