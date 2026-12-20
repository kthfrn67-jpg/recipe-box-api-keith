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

# Timings: GET /recipes/nutrition-summary

Three calls to the slow service (eggs, flour, butter), about 1 s each.

| Version | Time |
|---|---|
| Sequential (sync httpx, one call after another) | ~X.XX s (fill in your measured value) |
| Async concurrent, service up (asyncio.gather) | 1.02 s |
| Async with fallbacks, service down | 0.05 s |

Measured with: curl -s -w "\n%{time_total}\n" http://127.0.0.1:5000/recipes/nutrition-summary
Per-call timeout: 1.2 s. Failed calls return {"status": "fallback", "reason": ...}.