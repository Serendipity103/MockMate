---
category: Python
tags: [LEGB, 作用域, 闭包, nonlocal]
difficulty: 中
---

## Python的LEGB作用域规则是什么？global和nonlocal有什么区别？

请详细说明Python中变量查找的LEGB规则，`global` 和 `nonlocal` 关键字的作用，以及作用域相关的常见陷阱。

### 参考答案

Python使用LEGB规则来确定变量的查找顺序，LEGB是四种作用域的缩写：

L（Local）——局部作用域，函数内部定义的变量。每次函数调用都会创建一个新的局部作用域。

E（Enclosing）——嵌套作用域，外层函数的局部作用域。在嵌套函数中，如果当前函数没有某变量，会向上查找外层函数的局部变量。

G（Global）——全局作用域，模块级别定义的变量。通过 `global` 关键字可以在函数内修改全局变量。

B（Built-in）——内置作用域，Python预定义的名称（如 `print`、`len`、`int` 等）。这是最后查找的作用域。

```python
x = "global"  # G: 全局作用域

def outer():
    x = "enclosing"  # E: 嵌套作用域

    def inner():
        x = "local"  # L: 局部作用域
        print(x)     # 输出 "local"，L 优先

    inner()
    print(x)  # 输出 "enclosing"

outer()
print(x)  # 输出 "global"
```

Python的作用域是静态确定的（词法作用域），即在函数定义时（而非调用时）就确定了变量的查找路径。但值得注意的是，Python没有"块级作用域"——在 `for`、`if`、`while` 等语句块中定义的变量在块外仍然可见：

```python
for i in range(3):
    pass
print(i)  # 2，i 在循环外仍可见
```

`global` 关键字用于在函数内声明某个变量为全局变量，允许在函数内修改全局作用域中的变量。不加 `global` 时，如果在函数内对全局变量赋值，Python会创建一个新的局部变量，而非修改全局变量。

`nonlocal` 关键字（Python 3引入）用于在嵌套函数中声明某变量为外层函数（非全局）的变量，允许修改外层嵌套作用域中的变量。这是实现闭包计数器等有状态函数的关键。

```python
def make_counter():
    count = 0
    def increment():
        nonlocal count  # 声明使用外层 count
        count += 1
        return count
    return increment

counter = make_counter()
print(counter())  # 1
print(counter())  # 2
```

常见陷阱包括：第一，在函数中引用全局变量但在赋值之前使用，导致 `UnboundLocalError`——Python在函数定义时检测到赋值语句就将其视为局部变量，如果赋值在使用之前则会报错。第二，在循环或lambda中延迟绑定——所有lambda可能引用循环变量的最终值而非创建时的值。第三，在条件语句中定义的变量在条件不满足时不存在，但作用域中仍可引用（需注意 `NameError`）。

### 考查要点

- LEGB四种作用域的层次和查找顺序
- 词法作用域与块级作用域的区别（Python无块级作用域）
- `global` 修改全局变量、`nonlocal` 修改嵌套作用域变量
- `UnboundLocalError` 产生的原因（赋值导致变量被视为局部）
- 循环/lambda延迟绑定的常见陷阱
