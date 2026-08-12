---
category: Python
tags: [调试, pdb, logging, 异常处理]
difficulty: 中
---

## Python中有哪些调试技巧？如何使用pdb进行交互式调试？

在Python开发中，调试是日常工作中不可或缺的环节。请说明Python中常用的调试方法和工具，重点介绍 `pdb` 的使用。

### 参考答案

Python提供了多种调试手段，从简单的print调试到专业的交互式调试器，各有适用场景。

**print调试与logging：** 最基础的调试方式是 `print()`，适合快速验证。但生产代码中应使用 `logging` 模块，它支持日志级别（DEBUG、INFO、WARNING、ERROR、CRITICAL）、输出到不同目标（文件、控制台）、格式化和时间戳等。

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
logger = logging.getLogger(__name__)

def process_data(data):
    logger.debug(f"开始处理: {data}")
    # ... 处理逻辑
    logger.info("处理完成")
```

**pdb交互式调试器：** `pdb` 是Python标准库内置的调试器，可以在程序运行时设置断点、检查变量、单步执行、动态修改变量。使用方式有三种：

```python
# 方式1: 代码中插入断点
import pdb; pdb.set_trace()
# Python 3.7+ 更简洁:
breakpoint()

# 方式2: 命令行启动
# python -m pdb script.py

# 方式3: 事后调试（程序崩溃后）
import pdb
try:
    # 可能出错的代码
    result = 1 / 0
except Exception:
    pdb.post_mortem()
```

pdb进入交互模式后，常用命令包括：

- `n` (next)：执行下一行，不进入函数
- `s` (step)：执行下一行，进入函数内部
- `c` (continue)：继续执行直到下一个断点
- `b` (break)：设置断点，如 `b 20` 或 `b my_func`
- `p` (print)：打印表达式值，如 `p variable`
- `pp`：美化打印（pretty print）
- `l` (list)：显示当前代码上下文
- `w` (where)：显示调用栈
- `u`/`d`：在调用栈中上下移动
- `a` (args)：显示当前函数的参数
- `q` (quit)：退出调试器
- `!`：执行Python语句，如 `!x = 10` 修改变量值

```python
def calculate(x, y):
    result = x * y
    breakpoint()  # 程序在此暂停
    result += 100
    return result

calculate(5, 3)
# 进入 pdb 后:
# > result = x * y 已执行, result=15
# (Pdb) p x
# 5
# (Pdb) p result
# 15
# (Pdb) !result = 0  # 动态修改
# (Pdb) c
```

**第三方调试工具：** IPython的 `%debug` 魔法命令在异常后自动进入调试器。`ipdb` 是 `pdb` 的增强版，提供语法高亮和自动补全。VSCode和PyCharm集成了可视化调试器，支持断点、条件断点、日志断点、watch表达式等。

**异常追踪：** 当程序崩溃时，traceback信息是定位问题的关键。`traceback` 模块可以格式化异常信息。Python 3.11+改进了异常链追踪，能精确定位导致异常的精确表达式位置。

调试策略：先缩小范围（二分注释法、日志分段）、再深入细节（断点单步）。对于偶发性bug，检查多线程竞态、时区/时间依赖、随机数种子等。对于性能问题，使用 `cProfile` 定位瓶颈而非猜测。

### 考查要点

- `logging` 模块替代 `print` 用于生产日志记录
- `pdb` 三种使用方式（代码断点、命令行、事后调试）
- pdb核心命令（`n`/`s`/`c`/`b`/`p`/`l`/`w`/`!`）
- `breakpoint()`（3.7+）作为标准断点函数
- 调试策略：缩小范围→深入细节→偶发bug排查
