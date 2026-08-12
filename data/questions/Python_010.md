---
category: Python
tags: [OOP, __new__, __init__, 对象创建]
difficulty: 易
---

## __new__和__init__有什么区别？对象创建的过程是怎样的？

在Python面向对象编程中，`__new__` 和 `__init__` 是两个重要的魔术方法。请说明它们的区别、调用顺序以及在对象创建过程中各自承担的角色。

### 参考答案

`__new__` 和 `__init__` 是Python对象创建过程中两个关键的方法，它们分工不同，调用顺序也有严格的先后关系。

`__new__` 是一个静态方法（虽然不需要 `@staticmethod` 装饰），负责创建并返回一个实例对象。它是真正意义上的构造方法，先于 `__init__` 被调用。`__new__` 的第一个参数是 `cls`（类本身），它需要返回一个实例对象，通常是调用父类的 `__new__` 来创建。如果 `__new__` 返回的不是当前类的实例，则 `__init__` 不会被调用。

`__init__` 是初始化方法，负责对已创建的实例对象设置属性和状态。它的第一个参数是 `self`（已经创建的实例），不返回任何值（返回 `None`）。`__init__` 在 `__new__` 成功返回实例之后被自动调用。

```python
class Person:
    def __new__(cls, *args, **kwargs):
        print("1. __new__ 被调用，创建实例")
        instance = super().__new__(cls)
        return instance

    def __init__(self, name):
        print("2. __init__ 被调用，初始化实例")
        self.name = name

p = Person("Alice")
# 输出:
# 1. __new__ 被调用，创建实例
# 2. __init__ 被调用，初始化实例
```

完整的对象创建流程如下：当执行 `Person("Alice")` 时，Python首先调用 `Person.__new__(Person, "Alice")` 创建实例对象；如果 `__new__` 返回的对象是 `Person` 类的实例，则继续调用 `Person.__init__(instance, "Alice")` 进行初始化。

`__new__` 最常见的应用场景是实现单例模式。通过在 `__new__` 中检查是否已经存在实例，可以实现整个类只有一个实例的效果。另一个重要场景是不可变类型（如 `int`、`str`、`tuple`）的子类化，由于不可变对象在 `__init__` 中无法修改值，必须在 `__new__` 中完成值的设置。

```python
class Singleton:
    _instance = None
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
```

理解两者的区别对于正确实现自定义对象创建逻辑至关重要，特别是在设计模式实现和不可变类型扩展的场景中。

### 考查要点

- `__new__` 是构造方法（创建实例），`__init__` 是初始化方法（设置属性）
- 调用顺序：`__new__` 先于 `__init__`
- `__new__` 必须返回当前类的实例才会触发 `__init__`
- `__new__` 在单例模式和不可变类型子类化中的应用
- 对象创建的完整流程
