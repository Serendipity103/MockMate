---
category: Python
tags: [asyncio, Task, Future, 异步编程]
difficulty: 难
---

## asyncio中Task和Future有什么区别？它们的关系是什么？

在asyncio中，`Task` 和 `Future` 是两个核心概念。请解释它们的定义、区别和联系，并说明在实际开发中如何正确使用。

### 参考答案

`Future` 和 `Task` 是asyncio异步框架中状态管理的两个核心类，理解它们的关系对于深入掌握异步编程至关重要。

`Future` 是一个表示异步操作最终结果的低层对象，它有三种状态：Pending（未完成）、Done（已完成，有结果）和 Cancelled（已取消）。`Future` 本身不负责执行任何代码，它只是一个状态容器，外部代码通过 `set_result()`、`set_exception()` 来更新状态。`Future` 提供了 `add_done_callback()` 方法，允许在完成时注册回调函数。当协程 `await` 一个Future时，实际上是注册了一个完成回调，当Future的状态变为Done时协程恢复执行。

`Task` 是 `Future` 的子类，它将协程包装并调度到事件循环中执行。`Task` 的核心职责是驱动协程的执行：创建Task后，事件循环会在每次tick中调用协程的 `send()` 方法推进执行，当协程 `await` 时Task挂起，当被await的对象完成后Task恢复执行。

```python
import asyncio

async def my_coroutine():
    await asyncio.sleep(1)
    return "完成"

# Future: 手动设置结果
future = asyncio.Future()
# 在异步上下文中设置结果
async def set_future():
    await asyncio.sleep(0.5)
    future.set_result("手动设置的结果")

# Task: 自动驱动协程
async def main():
    # 创建Task（自动调度到事件循环）
    task = asyncio.create_task(my_coroutine())
    print(task)  # <Task pending>
    result = await task  # 等待Task完成
    print(result)  # "完成"

    # Task是Future的子类
    print(isinstance(task, asyncio.Future))  # True

asyncio.run(main())
```

在实际开发中，大多数情况下我们直接与 `Task` 和 `async/await` 交互，很少需要手动创建 `Future`。`asyncio.create_task()` 是创建Task的标准方式（Python 3.7+），它将协程包装为Task并加入事件循环调度。需要注意的是，`create_task()` 创建后Task并不会立即执行，它会在事件循环下一次tick时开始。如果创建了Task但没有 `await` 它（即"fire and forget"），Task可能在程序退出前未完成。

`Future` 的直接使用场景通常在与底层异步库集成时，例如自定义异步IO操作、与回调风格的异步API桥接等。`asyncio.Future` 与 `concurrent.futures.Future` 是不同的类，不能混用，但可以通过 `loop.run_in_executor()` 将后者转换为前者。

Python 3.11引入了 `asyncio.TaskGroup`，提供了比手动创建Task更安全的并发管理方式。TaskGroup会自动等待所有任务完成，如果任一任务失败，会自动取消所有其他任务，实现了结构化并发的安全保证。

### 考查要点

- `Future` 是低层状态容器，`Task` 是 `Future` 的子类
- `Task` 的核心职责是驱动协程在事件循环中的执行
- `create_task()` 创建Task后并非立即执行而是在下一tick
- `Future` 在与底层异步API桥接时的使用场景
- `asyncio.Future` 与 `concurrent.futures.Future` 的区别
