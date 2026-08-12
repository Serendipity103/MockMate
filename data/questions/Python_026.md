---
category: Python
tags: [描述器, descriptor, property, 元编程]
difficulty: 难
---

## 什么是描述器协议？property的实现原理是什么？

描述器（Descriptor）是Python中最强大的元编程工具之一。请解释描述器协议的完整定义、数据描述器与非数据描述器的区别，以及 `property` 的底层实现原理。

### 参考答案

描述器是一个实现了描述器协议的类，描述器协议包含三个方法：`__get__`、`__set__` 和 `__delete__`。当描述器实例作为另一个类的属性时，对这些属性的访问会委托给描述器的方法。

```python
class Temperature:
    def __init__(self, value=0.0):
        self.value = value

    def __get__(self, obj, objtype=None):
        return self.value

    def __set__(self, obj, value):
        if value < -273.15:
            raise ValueError("温度不能低于绝对零度")
        self.value = value

    def __delete__(self, obj):
        self.value = 0.0

class Water:
    temp = Temperature(25.0)

w = Water()
print(w.temp)      # 25.0 (调用 __get__)
w.temp = 100.0     # 调用 __set__
w.temp = -300      # 抛出 ValueError
```

描述器分为两类：数据描述器（data descriptor）实现了 `__get__` 和 `__set__`（和/或 `__delete__`）；非数据描述器（non-data descriptor）只实现了 `__get__`。两者的区别在于属性查找的优先级：数据描述器的优先级高于实例字典（`__dict__`），非数据描述器的优先级低于实例字典。这意味着如果同名属性同时存在于数据描述器和实例字典中，数据描述器优先；对于非数据描述器，实例字典中的同名属性优先。

Python属性查找的完整顺序如下：第一步，检查数据描述器（在 `type(obj).__mro__` 中的类中查找）；第二步，检查实例字典 `obj.__dict__`；第三步，检查非数据描述器；第四步，返回 `type(obj).__dict__` 中的值或抛出 `AttributeError`。

`property` 就是Python内置的数据描述器。其实现原理如下：

```python
class property:
    def __init__(self, fget=None, fset=None, fdel=None, doc=None):
        self.fget = fget
        self.fset = fset
        self.fdel = fdel
        self.__doc__ = doc

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        if self.fget is None:
            raise AttributeError("不可读")
        return self.fget(obj)

    def __set__(self, obj, value):
        if self.fset is None:
            raise AttributeError("不可写")
        self.fset(obj, value)

    def setter(self, fset):
        return type(self)(self.fget, fset, self.fdel, self.__doc__)

    def deleter(self, fdel):
        return type(self)(self.fget, self.fset, fdel, self.__doc__)
```

描述器的应用场景非常广泛：`property` 用于受控属性访问；`classmethod` 和 `staticmethod` 本质上是非数据描述器；ORM框架（如Django、SQLAlchemy）使用描述器实现字段到数据库列的映射；`__slots__` 的实现也依赖于描述器。函数本身也是描述器——`function.__get__` 在类中定义时将函数绑定为方法，这就是为什么 `obj.method()` 中 `self` 会被自动传入。

理解描述器对于阅读Python源码和编写框架级代码至关重要，它是理解Python对象模型中属性访问、方法绑定、property等机制的统一理论基础。

### 考查要点

- 描述器协议的三个方法（`__get__`、`__set__`、`__delete__`）
- 数据描述器与非数据描述器在属性查找优先级上的区别
- Python属性查找的完整顺序（数据描述器→实例字典→非数据描述器）
- `property` 的底层实现原理
- 描述器在ORM、`classmethod`、方法绑定中的应用
