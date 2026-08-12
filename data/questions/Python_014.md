---
category: Python
tags: [元类, metaclass, type, 元编程]
difficulty: 难
---

## 什么是元类？metaclass的工作原理是什么？

元类（metaclass）是Python中"类的类"这一概念。请解释元类的定义、`type` 的双重角色、`__new__` / `__init__` / `__call__` 在元类中的作用，以及元类的实际应用场景。

### 参考答案

元类是Python元编程中最高级的特性之一，它允许在类创建时介入并修改类的定义。理解元类需要先理解Python中"一切皆对象"的哲学——在Python中，类本身也是对象，而创建类对象的"类"就是元类。

在Python中，`type` 既是内置的类型函数，也是所有类的默认元类。当使用 `class` 关键字定义类时，Python实际上调用 `type(name, bases, attrs)` 来创建类对象。`type` 的三参数形式 `type(name, bases, dict)` 就是动态创建类的语法糖。

```python
# 以下两种方式等价
class Foo(Base, metaclass=MyMeta):
    x = 1

# 等价于
Foo = MyMeta('Foo', (Base,), {'x': 1})
```

元类通过覆盖 `__new__`、`__init__` 或 `__call__` 方法来介入类的创建过程。`__new__` 在类对象创建之前调用，可以修改甚至替换最终返回的类对象；`__init__` 在类对象创建之后调用，用于对已创建的类进行额外初始化；`__call__` 在类被实例化时（即创建实例时）调用，可以控制类的实例化过程。

```python
class MyMeta(type):
    def __new__(mcs, name, bases, namespace, **kwargs):
        # 在类创建前修改命名空间
        cls = super().__new__(mcs, name, bases, namespace, **kwargs)
        # 可以在此添加方法、修改属性、注册类等
        print(f"类 {name} 被创建")
        return cls

class Base(metaclass=MyMeta):
    pass
```

元类的常见应用场景包括：第一，ORM框架（如Django ORM、SQLAlchemy）自动将类属性映射为数据库字段。第二，插件系统或注册表机制，元类在类创建时自动注册类。第三，接口/抽象基类的强制实现（如 `abc.ABCMeta`）。第四，自动生成文档或API schema。第五，单例模式的全局控制。

元类的查找顺序遵循以下规则：Python从下到上查找所有基类的元类，选择最派生的元类。如果存在多个元类且无继承关系，会抛出 `TypeError`。这也是 `ABCMeta` 和用户自定义元类同时使用时需要注意冲突的原因。

需要注意的是，元类是极其强大的工具，但也增加了代码复杂度。在大多数情况下，类装饰器或 `__init_subclass__` 钩子可以以更简单的方式实现相同目的，应优先考虑这些方案。

```python
# __init_subclass__ 替代方案 (Python 3.6+)
class Base:
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        print(f"子类 {cls.__name__} 被创建")
```

### 考查要点

- 元类是"类的类"，`type` 是默认元类且可以动态创建类
- 元类 `__new__`/`__init__`/`__call__` 在类创建和实例化各阶段的介入时机
- 元类在ORM、注册表、抽象基类等场景的实际应用
- 元类查找与冲突解决机制
- `__init_subclass__` 作为元类的轻量替代方案
