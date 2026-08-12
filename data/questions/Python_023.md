---
category: Python
tags: [内存泄漏, 内存优化, 垃圾回收]
difficulty: 中
---

## 如何排查和解决Python中的内存泄漏问题？

在Python开发中，有时会遇到内存持续增长不释放的问题。请说明Python中常见的内存泄漏原因，以及如何排查和解决这些问题。

### 参考答案

Python中的内存泄漏与C/C++不同——Python有自动垃圾回收，但仍然会因为设计不当导致"逻辑上的内存泄漏"，即对象虽然可以被回收，但由于被意外引用而无法释放。

常见内存泄漏原因有以下几类：

第一类，循环引用中的 `__del__` 方法。在Python 3.4之前，带 `__del__` 的循环引用对象无法被GC回收。虽然Python 3.4+已解决此问题，但在某些边界情况仍可能泄漏。解决方法是避免实现 `__del__`，或使用 `weakref.finalize` 替代。

第二类，全局变量或类属性的意外持有。全局列表、字典、类级别的容器如果不断追加引用而不清理，会阻止对象被回收。

第三类，闭包持有大对象。闭包捕获的变量引用会在闭包存活期间一直存在。如果闭包长期存活（如注册的回调函数），其捕获的大对象也会泄漏。

第四类，缓存未设上限。`functools.lru_cache` 有 `maxsize` 参数限制，但自定义缓存如果无限制增长会导致内存泄漏。

第五类，C扩展中的引用计数错误。C扩展代码中如果 `Py_INCREF` 后忘记 `Py_DECREF`，会导致引用计数永不归零。

排查工具和方法：

```python
import gc
import objgraph  # 第三方库 pip install objgraph

# 1. 查看引用最多的对象类型
objgraph.show_most_common_types()

# 2. 查找特定类型的引用链
objgraph.find_backref_chain(obj, objgraph.is_proper_module)

# 3. 查看循环引用
objgraph.show_growth()

# 4. 使用 tracemalloc 追踪内存分配
import tracemalloc
tracemalloc.start()

# 运行代码...

snapshot = tracemalloc.take_snapshot()
top_stats = snapshot.statistics('lineno')
for stat in top_stats[:10]:
    print(stat)
```

`tracemalloc` 是Python 3.4+内置的内存分配追踪模块，可以精确定位内存分配的代码位置。通过对比两个快照可以找到内存增长的具体来源：

```python
snapshot1 = tracemalloc.take_snapshot()
# 运行可疑代码
snapshot2 = tracemalloc.take_snapshot()
diff = snapshot2.compare_to(snapshot1, 'lineno')
for stat in diff[:10]:
    print(stat)
```

解决策略：第一，对缓存使用 `weakref.WeakValueDictionary` 或 `functools.lru_cache(maxsize=N)` 限制大小。第二，对回调注册使用弱引用，避免闭包长期持有大对象。第三，对需要手动管理的资源使用 `with` 上下文管理器。第四，对长生命周期的全局容器定期清理。第五，使用 `gc.collect()` 在合适时机手动触发回收。第六，对C扩展仔细审查引用计数的平衡性。

### 考查要点

- Python逻辑内存泄漏的常见原因（循环引用、全局容器、闭包、缓存、C扩展）
- `tracemalloc` 追踪内存分配位置的方法
- `objgraph` 库分析对象引用链和增长趋势
- 通过快照对比定位内存增长来源
- 弱引用、`lru_cache`、上下文管理器等预防措施
