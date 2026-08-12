---
category: Python
tags: [OOP, 继承, 多态, 方法重写]
difficulty: 中
---

## 请详细解释Python中的继承和多态机制

Python支持面向对象的继承和多态。请说明Python中单继承、多重继承的语法，`super()` 的作用，以及多态在Python中的体现方式。

### 参考答案

继承是面向对象编程的核心概念之一，Python支持单继承和多重继承。继承允许子类获得父类的属性和方法，并可以扩展或修改父类的行为。

单继承的语法非常简单，在类定义时将父类放在括号中：`class Dog(Animal):`。子类可以访问父类的所有属性和方法（除了以 `__` 开头的名称改写属性）。子类可以重写（override）父类的方法，通过 `super()` 调用父类的方法。

`super()` 是Python中调用父类方法的关键工具。在Python 3中，`super()` 可以不带参数使用，它利用 `__class__` 和第一个参数自动推断当前类和实例。`super()` 实际上返回一个代理对象，按照MRO（方法解析顺序）找到下一个类的方法。

```python
class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return f"{self.name} makes a sound"

class Dog(Animal):
    def __init__(self, name, breed):
        super().__init__(name)  # 调用父类初始化
        self.breed = breed

    def speak(self):
        return f"{self.name} says Woof"
```

Python支持多重继承，即一个类可以继承多个父类：`class C(A, B):`。多重继承的方法查找顺序由MRO（C3线性化算法）决定，可以通过 `ClassName.__mro__` 查看。多重继承虽然强大，但也带来了"菱形继承"问题——当多个父类继承自同一个祖父类时，方法调用的顺序需要MRO来保证一致性。

多态在Python中的体现方式与静态类型语言不同。Python是动态类型语言，多态不依赖于继承关系，而是依赖于鸭子类型（duck typing）——只要对象实现了所需的方法，就可以被使用，无需声明接口。这意味着只要不同类的对象具有相同的方法名，就可以用相同的方式调用。

```python
def make_speak(animal):
    print(animal.speak())

# 任何具有 speak 方法的对象都可以传入
make_speak(Dog("Rex", "Labrador"))
make_speak(Cat("Whiskers"))  # Cat 不需要继承 Animal
```

这种基于鸭子类型的多态使Python非常灵活。`super()` 在多重继承中的作用不仅仅是调用父类方法，它还会根据MRO继续向上传递调用，确保菱形继承中每个类的方法只被调用一次。

### 考查要点

- 单继承语法与 `super()` 调用父类方法
- 多重继承与MRO（C3线性化）方法解析顺序
- 菱形继承问题及 `super()` 在其中的传递机制
- Python多态基于鸭子类型而非继承关系
- 方法重写（override）与多态的关系
