---
category: Python
tags: [装饰器, 类装饰器, 元编程]
difficulty: 难
---

## 如何实现带参数的装饰器？类装饰器如何工作？

请详细讲解带参数的装饰器的实现原理（三层嵌套结构），以及类装饰器的工作机制。请给出代码示例，并说明装饰类与装饰函数时的区别。

### 参考答案

带参数的装饰器和类装饰器是装饰器的高级用法，理解它们需要深入掌握闭包和Python对象模型。

带参数的装饰器需要三层嵌套函数结构。最外层函数接收装饰器参数，返回一个真正的装饰器函数；中间层是装饰器函数，接收被装饰的函数；最内层是包装函数，执行额外的逻辑。这是因为带参数的装饰器调用过程分两步：先执行 `decorator(args)` 获取真正的装饰器，再对函数进行装饰。

```python
import functools

def repeat(times):
    """带参数的装饰器：重复执行函数 times 次"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = None
            for _ in range(times):
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator

@repeat(times=3)
def greet(name):
    print(f"Hello, {name}")

greet("World")  # 打印3次
```

类装饰器利用了 `__call__` 魔术方法。当一个类实现了 `__call__` 方法后，其实例就可以像函数一样被调用。类装饰器可以用来装饰函数，也可以用来装饰类。

当类装饰器装饰函数时，`__init__` 接收被装饰的函数并保存，`__call__` 执行包装逻辑。当类装饰器装饰类时，可以修改被装饰类的行为，例如添加方法、属性或修改继承关系。

```python
class CountCalls:
    """类装饰器：统计函数被调用的次数"""
    def __init__(self, func):
        functools.update_wrapper(self, func)
        self.func = func
        self.count = 0

    def __call__(self, *args, **kwargs):
        self.count += 1
        print(f"调用次数: {self.count}")
        return self.func(*args, **kwargs)

@CountCalls
def say_hello():
    print("Hello!")
```

类装饰器相比函数装饰器的优势在于可以通过实例属性维护状态，结构更清晰，适合实现复杂逻辑的装饰器。而函数装饰器更轻量，适合简单场景。

还需注意，当使用 `functools.wraps` 装饰一个类装饰器时不能直接使用，因为 `wraps` 假设被装饰的是函数。在类装饰器中应使用 `functools.update_wrapper(self, func)` 来手动更新元信息。此外，被装饰后的对象是类实例而非函数，如果有代码依赖函数类型检查，可能需要额外处理。

### 考查要点

- 带参数装饰器的三层嵌套结构（参数层→装饰器层→包装层）
- `@repeat(times=3)` 的执行顺序解析
- 类装饰器依赖 `__call__` 方法的机制
- 类装饰器装饰函数与装饰类的区别
- `functools.update_wrapper` 在类装饰器中的使用
