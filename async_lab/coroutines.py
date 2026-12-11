import asyncio

async def get_number():
    print("running get_number")
    return 42

async def use_number():
    print("in use_number, before await")
    value = await get_number()
    print("in use_number, after await, value is:", value)

async def main():
    await use_number()

asyncio.run(main())
