---
category: Python
tags: [asyncio, 异步迭代器, async for, async生成器]
difficulty: 中
---

## 什么是异步迭代器？async for和async with的用法是什么？

Python 3.5+引入了异步迭代器和异步上下文管理器。请解释 `async for` 和 `async with` 的原理，并给出异步生成器的实现示例。

### 参考答案

异步迭代器和异步上下文管理器是asyncio生态中的重要特性，它们允许在异步环境中进行迭代和资源管理。

异步迭代器需要实现 `__aiter__()` 和 `__anext__()` 两个方法。`__aiter__` 返回迭代器自身，`__anext__` 返回一个可等待对象，当没有更多元素时抛出 `StopAsyncIteration` 异常。`async for` 语法会自动 `await` 每次 `__anext__()` 的返回值。

异步生成器使用 `async def` 配合 `yield` 定义，自动实现异步迭代器协议：

```python
import asyncio

async def async_range(n):
    for i in range(n):
        await asyncio.sleep(0.1)  # 模拟异步操作
        yield i

async def main():
    async for item in async_range(5):
        print(item)  # 0, 1, 2, 3, 4 (每隔0.1秒)

asyncio.run(main())
```

异步生成器的优势在于可以处理流式数据——逐个产出元素，每个元素可能涉及异步IO操作（如从数据库分批读取、从WebSocket接收消息流），而不需要等待所有数据加载完毕。

异步上下文管理器需要实现 `__aenter__()` 和 `__aexit__()` 方法，使用 `async with` 语法。与同步的 `with` 类似，`__aenter__` 在进入上下文时执行并返回资源，`__aexit__` 在退出上下文时执行清理工作。区别在于这些方法可以是协程，允许在进入/退出时执行异步操作。

```python
class AsyncDBConnection:
    async def __aenter__(self):
        self.conn = await create_connection()
        return self.conn

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.conn.close()
        return False  # 不抑制异常

async def main():
    async with AsyncDBConnection() as conn:
        data = await conn.query("SELECT * FROM users")
        print(data)
```

异步上下文管理器的典型应用场景包括：异步数据库连接管理、异步锁（`asyncio.Lock`）、异步文件IO、网络连接池管理等。`asyncio.timeout()`（Python 3.11+）也使用异步上下文管理器来提供超时控制：

```python
async def fetch_with_timeout():
    try:
        async with asyncio.timeout(5):
            data = await slow_fetch()
            return data
    except asyncio.TimeoutError:
        print("操作超时")
```

需要注意，异步生成器在Python 3.6之前不支持 `yield` 在 `async def` 中使用，3.6之后这一限制被移除。此外，异步生成器有特殊的垃圾回收机制，在事件循环关闭时需要确保异步生成器被正确关闭（通过 `agen.aclose()`），否则可能导致资源泄漏或警告。

### 考查要点

- 异步迭代器协议（`__aiter__` 和 `__anext__`）与 `async for`
- 异步生成器（`async def` + `yield`）的简洁语法
- 异步上下文管理器（`__aenter__`/`__aexit__`）与 `async with`
- 异步生成器在流式数据处理中的应用
- 异步生成器的资源清理（`aclose()`）需求
