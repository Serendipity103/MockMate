---
category: Python
tags: [asyncio, 协程, async/await]
difficulty: 中
---

## 什么是协程？async/await的基本用法是什么？

请解释Python中协程（coroutine）的概念，`async def` 和 `await` 的用法，以及协程与线程、进程的区别。

### 参考答案

协程是一种轻量级的并发编程方式，它允许在单线程内通过协作式调度实现并发执行。Python从3.5开始引入了 `async`/`await` 语法来定义和使用协程。

协程与线程、进程的主要区别在于调度方式。进程是操作系统调度的独立执行单元，拥有独立的内存空间，创建开销大。线程是进程内的执行单元，由操作系统抢占式调度，线程间共享内存但需要处理同步问题。协程运行在单线程内，由用户态的异步框架（如asyncio）通过事件循环进行协作式调度，切换由协程主动让出（`await`）触发，开销极小。

在Python中，使用 `async def` 定义协程函数，调用协程函数返回一个协程对象（coroutine object），协程对象需要被事件循环调度才能执行。`await` 用于等待一个可等待对象（awaitable）完成，同时将控制权交还给事件循环，允许其他协程执行。

```python
import asyncio

async def fetch_data(url):
    print(f"开始获取 {url}")
    await asyncio.sleep(1)  # 模拟异步IO操作
    print(f"完成获取 {url}")
    return f"数据来自 {url}"

async def main():
    # 串行执行
    result1 = await fetch_data("url1")
    result2 = await fetch_data("url2")

    # 并发执行
    results = await asyncio.gather(
        fetch_data("url1"),
        fetch_data("url2"),
        fetch_data("url3")
    )
    print(results)

asyncio.run(main())
```

`asyncio.run()` 是Python 3.7+提供的便捷入口，它创建事件循环、运行协程并关闭事件循环。在3.7之前，需要手动创建事件循环：`loop = asyncio.get_event_loop(); loop.run_until_complete(coro)`。

协程的核心优势在于IO密集型场景的高效并发。由于协程切换不涉及操作系统上下文切换，单线程可以轻松管理数万个并发连接，非常适合网络请求、数据库查询、文件IO等场景。但协程也有局限：协程中不能直接使用阻塞型操作（如 `time.sleep()`、同步的 `requests.get()`），否则会阻塞整个事件循环；CPU密集型任务也不会因协程而自动并行。

使用协程时需注意"传染性"——一旦使用了async/await，整个调用链都需要是异步的，这也意味着同步和异步代码不能简单混用，需要使用 `asyncio.to_thread()` 或 `loop.run_in_executor()` 来桥接。

### 考查要点

- 协程是单线程协作式调度，与线程/进程抢占式调度的区别
- `async def` 定义协程函数，调用返回协程对象
- `await` 让出控制权的机制
- `asyncio.run()` 和 `asyncio.gather()` 的基本用法
- 协程在IO密集型场景的优势和阻塞调用的限制
