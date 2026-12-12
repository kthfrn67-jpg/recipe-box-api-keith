import asyncio
import time

import httpx

URL = "http://localhost:5001/nutrition/eggs"


async def main():
    async with httpx.AsyncClient() as client:
        # Sequential awaits
        start = time.perf_counter()
        r1 = await client.get(URL)
        r2 = await client.get(URL)
        r3 = await client.get(URL)
        end = time.perf_counter()
        print("Statuses:", r1.status_code, r2.status_code, r3.status_code)
        print(f"Total time for 3 awaits: {end - start:.2f} seconds")

        # Concurrent with gather
        urls = [URL, URL, URL]
        start = time.perf_counter()
        tasks = [client.get(url) for url in urls]
        responses = await asyncio.gather(*tasks)
        end = time.perf_counter()
        print("Statuses:", [r.status_code for r in responses])
        print(f"Total time for 3 gathered calls: {end - start:.2f} seconds")


if __name__ == "__main__":
    asyncio.run(main())