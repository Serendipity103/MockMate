---
category: Python
tags: [asyncio, 并发控制, Semaphore, gather]
difficulty: 难
---

## 在asyncio中如何进行并发控制？Semaphore、gather和wait有什么区别？

在高并发异步编程中，需要控制并发数量、协调多个协程的执行。请详细说明 `asyncio.Semaphore`、`asyncio.gather()` 和 `asyncio.wait()` 的使用方式和区别。

### 参考答案

在异步编程中，并发控制是确保系统稳定性和资源安全的关键技术。asyncio提供了多种工具来管理并发协程的执行。

`asyncio.Semaphore`（信号量）用于限制同时运行的协程数量。它维护一个内部计数器，`acquire()` 获取许可（计数减1），`release()` 释放许可（计数加1）。当计数为零时，后续的 `acquire()` 会阻塞直到有许可释放。这在需要限制并发请求数（如API限流、数据库连接池）时非常有用。

```python
import asyncio

async def fetch_with_limit(url, semaphore):
    async with semaphore:  # 获取许可
        print(f"获取 {url}")
        await asyncio.sleep(1)
        return f"结果-{url}"

async def main():
    semaphore = asyncio.Semaphore(3)  # 最多同时3个并发
    urls = [f"url-{i}" for i in range(10)]
    tasks = [fetch_with_limit(url, semaphore) for url in urls]
    results = await asyncio.gather(*tasks)
    print(results)
```

`asyncio.gather()` 用于并发运行多个协程，并按输入顺序收集结果。它返回一个聚合的Future，当所有协程完成时，结果是一个按输入顺序排列的列表。`gather` 的关键特性是默认情况下任何一个协程抛出异常，整个 `gather` 会立即传播异常。可以通过 `return_exceptions=True` 参数改变这一行为，使异常作为结果返回而非传播。

```python
results = await asyncio.gather(coro1, coro2, coro3)
# results = [result1, result2, result3] 按输入顺序

results = await asyncio.gather(coro1, coro2, coro3, return_exceptions=True)
# 即使某协程抛异常，也会以 Exception 对象形式出现在结果列表中
```

`asyncio.wait()` 提供了更细粒度的控制。它接收一组协程/Task，返回两个集合：已完成和未完成。与 `gather` 不同，`wait` 不返回结果，而是返回Task对象，需要手动获取结果。`wait` 支持通过 `return_when` 参数控制返回时机：`FIRST_COMPLETED`（任一完成）、`FIRST_EXCEPTION`（任一异常）、`ALL_COMPLETED`（全部完成，默认）。

```python
done, pending = await asyncio.wait(
    tasks,
    return_when=asyncio.FIRST_COMPLETED
)
for task in done:
    result = task.result()
    print(result)

# 取消未完成的任务
for task in pending:
    task.cancel()
```

`gather` 与 `wait` 的核心区别在于：`gather` 关注结果收集，按顺序返回结果，异常处理更直接；`wait` 关注执行状态控制，提供更灵活的返回时机和取消控制，但不自动收集结果。在实际开发中，如果需要简单的并发+结果收集，用 `gather`；如果需要复杂的控制流（如超时取消、第一批完成后取消其余），用 `wait`。此外，`asyncio.TaskGroup`（Python 3.11+）提供了结构化并发的新方式，自动处理异常传播和任务取消。

### 考查要点

- `Semaphore` 限制并发数量的原理和 `async with` 用法
- `gather` 按序收集结果与 `return_exceptions` 异常处理
- `wait` 的 `FIRST_COMPLETED`/`FIRST_EXCEPTION`/`ALL_COMPLETED` 返回策略
- `gather` 与 `wait` 的核心区别（结果收集 vs 状态控制）
- `TaskGroup`（3.11+）结构化并发的新范式
