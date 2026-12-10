# Decision Rule: Sequential, Threads, or Processes

## Rules

1. **Simple or one-step-after-another work:** use plain sequential code. It is the easiest to read and debug, and extra complexity buys nothing.

2. **Many independent blocking I/O calls (like the slow HTTP service):** try threads (or async). The program spends its time waiting, and while one call waits, the others can run.

3. **More CPU power for pure Python loops (like the counting test):** look at multiple processes (multiprocessing). The GIL lets only one thread run Python code at a time, so threads don't help. Each process has its own interpreter and can use its own core. Implementing this is out of scope for now.

## Evidence

| Test | Sequential | Threaded |
|---|---|---|
| HTTP calls, slow service (3 calls) | 3.09 s | ~1 s expected (add measured time) |
| CPU counting, n = 50,000,000 (3 runs) | 2.06 s | 2.03 s |

## Takeaway

Threads help when the program is waiting. They don't help when the program is computing.