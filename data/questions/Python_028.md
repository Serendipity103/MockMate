---
category: Python
tags: [itertools, 迭代器, 函数式编程]
difficulty: 易
---

## itertools模块中有哪些常用的函数？请举例说明

`itertools` 是Python标准库中用于处理迭代器的模块。请列举并说明最常用的几个函数及其使用场景。

### 参考答案

`itertools` 是Python标准库中处理迭代器和函数式编程的核心模块，提供了高效、内存友好的迭代器构建工具。这些函数返回迭代器，支持惰性求值，适合处理大数据集甚至无限序列。

最常用的函数可以分为以下几类：

**无限迭代器：**

- `count(start=0, step=1)`：从start开始，每次加step的无穷序列。常用于生成索引或配合 `zip` 使用。
- `cycle(iterable)`：循环重复序列。常用于轮询调度或无限循环。
- `repeat(elem, times=None)`：重复生成同一元素。常用于为 `map`/`zip` 提供常量参数。

```python
from itertools import count, cycle, repeat

# 为列表元素生成索引
for i, item in zip(count(), ['a', 'b', 'c']):
    print(i, item)  # 0 a, 1 b, 2 c
```

**有限迭代器：**

- `chain(*iterables)`：将多个迭代器连接为一个。替代列表拼接，避免创建中间列表。
- `islice(iterable, start, stop, step)`：对迭代器做切片，模拟列表的切片操作但适用于任意迭代器。
- `compress(data, selectors)`：根据选择器列表过滤数据。

```python
from itertools import chain, islice

# 连接多个迭代器
for item in chain([1, 2], [3, 4], [5]):
    print(item)  # 1, 2, 3, 4, 5

# 对生成器做切片
gen = (x**2 for x in range(100))
print(list(islice(gen, 5, 10)))  # [25, 36, 49, 64, 81]
```

**排列组合：**

- `product(*iterables, repeat=1)`：笛卡尔积。
- `permutations(iterable, r)`：排列。
- `combinations(iterable, r)`：组合。
- `combinations_with_replacement(iterable, r)`：可重复组合。

```python
from itertools import product, permutations, combinations

# 笛卡尔积
print(list(product('AB', '12')))  # [('A','1'),('A','2'),('B','1'),('B','2')]

# 排列
print(list(permutations('ABC', 2)))  # [('A','B'),('A','C'),('B','A'),...]

# 组合
print(list(combinations('ABC', 2)))  # [('A','B'),('A','C'),('B','C')]
```

**分组与累积：**

- `groupby(iterable, key=None)`：按key函数对连续相同元素分组。需要注意的是 `groupby` 只对**连续相同**的元素分组，如果数据未排序，应先按key排序再分组。
- `accumulate(iterable, func)`：累积运算（如前缀和、累积最大值）。

```python
from itertools import groupby, accumulate

data = [('A', 1), ('A', 2), ('B', 3), ('A', 4)]
data_sorted = sorted(data, key=lambda x: x[0])
for key, group in groupby(data_sorted, key=lambda x: x[0]):
    print(key, list(group))
# A [('A', 1), ('A', 2), ('A', 4)]
# B [('B', 3)]

print(list(accumulate([1, 2, 3, 4])))  # [1, 3, 6, 10] (前缀和)
```

`itertools` 的核心价值在于内存效率——所有函数返回迭代器而非列表，处理大数据集时不会一次性加载到内存。它与函数式编程范式（map、filter、reduce）配合使用非常强大。

### 考查要点

- 无限迭代器（`count`、`cycle`、`repeat`）的使用场景
- `chain` 连接迭代器与 `islice` 迭代器切片
- 排列组合函数（`product`、`permutations`、`combinations`）
- `groupby` 只对连续相同元素分组的特性
- `accumulate` 累积运算的应用
