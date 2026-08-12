---
category: Python
tags: [OOP, 类方法, 静态方法, 实例方法]
difficulty: 中
---

## 类方法、静态方法和实例方法有什么区别？

Python中有三种类型的方法：实例方法、类方法（`@classmethod`）和静态方法（`@staticmethod`）。请说明三者的区别、各自接收的第一个参数以及适用场景。

### 参考答案

实例方法、类方法和静态方法是Python类中定义方法的三种形式，它们在接收的隐式参数和适用场景上有明显区别。

实例方法是最常见的方法类型，定义时第一个参数约定为 `self`，指向调用该方法的实例对象。实例方法可以自由访问和修改实例属性和类属性。适用于需要操作实例状态的场景。

```python
class MyClass:
    def instance_method(self):
        print(f"实例方法, self={self}")
```

类方法使用 `@classmethod` 装饰器，第一个参数约定为 `cls`，指向类本身而非实例。类方法可以通过类名或实例调用，`cls` 始终是类对象。类方法常用于工厂模式（替代构造函数）、操作类级别状态的场景。一个经典应用场景是替代构造函数：

```python
class Date:
    def __init__(self, year, month, day):
        self.year = year
        self.month = month
        self.day = day

    @classmethod
    def from_string(cls, date_str):
        year, month, day = map(int, date_str.split('-'))
        return cls(year, month, day)  # cls 可以是 Date 或其子类

d = Date.from_string("2024-01-15")
```

类方法在继承体系中尤为重要，当子类调用 `from_string` 时，`cls` 会自动指向子类，工厂方法返回的也是子类实例，这比硬编码 `Date(...)` 更加灵活。

静态方法使用 `@staticmethod` 装饰器，不接收隐式的 `self` 或 `cls` 参数。它本质上是一个被放在类命名空间中的普通函数。静态方法不能访问或修改实例或类状态，适用于逻辑上属于类的职责范围但不需要访问类或实例数据的功能。

```python
class MathUtils:
    @staticmethod
    def is_prime(n):
        if n < 2:
            return False
        for i in range(2, int(n**0.5) + 1):
            if n % i == 0:
                return False
        return True
```

选择原则：如果方法需要访问实例属性，使用实例方法；如果方法需要访问或修改类级别的状态，或者作为工厂方法创建实例，使用类方法；如果方法逻辑上属于类的功能范畴但不需要访问实例或类数据，使用静态方法。

### 考查要点

- 三种方法的第一个隐式参数区别（`self` vs `cls` vs 无）
- `@classmethod` 在工厂方法和继承中的灵活性
- `@staticmethod` 作为类命名空间中普通函数的本质
- 三种方法的选择原则
- 类方法中 `cls` 在继承时自动指向子类的特性
