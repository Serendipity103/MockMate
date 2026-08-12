---
category: Python
tags: [多进程, 多线程, 并发, 性能优化]
difficulty: 难
---

## Python中多进程和多线程应该如何选择？如何实现？

Python中由于GIL的存在，多线程和多进程的选择尤为重要。请详细对比两者，并给出具体的实现代码和使用建议。

### 参考答案

在Python中，多线程和多进程的选择主要取决于任务是IO密集型还是CPU密集型。理解两者的区别和正确使用方式对于编写高效并发程序至关重要。

**多线程（threading）：**

多线程适用于IO密集型任务——网络请求、文件IO、数据库查询等。虽然GIL限制了CPU并行，但在IO等待期间GIL会释放，允许其他线程执行，从而实现IO并发。多线程的优点是共享内存、通信简单（直接通过共享变量）、创建开销小；缺点是受GIL限制无法CPU并行、需要线程同步（锁）来保护共享数据。

```python
import threading
import time

def fetch_url(url):
    # 模拟IO操作
    time.sleep(1)
    print(f"完成: {url}")

urls = ["url1", "url2", "url3", "url4"]

# 方式1: 手动创建线程
threads = []
for url in urls:
    t = threading.Thread(target=fetch_url, args=(url,))
    t.start()
    threads.append(t)
for t in threads:
    t.join()

# 方式2: 使用线程池 (推荐)
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=4) as executor:
    results = list(executor.map(fetch_url, urls))
```

**多进程（multiprocessing）：**

多进程适用于CPU密集型任务——数值计算、图像处理、数据转换等。每个进程有独立的Python解释器和GIL，可以真正并行利用多核CPU。多进程的优点是真正的CPU并行、进程间内存隔离更安全；缺点是创建开销大、进程间通信复杂（需通过Queue、Pipe、Manager等）、内存不共享。

```python
from multiprocessing import Pool, Process
import time

def cpu_bound_task(n):
    # 模拟CPU密集型计算
    total = 0
    for i in range(10**7):
        total += i ** 2
    return total

# 方式1: 使用进程池 (推荐)
if __name__ == '__main__':
    with Pool(processes=4) as pool:
        results = pool.map(cpu_bound_task, range(4))
        print(results)

# 方式2: 手动创建进程
if __name__ == '__main__':
    processes = []
    for i in range(4):
        p = Process(target=cpu_bound_task, args=(i,))
        p.start()
        processes.append(p)
    for p in processes:
        p.join()
```

**选择指南：**

| 场景 | 推荐方案 | 原因 |
|------|---------|------|
| IO密集型（网络/文件/DB） | 多线程 或 asyncio | GIL在IO期间释放，多线程开销小 |
| CPU密集型（计算/处理） | 多进程 | 绕过GIL实现真正并行 |
| 混合型 | 多进程+多线程 | 进程内多线程处理IO |
| 大量IO并发（>1000） | asyncio | 协程开销最小 |

**`concurrent.futures` 统一接口：**

`concurrent.futures` 提供了统一的 `Executor` 接口，`ThreadPoolExecutor` 和 `ProcessPoolExecutor` 的API几乎一致，便于切换：

```python
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

# IO密集型用线程池
with ThreadPoolExecutor(max_workers=20) as executor:
    results = list(executor.map(io_task, data))

# CPU密集型用进程池
with ProcessPoolExecutor(max_workers=4) as executor:
    results = list(executor.map(cpu_task, data))
```

**注意事项：**

第一，多进程必须在 `if __name__ == '__main__':` 中启动，否则在Windows上会因模块重复导入导致无限递归。第二，进程间通信应使用 `multiprocessing.Queue`（线程安全）而非 `queue.Queue`（仅同进程内线程安全）。第三，多进程序列化参数必须可pickle，lambda函数无法跨进程传递。第四，线程/进程数不是越多越好——线程数应与IO并发需求匹配，进程数应与CPU核心数匹配（`os.cpu_count()`）。

第五，Python 3.2+引入了 `concurrent.futures`，Python 3.11+引入了 `asyncio.TaskGroup`，这些都简化了并发编程。对于大多数应用，推荐优先使用高层接口（`ThreadPoolExecutor`、`ProcessPoolExecutor`），而非直接操作 `threading.Thread` 和 `multiprocessing.Process`。

### 考查要点

- 多线程适合IO密集型、多进程适合CPU密集型的选择原则
- GIL对多线程的限制——IO期间释放GIL但CPU计算不释放
- `concurrent.futures` 统一的 `Executor` 接口
- 多进程的 `if __name__ == '__main__'` 要求和pickle序列化限制
- 线程/进程数应根据IO并发需求和CPU核心数合理配置
