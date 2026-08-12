---
category: Python
tags: [MRO, 方法解析顺序, C3线性化, 多重继承]
difficulty: 中
---

## 什么是MRO？C3线性化算法是如何工作的？

在Python多重继承中，MRO（Method Resolution Order）决定了方法查找的顺序。请解释MRO的概念、C3线性化算法的原理，以及为什么Python选择这个算法。

### 参考答案

MRO（方法解析顺序）决定了在多重继承中，当多个父类有同名方法时，Python查找方法的顺序。Python 2.3开始采用C3线性化算法来确定MRO，解决了旧算法（深度优先搜索）在菱形继承中产生的不一致问题。

理解MRO的重要性在于：它不仅决定了方法查找顺序，还影响了 `super()` 的调用链。`super()` 实际上不是简单地调用"父类"方法，而是按照MRO顺序调用"下一个"类的方法。

C3线性化算法的核心原则是保证三个约束：第一，子类在父类之前被检查（子类优先）。第二，如果A在B之前被列为父类，那么A在MRO中也应在B之前（声明顺序保持）。第三，单调性——如果一个类在子类的MRO中先于另一个类，那么在父类的MRO中也应如此。

C3线性化的计算公式为：`L[C] = C + merge(L[B1], L[B2], ..., [B1, B2, ...])`，其中 `+` 表示列表拼接，`merge` 操作按照以下规则进行：取第一个列表的头部，如果它不在任何其他列表的尾部（除头部外的位置），则将其加入结果并从所有列表中移除；否则检查下一个列表的头部。

```python
class A:
    def method(self):
        print("A")

class B(A):
    def method(self):
        print("B")

class C(A):
    def method(self):
        print("C")

class D(B, C):
    pass

# 查看 MRO
print(D.__mro__)
# (<class 'D'>, <class 'B'>, <class 'C'>, <class 'A'>, <class 'object'>)

d = D()
d.method()  # B (因为B在C之前)
```

菱形继承（Diamond Inheritance）是C3线性化最典型的应用场景。类D继承B和C，B和C都继承A。旧算法（Python 2.2之前的深度优先）会先访问B、再访问A，然后访问C，导致A在C之前被访问——如果C重写了A的方法，B调用super时可能跳过C的方法。C3算法保证了A在B和C之后被访问，所有中间类的方法都能被正确调用。

`super()` 在多重继承中的行为基于MRO。当在D的实例上调用 `super().method()` 时，它会找到MRO中D之后的下一个类（B）；B中的 `super().method()` 会继续沿MRO找到C，而不是找到B的父类A（如果没有C的话）。这就是"合作式多继承"（cooperative multiple inheritance）的基础——每个类通过 `super()` 将调用传递给MRO中的下一个类，确保所有类都有机会处理方法调用。

如果C3算法无法生成一致的线性化（例如冲突的继承顺序），Python会抛出 `TypeError: Cannot create a consistent method resolution` 错误，这表示多重继承关系存在矛盾，无法满足单调性约束。

### 考查要点

- MRO决定多重继承中的方法查找顺序
- C3线性化的三大约束（子类优先、声明顺序、单调性）
- 菱形继承中C3解决旧算法不一致问题的方式
- `super()` 基于MRO的"下一个类"而非"父类"的调用机制
- `__mro__` 属性和 `TypeError` 异常的判断
