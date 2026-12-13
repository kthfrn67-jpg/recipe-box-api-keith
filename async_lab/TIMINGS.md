# Synchronous baseline timings (slow-service on port 5001)

1 call to /nutrition/eggs: ~1.08 seconds
3 calls to /nutrition/eggs: ~3.09 seconds
5 calls to /nutrition/eggs: ~5.22 seconds

3 gathered calls with wait_for timeout=2: ~1.02 seconds (all 200)
3 gathered calls with wait_for timeout=0.5: ~0.50 seconds (all "timed out")

## gather vs Promise.all

`asyncio.gather` is similar to JavaScript's `Promise.all`: both take several
async jobs, let their waits overlap, and give back all the results together
once every job has finished. The big difference is when work starts. In
JavaScript, calling an async function starts it right away, so the Promise is
already running before `Promise.all` sees it. In Python, calling an `async def`
only creates a coroutine object, and nothing runs until `gather` (or `await`,
or `create_task`) hands it to the event loop.