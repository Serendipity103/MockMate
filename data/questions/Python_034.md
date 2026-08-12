---
category: Python
tags: [性能优化, cProfile, 时间复杂度, 性能分析]
difficulty: 难
---

## 如何进行Python性能优化？有哪些常用的优化策略？

请系统性地说明Python性能优化的方法和策略，从性能分析定位瓶颈到具体的优化手段，涵盖代码层面、算法层面和工具层面。

### 参考答案

Python性能优化是一个系统性工程，应遵循"先测量后优化"的原则。盲目优化不仅浪费时间，还可能使代码更复杂。正确的流程是：分析定位瓶颈→针对性优化→验证优化效果。

**性能分析与定位：**

`cProfile` 是Python标准库的性能分析工具，统计每个函数的调用次数和耗时：

```python
import cProfile

def slow_function():
    total = 0
    for i in range(1000000):
        total += i
    return total

cProfile.run('slow_function()', sort='cumulative')
# 输出每个函数的调用次数(ncalls)、总时间(tottime)、累计时间(cumtime)等
```

`timeit` 模块用于精确测量小段代码的执行时间，适合对比不同实现方案的性能：

```python
import timeit

# 对比列表推导式与map函数
t1 = timeit.timeit('[x*2 for x in range(100)]', number=10000)
t2 = timeit.timeit('list(map(lambda x: x*2, range(100)))', number=10000)
print(f"列表推导式: {t1:.4f}s, map: {t2:.4f}s")
```

**代码层面的优化策略：**

第一，使用内置函数和标准库。Python内置函数由C实现，通常比等效的Python循环快一个数量级。如 `sum()` 比 `for` 循环累加快，`sorted()` 比手写排序快。

第二，使用列表推导式代替循环 + append。列表推导式在CPython中做了优化，比显式循环快约30%-50%。

```python
# 慢
result = []
for i in range(1000):
    result.append(i ** 2)

# 快
result = [i ** 2 for i in range(1000)]
```

第三，使用生成器处理大数据。当数据量大且只需要遍历一次时，使用生成器表达式 `(x for x in data)` 替代列表推导式 `[x for x in data]`，节省内存。

第四，使用集合进行成员检查。`x in set` 是O(1)，`x in list` 是O(n)。

第五，字符串拼接使用 `join()` 而非 `+`。`+` 每次创建新字符串对象，`join` 一次完成拼接。

第六，使用局部变量。Python访问局部变量比全局变量快（局部变量通过索引访问，全局变量通过字典查找）。将频繁访问的全局变量赋值给局部变量可以提速。

**算法层面的优化：**

选择合适的数据结构和算法是根本性的优化。将O(n²)算法改为O(n log n)或O(n)的效果远大于代码层面的微优化。使用字典/集合代替列表查找，使用 `collections.deque` 代替列表的头部操作等。

**工具与扩展层面：**

第一，使用NumPy进行数值计算。NumPy的数组操作由C和Fortran实现，向量化操作比Python循环快10-100倍。

第二，使用Cython或C扩展加速热点代码。将性能关键的函数用Cython重写，可以获得接近C的执行速度。

第三，使用多进程（`multiprocessing`）或异步（`asyncio`）实现并行/并发。IO密集型任务用asyncio，CPU密集型任务用multiprocessing绕过GIL。

第四，使用缓存。`functools.lru_cache` 缓存函数结果，避免重复计算。适用于纯函数（相同输入相同输出）。

```python
from functools import lru_cache

@lru_cache(maxsize=1024)
def fib(n):
    if n < 2:
        return n
    return fib(n-1) + fib(n-2)
# 从 O(2^n) 优化到 O(n)
```

第五，使用 `__slots__` 减少内存占用。默认情况下Python对象通过 `__dict__` 存储属性，内存开销大。定义 `__slots__` 后属性存储在固定大小的数组中，节省内存并加快属性访问。

```python
class Point:
    __slots__ = ('x', 'y')
    def __init__(self, x, y):
        self.x = x
        self.y = y
```

### 考查要点

- `cProfile` 定位性能瓶颈、`timeit` 精确测量代码执行时间
- 内置函数、列表推导式、`join`、集合查找等代码层优化
- 数据结构和算法选择是根本性优化
- NumPy向量化、Cython扩展、多进程/asyncio并发等工具层优化
- `lru_cache` 缓存和 `__slots__` 内存优化
