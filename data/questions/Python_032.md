---
category: Python
tags: [mock, patch, 测试, 单元测试]
difficulty: 中
---

## 如何使用unittest.mock进行模拟和打桩？

在编写单元测试时，经常需要模拟外部依赖（如API调用、数据库查询、文件操作）。请说明 `unittest.mock` 中的 `Mock`、`MagicMock`、`patch` 的用法。

### 参考答案

`unittest.mock` 是Python标准库中用于测试中模拟（mock）和打桩（stub）的模块。它允许用模拟对象替换被测代码的外部依赖，使测试快速、独立、可重复。

`Mock` 是核心模拟类，可以创建任意行为的模拟对象。它会自动记录所有属性访问和方法调用，支持配置返回值、副作用和断言调用。

`MagicMock` 是 `Mock` 的子类，预先实现了所有魔术方法（如 `__len__`、`__iter__`、`__getitem__` 等）。需要模拟的对象参与魔术方法运算时，使用 `MagicMock` 而非 `Mock`。

```python
from unittest.mock import Mock, MagicMock

# 配置返回值
mock_client = Mock()
mock_client.get_user.return_value = {"name": "Alice", "age": 30}
print(mock_client.get_user(1))  # {"name": "Alice", "age": 30}

# 验证调用
mock_client.get_user.assert_called_once_with(1)

# 配置异常
mock_client.delete_user.side_effect = ConnectionError("网络错误")
# mock_client.delete_user(1)  # 抛出 ConnectionError

# MagicMock 支持魔术方法
mock_list = MagicMock()
mock_list.__len__.return_value = 3
print(len(mock_list))  # 3
```

`patch` 是最常用的工具，用于在测试期间临时替换目标对象（如模块中的函数、类的方法），测试结束后自动恢复。`patch` 可以作为装饰器或上下文管理器使用，支持指定替换目标和替换对象。

```python
from unittest.mock import patch, Mock
import my_module  # 假设其中调用了 requests.get

# 作为装饰器
@patch('requests.get')
def test_fetch_data(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {"data": "test"}

    result = my_module.fetch_data("http://example.com")
    assert result == {"data": "test"}
    mock_get.assert_called_once_with("http://example.com")

# 作为上下文管理器
def test_with_context():
    with patch('requests.get') as mock_get:
        mock_get.return_value.json.return_value = {"data": "test"}
        result = my_module.fetch_data("http://example.com")
        assert result == {"data": "test"}

# 自动生成mock并注入
@patch('requests.get')
@patch('time.sleep')  # 多个patch，参数从下到上注入
def test_multiple_patches(mock_sleep, mock_get):
    my_module.fetch_with_retry("http://example.com")
    assert mock_get.call_count == 1
    assert mock_sleep.call_count == 0  # 成功则不sleep
```

`patch` 的目标路径很重要：patch的是对象被**使用**的位置，而非定义位置。例如，如果模块A中写了 `from requests import get`，那么应该patch `A.get` 而非 `requests.get`。这是因为 `from ... import` 创建的是新的引用，patch原始位置不会影响已导入的引用。

`side_effect` 是比 `return_value` 更灵活的特性，可以指定一个可迭代对象（每次调用返回不同值）、一个异常（调用时抛出）或一个函数（动态计算返回值）。这使得可以模拟复杂的行为序列，如"前两次失败第三次成功"的重试场景。

### 考查要点

- `Mock` 与 `MagicMock` 的区别（魔术方法支持）
- `return_value` 和 `side_effect` 的配置方式
- `patch` 装饰器/上下文管理器的使用及参数注入顺序
- patch目标路径应是被使用位置而非定义位置的原则
- `assert_called_once_with` 等调用验证方法
