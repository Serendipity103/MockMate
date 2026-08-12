---
category: Python
tags: [collections, namedtuple, defaultdict, Counter]
difficulty: 易
---

## collections模块中有哪些常用数据结构？请举例说明

`collections` 模块提供了Python内置数据类型的高性能扩展。请列举并说明 `namedtuple`、`defaultdict`、`Counter`、`deque` 和 `OrderedDict` 的用法。

### 参考答案

`collections` 是Python标准库中最实用的模块之一，提供了多种增强数据结构，弥补了内置 `dict`、`list`、`tuple` 的不足。

**namedtuple：** 带命名字段的元组，兼具元组的不可变性和对象属性访问的便利性。比普通类更轻量，比普通元组更可读。内存占用与普通元组相同，适合替代简单的数据类。

```python
from collections import namedtuple

Point = namedtuple('Point', ['x', 'y'])
p = Point(1, 2)
print(p.x, p.y)       # 1 2 (属性访问)
print(p[0], p[1])     # 1 2 (索引访问)
x, y = p              # 解包
```

Python 3.6+ 的 `typing.NamedTuple` 提供了更现代的类语法定义方式，支持类型注解。

**defaultdict：** 带默认值的字典，访问不存在的键时自动创建默认值，避免 `KeyError` 和手动 `setdefault` 的繁琐。常用于分组、计数、多值字典等场景。

```python
from collections import defaultdict

# 分组
groups = defaultdict(list)
for word in ['apple', 'banana', 'avocado', 'cherry']:
    groups[word[0]].append(word)
# {'a': ['apple', 'avocado'], 'b': ['banana'], 'c': ['cherry']}

# 计数
counts = defaultdict(int)
for word in ['a', 'b', 'a', 'c', 'a']:
    counts[word] += 1
# {'a': 3, 'b': 1, 'c': 1}
```

**Counter：** 计数器，专门用于统计元素出现次数，是 `dict` 的子类。提供了 `most_common(n)` 获取前N高频元素，以及集合运算（`+`、`-`、`&`、`|`）来合并或取交集。

```python
from collections import Counter

c = Counter('abracadabra')
print(c)  # Counter({'a': 5, 'b': 2, 'r': 2, 'c': 1, 'd': 1})
print(c.most_common(2))  # [('a', 5), ('b', 2)]
```

**deque：** 双端队列，支持两端O(1)时间复杂度的添加和删除操作。比列表在头部插入/删除更高效（列表头部操作为O(n)）。线程安全，适合实现队列、栈、滑动窗口等。

```python
from collections import deque

dq = deque([1, 2, 3], maxlen=5)  # maxlen 限制最大长度
dq.appendleft(0)   # 左端添加: deque([0, 1, 2, 3])
dq.append(4)       # 右端添加: deque([0, 1, 2, 3, 4])
dq.append(5)       # 超出maxlen, 左端自动弹出: deque([1, 2, 3, 4, 5])
dq.popleft()       # 左端弹出: deque([2, 3, 4, 5])
```

**OrderedDict：** 有序字典。在Python 3.7+普通字典已保持插入顺序的情况下，`OrderedDict` 的独特价值在于：支持 `move_to_end()` 方法调整顺序、`popitem(last=True)` 按插入顺序弹出，以及相等性比较时考虑顺序。常用于实现LRU缓存。

```python
from collections import OrderedDict

class LRUCache:
    def __init__(self, capacity):
        self.cache = OrderedDict()
        self.capacity = capacity

    def get(self, key):
        if key not in self.cache:
            return -1
        self.cache.move_to_end(key)  # 移到末尾（最近使用）
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)  # 弹出最久未使用
```

### 考查要点

- `namedtuple` 带命名字段元组的轻量数据结构特性
- `defaultdict` 自动默认值避免 `KeyError` 的分组/计数应用
- `Counter` 的 `most_common` 和集合运算
- `deque` 双端O(1)操作和 `maxlen` 自动限长
- `OrderedDict` 与普通dict的区别及LRU缓存实现
