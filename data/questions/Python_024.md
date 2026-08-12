---
category: Python
tags: [鸭子类型, 动态类型, 协议]
difficulty: 中
---

## 什么是鸭子类型？它和静态类型语言的接口有什么区别？

Python中的"鸭子类型"（Duck Typing）是一种重要的类型哲学。请解释其含义、优势与劣势，以及Python 3.5+中类型提示（type hints）与鸭子类型的关系。

### 参考答案

鸭子类型的名称来源于"鸭子测试"——"如果它走起来像鸭子、叫起来像鸭子，那么它就是鸭子"。在Python中，这意味着在判断一个对象是否适用于某个操作时，不关心它的类型，只关心它是否实现了所需的方法或属性。

```python
class Duck:
    def quack(self):
        print("嘎嘎")

class Person:
    def quack(self):
        print("我在模仿鸭子叫")

def make_quack(duck_like):
    duck_like.quack()  # 不检查类型，只要有 quack 方法即可

make_quack(Duck())    # 正常工作
make_quack(Person())  # 同样正常工作
```

与静态类型语言的接口对比，鸭子类型有以下区别：静态语言（如Java）要求显式声明接口，类必须 `implements` 接口才能被传入使用接口参数的方法。这种方式提供了编译期类型安全，但灵活性较低。鸭子类型不要求显式声明接口关系，只要对象实现了所需方法就可以使用，灵活性极高，但缺少编译期检查。

鸭子类型的优势包括：第一，高灵活性——第三方库的对象无需修改或继承特定基类即可适配。第二，简化代码——不需要定义大量接口和继承层次。第三，支持快速原型开发——可以先实现功能，后续再添加类型约束。

劣势包括：第一，运行时错误——类型不匹配只能在运行时发现。第二，缺乏文档性——函数的参数类型不明确。第三，IDE支持有限——难以提供自动补全和类型检查。

Python 3.5+引入了类型提示（Type Hints），通过 `typing.Protocol` 可以形式化定义鸭子类型协议：

```python
from typing import Protocol

class Quackable(Protocol):
    def quack(self) -> None: ...

def make_quack(duck: Quackable) -> None:
    duck.quack()

# 任何实现了 quack 方法的类自动满足 Quackable 协议
# 无需显式继承
```

`Protocol` 使得鸭子类型可以被形式化描述，配合 `mypy` 等静态类型检查工具，可以在不牺牲灵活性的前提下获得编译期类型检查能力。这体现了Python"渐进式类型"的哲学——类型提示是可选的，不改变运行时行为，但为大型项目提供了更好的可维护性和IDE支持。

### 考查要点

- 鸭子类型的定义：关注行为而非类型
- 与静态语言接口的区别（显式声明 vs 隐式协议）
- 鸭子类型的优势和劣势
- `typing.Protocol` 形式化鸭子类型协议
- 类型提示与鸭子类型共存互补的渐进式类型哲学
