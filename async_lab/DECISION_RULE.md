# Decision Rule: Sequential, Threads, Async, or Processes

## Rules

1. **Simple or one-step-after-another work:** use plain sequential code. It is the easiest to read and debug. I should not add async just because I can. Writing `async`/`await` alone did not speed up my 3 calls (3.05 s vs 3.10 s sync).

2. **A single call, or calls that depend on each other:** don't bother with async HTTP. With nothing to overlap, there is nothing to gain.

3. **Many independent blocking I/O calls (like the slow HTTP service):** use async with `asyncio.gather` (or threads). The program spends its time waiting, so the waits can overlap. My 3-call test dropped from ~3.1 s to ~1.0 s.

4. **More CPU power for pure Python loops (like the counting test):** look at multiple processes. The GIL lets only one thread run Python code at a time, so threads and async don't help. Implementing this is out of scope for now.

5. **Never put a blocking call like `time.sleep` inside async code.** It blocks every coroutine on the event loop.

## Evidence

| Test | Sequential | Concurrent |
|---|---|---|
| 3 HTTP calls, sync vs threads | 3.10 s | 1.09 s |
| 3 HTTP calls, async awaited in a row vs `gather` | 3.05 s | 1.02 s |
| CPU counting, n = 50,000,000, 3 runs | 2.06 s | 2.03 s (threads) |

## Takeaway

Overlapping helps when the program is waiting. It doesn't help when the program is computing. Async only pays off when the waits actually run together.

# Slow service hase been retired
