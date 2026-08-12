---
category: Python
tags: [装饰器, 闭包, 高阶函数]
difficulty: 中
---

## 请详细解释Python装饰器的原理，并实现一个带日志功能的装饰器

装饰器是Python中非常强大的语法特性。请解释装饰器的本质和工作原理，并手写一个带日志功能的装饰器，要求支持普通函数和带参数的装饰器两种形式。

### 参考答案

装饰器本质上是一个高阶函数，它接收一个函数作为参数，返回一个新的函数（通常是包装后的函数）。装饰器的作用是在不修改原函数代码的前提下，为函数添加额外的功能。Python中使用 `@decorator` 语法糖来应用装饰器，`@decorator` 等价于 `func = decorator(func)`。

一个基本的装饰器实现如下：

```python
import functools

def log(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[LOG] 调用函数: {func.__name__}, 参数: {args}, {kwargs}")
        result = func(*args, **kwargs)
        print(f"[LOG] 函数 {func.__name__} 返回: {result}")
        return result
    return wrapper

@log
def add(a, b):
    return a + b

add(1, 2)
# 输出:
# [LOG] 调用函数: add, 参数: (1, 2), {}
# [LOG] 函数 add 返回: 3
```

装饰器的工作原理基于闭包。`wrapper` 函数引用了外部作用域中的 `func` 变量，形成了闭包。`@log` 语法将 `add` 重新绑定到 `wrapper` 函数，之后所有对 `add` 的调用实际上调用的都是 `wrapper`。

使用 `functools.wraps` 是一个重要的最佳实践。它的作用是将原函数的元信息（如 `__name__`、`__doc__`、`__module__`、`__wrapped__` 等）复制到包装函数上，这样装饰器不会丢失原函数的信息，也便于反射和调试。

多个装饰器可以叠加使用，执行顺序是从下到上（最靠近函数的装饰器先执行），例如：

```python
@decorator_a
@decorator_b
def func(): ...
# 等价于 func = decorator_a(decorator_b(func))
```

装饰器广泛应用于日志记录、性能计时、权限验证、缓存、输入验证、重试机制等场景，是Python中最常用的元编程工具之一。

### 考查要点

- 装饰器本质是高阶函数，`@` 语法糖的等价转换
- 闭包机制在装饰器中的核心作用
- `functools.wraps` 保持函数元信息的重要性
- 多个装饰器的叠加顺序（从下到上装饰）
- 装饰器在日志、缓存、权限等场景的实际应用
