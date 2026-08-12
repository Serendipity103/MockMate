---
category: Python
tags: [functools, lru_cache, 偏函数, 函数式编程]
difficulty: 中
---

## functools模块中有哪些常用功能？请重点说明lru_cache和partial

`functools` 模块提供了高阶函数和可调用对象的工具。请重点说明 `lru_cache`、`partial`、`wraps` 和 `reduce` 的使用。

### 参考答案

`functools` 是Python标准库中处理函数式编程和高阶函数的核心模块，提供了缓存、偏函数、装饰器辅助、规约等工具。

**lru_cache：** LRU（Least Recently Used）缓存装饰器，自动缓存函数调用结果。当相同参数的函数被多次调用时，直接返回缓存结果而非重新计算。`maxsize` 参数指定缓存大小（建议为2的幂），`typed` 参数区分不同类型参数的缓存。

```python
from functools import lru_cache
import time

@lru_cache(maxsize=128)
def expensive_computation(n):
    time.sleep(1)  # 模拟耗时计算
    return n ** 2

print(expensive_computation(4))  # 16 (耗时1秒)
print(expensive_computation(4))  # 16 (瞬间返回，命中缓存)
print(expensive_computation.cache_info())
# CacheInfo(hits=1, misses=1, maxsize=128, currsize=1)

expensive_computation.cache_clear()  # 清空缓存
```

需要注意 `lru_cache` 的缓存键基于函数参数，参数必须是可哈希的。对于可变参数（如列表）会抛出 `TypeError`。在Python 3.9+，也可以使用 `functools.cache` 作为 `lru_cache(maxsize=None)` 的简写（无大小限制）。

`lru_cache` 底层使用字典和双向链表实现。字典存储参数到缓存条目的映射（O(1)查找），双向链表维护LRU顺序（O(1)移动节点）。当缓存满时，链表头部（最久未使用）的条目被淘汰。

**partial：** 偏函数，固定函数的部分参数生成新函数。适用于简化调用、适配现有函数到新接口。

```python
from functools import partial

# 固定 base 参数
int2 = partial(int, base=2)
print(int2('1010'))  # 10 (二进制转十进制)

# 实际应用：简化回调
from collections import defaultdict

# 用 partial 创建带初始值的 defaultdict
d = defaultdict(partial(list))
```

**wraps：** 装饰器辅助函数，将原函数的元信息（`__name__`、`__doc__`、`__module__`、`__wrapped__` 等）复制到包装函数。在编写装饰器时是标准实践，确保被装饰函数的反射信息不丢失。

```python
from functools import wraps

def my_decorator(func):
    @wraps(func)  # 不加这行，wrapper.__name__ 会变成 'wrapper'
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper

@my_decorator
def greet(name):
    """打招呼函数"""
    return f"Hello, {name}"

print(greet.__name__)  # 'greet' (而非 'wrapper')
print(greet.__doc__)   # '打招呼函数'
```

**reduce：** 将二元函数累积应用到序列元素上，将序列"规约"为单个值。Python 3中 `reduce` 从内置函数移到了 `functools` 模块。

```python
from functools import reduce

# 计算阶乘
factorial = reduce(lambda a, b: a * b, range(1, 6))
print(factorial)  # 120

# 等价的循环实现
result = 1
for n in range(1, 6):
    result *= n
```

`reduce` 的可读性通常不如显式循环，在简单场景中推荐使用循环或内置函数（如 `sum`、`min`、`max`）。`reduce` 适合函数式编程风格或需要将多步累积操作抽象为单步的场景。

### 考查要点

- `lru_cache` 缓存装饰器的使用、`cache_info` 和 `cache_clear` 方法
- `lru_cache` 底层字典+双向链表的O(1) LRU实现
- `partial` 偏函数固定参数生成新函数的应用
- `wraps` 在装饰器中保持原函数元信息的必要性
- `reduce` 累积规约的用法与可读性考量
