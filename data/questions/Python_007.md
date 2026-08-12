---
category: Python
tags: [生成器, yield, 迭代器]
difficulty: 中
---

## 生成器和迭代器有什么区别？yield关键字的工作原理是什么？

请解释Python中生成器（generator）的概念，对比生成器与迭代器（iterator）的关系，并说明 `yield` 关键字的工作原理和生成器的应用场景。

### 参考答案

迭代器和生成器都是Python中处理序列数据的重要概念，但两者有层次关系和实现上的区别。

迭代器是实现了迭代器协议的对象，即实现了 `__iter__()` 和 `__next__()` 两个方法。`__iter__` 返回迭代器自身，`__next__` 返回下一个值，当没有更多值时抛出 `StopIteration` 异常。任何实现了这两个方法的对象都可以作为迭代器使用，例如通过 `iter()` 获取列表的迭代器。

生成器是一种特殊的迭代器，它使用更简洁的语法实现迭代器协议。生成器函数是包含 `yield` 关键字的函数，调用生成器函数不会执行函数体，而是返回一个生成器对象。每次调用 `next()` 时，函数从上次 `yield` 暂停的位置继续执行，直到遇到下一个 `yield` 或函数结束。

```python
def fibonacci(n):
    a, b = 0, 1
    for _ in range(n):
        yield a
        a, b = b, a + b

gen = fibonacci(5)
print(list(gen))  # [0, 1, 1, 2, 3]
```

`yield` 的工作原理涉及Python的生成器协程机制。当生成器函数被调用时，CPython会创建一个生成器帧（frame）对象，保存函数的字节码、局部变量和执行状态。调用 `next()` 时，解释器从生成器帧的暂停位置恢复执行，运行到 `yield` 时将值返回给调用者，同时保存当前的执行上下文（程序计数器位置、局部变量等），挂起函数直到下一次被 `next()` 或 `send()` 唤醒。

`yield` 还有一个进阶用法 `yield from`，用于委托给子生成器，简化嵌套生成器的代码：

```python
def flatten(nested):
    for item in nested:
        if isinstance(item, (list, tuple)):
            yield from flatten(item)
        else:
            yield item
```

生成器的核心优势是惰性求值（lazy evaluation）。它不会一次性生成所有值，而是按需生成，这对于处理大数据集或无限序列特别有用，能够大幅节省内存。此外，生成器还可以用于实现协程（通过 `send()` 方法），这是Python早期实现协程的方式之一。

### 考查要点

- 迭代器协议（`__iter__` 和 `__next__`）与生成器的关系
- `yield` 暂停与恢复执行的底层机制（生成器帧）
- 生成器惰性求值对内存优化的优势
- `yield from` 委托子生成器的用法
- 生成器在处理大数据集和无限序列中的应用
