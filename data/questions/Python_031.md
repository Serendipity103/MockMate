---
category: Python
tags: [测试, unittest, pytest, 单元测试]
difficulty: 易
---

## unittest和pytest有什么区别？如何编写好的单元测试？

Python中有两种主流的测试框架：标准库的 `unittest` 和第三方的 `pytest`。请对比两者的区别，并说明如何编写高质量的单元测试。

### 参考答案

`unittest` 和 `pytest` 是Python中最常用的两种测试框架，它们在语法风格、功能和生态上有显著区别。

`unittest` 是Python标准库自带的测试框架，采用面向对象风格。测试类必须继承 `unittest.TestCase`，测试方法以 `test_` 开头，断言使用 `self.assertEqual()`、`self.assertTrue()` 等方法。优点是无需安装第三方依赖，适合简单项目或对依赖有严格限制的环境。

```python
import unittest

class TestStringMethods(unittest.TestCase):
    def test_upper(self):
        self.assertEqual("hello".upper(), "HELLO")

    def test_split(self):
        s = "hello world"
        self.assertEqual(s.split(), ["hello", "world"])

if __name__ == '__main__':
    unittest.main()
```

`pytest` 是第三方测试框架，采用函数式风格，不需要继承特定类，使用Python原生的 `assert` 语句，自动发现测试文件和测试函数。pytest支持更丰富的断言失败信息（自动显示变量值）、参数化测试、fixtures（更灵活的setup/teardown）、丰富的插件生态等。

```python
# test_string.py — pytest 风格
def test_upper():
    assert "hello".upper() == "HELLO"

def test_split():
    assert "hello world".split() == ["hello", "world"]
```

pytest的核心优势包括：第一，简洁的语法——直接用 `assert`，无需记忆断言方法名，断言失败时自动显示详细对比信息。第二，参数化测试——通过 `@pytest.mark.parametrize` 一次性测试多组数据。第三，fixtures——比 `setUp`/`tearDown` 更灵活的测试夹具，支持依赖注入和作用域控制。第四，插件生态——`pytest-cov`（覆盖率）、`pytest-mock`（mock）、`pytest-asyncio`（异步测试）等丰富插件。

```python
import pytest

@pytest.mark.parametrize("input,expected", [
    ("hello", "HELLO"),
    ("world", "WORLD"),
    ("", ""),
])
def test_upper(input, expected):
    assert input.upper() == expected

@pytest.fixture
def sample_list():
    return [3, 1, 2]

def test_sorted(sample_list):
    assert sorted(sample_list) == [1, 2, 3]
```

编写高质量单元测试的原则：第一，一个测试只验证一个行为（单一职责），测试失败时能快速定位原因。第二，遵循AAA模式——Arrange（准备数据）、Act（执行操作）、Assert（验证结果）。第三，测试应该是确定性的——不依赖外部状态（网络、时间、随机数），必要时使用mock。第四，测试命名清晰——如 `test_empty_list_raises_error` 而非 `test1`。第五，关注边界条件——空值、边界值、异常路径都需要覆盖。第六，保持测试代码与生产代码同等质量——可读、可维护、无重复。

### 考查要点

- `unittest` 面向对象风格与 `pytest` 函数式风格的对比
- `pytest` 的 `assert` 原生断言与参数化测试
- `pytest` fixtures 比 `setUp`/`tearDown` 的优势
- AAA测试模式和单一职责原则
- 测试命名规范和边界条件覆盖
