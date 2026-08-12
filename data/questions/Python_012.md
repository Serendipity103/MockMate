---
category: Python
tags: [OOP, 魔术方法, 运算符重载]
difficulty: 中
---

## Python中常用的魔术方法有哪些？请举例说明运算符重载的实现

Python中双下划线方法（dunder methods / magic methods）定义了对象的特殊行为。请列举并解释最常用的魔术方法，包括对象表示、比较、容器和运算符重载类方法。

### 参考答案

Python的魔术方法（以双下划线开头和结尾的方法）定义了对象在各种操作中的行为，是Python对象模型的核心组成部分。通过实现这些方法，可以让自定义类支持内置操作，如 `print`、`len`、`==`、`+`、`[]` 等。

第一类：对象表示方法。`__repr__` 返回对象的"官方"字符串表示，主要用于开发和调试，要求精确且无歧义。`__str__` 返回对象的"非正式"字符串表示，面向终端用户，要求可读性好。当未定义 `__str__` 时，`print()` 和 `str()` 会回退使用 `__repr__`。

第二类：比较方法。Python 3推荐使用富比较方法：`__eq__`（==）、`__ne__`（!=）、`__lt__`（<）、`__le__`（<=）、`__gt__`（>）、`__ge__`（>=）。通过 `functools.total_ordering` 装饰器，只需定义 `__eq__` 和一个比较方法即可自动生成其余方法。

第三类：容器协议方法。`__len__` 支持 `len()` 函数；`__getitem__` 支持 `obj[key]` 索引访问；`__setitem__` 支持 `obj[key] = value` 赋值；`__delitem__` 支持 `del obj[key]`；`__contains__` 支持 `in` 运算符；`__iter__` 和 `__next__` 支持迭代。

第四类：运算符重载方法。以下示例展示如何实现一个向量类并重载算术运算符：

```python
class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Vector({self.x}, {self.y})"

    def __eq__(self, other):
        if isinstance(other, Vector):
            return self.x == other.x and self.y == other.y
        return NotImplemented

    def __add__(self, other):
        if isinstance(other, Vector):
            return Vector(self.x + other.x, self.y + other.y)
        return NotImplemented

    def __mul__(self, scalar):
        if isinstance(other, (int, float)):
            return Vector(self.x * scalar, self.y * scalar)
        return NotImplemented

    def __rmul__(self, scalar):
        return self.__mul__(scalar)  # 支持反向运算: 2 * v
```

第五类：上下文管理方法。`__enter__` 和 `__exit__` 支持 `with` 语句，用于资源管理（文件、锁、连接等）。`__exit__` 方法接收异常类型、异常值和traceback三个参数，可以抑制异常。

第六类：可调用对象方法。`__call__` 使实例可以像函数一样被调用 `obj(args)`，常用于函数对象、策略模式等。

第七类：属性访问方法。`__getattr__`、`__getattribute__`、`__setattr__`、`__delattr__` 控制属性的访问和修改，可以用于实现属性代理、惰性加载等高级功能。但需注意避免无限递归（在 `__setattr__` 中设置属性时需使用 `super().__setattr__()` 或 `object.__setattr__()`）。

### 考查要点

- `__repr__` 与 `__str__` 的区别及回退机制
- 富比较方法的定义与 `functools.total_ordering` 的使用
- 容器协议方法（`__len__`、`__getitem__`、`__iter__` 等）
- 运算符重载（`__add__`、`__mul__`、`__rmul__` 等）及 `NotImplemented` 的使用
- `__enter__`/`__exit__` 上下文管理器和 `__call__` 可调用对象
