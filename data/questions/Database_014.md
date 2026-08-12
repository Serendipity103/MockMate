---
category: 数据库
tags: [SQL优化, 慢查询, 性能分析]
difficulty: 难
---

## 如何系统化地进行慢查询分析和优化？请描述完整的排查流程。

假设线上数据库出现性能问题，大量查询变慢。请描述你的排查思路和工具使用，包括慢查询日志配置、EXPLAIN 执行计划分析、Profiling 工具使用、索引优化、SQL 改写等步骤，并给出具体的优化建议。

### 参考答案

**完整排查与优化流程：**

**第一步：开启并分析慢查询日志**
```sql
-- 开启慢查询日志
SET GLOBAL slow_query_log = ON;
SET GLOBAL long_query_time = 1;          -- 超过 1 秒记录
SET GLOBAL log_queries_not_using_indexes = ON;  -- 记录未使用索引的查询
SET GLOBAL log_slow_admin_statements = ON;
```
使用 `mysqldumpslow` 或 `pt-query-digest`（Percona Toolkit）工具分析慢查询日志，按执行时间、执行次数排序，找出 Top N 慢 SQL。

```bash
mysqldumpslow -s t -t 10 slow.log         # 按时间排序 Top 10
pt-query-digest slow.log > report.txt      # 生成详细分析报告
```

**第二步：分析单个 SQL 的执行计划（EXPLAIN）**
```sql
EXPLAIN SELECT * FROM orders WHERE user_id = 1001 AND status = 'paid';
```
关键字段解读：
- `type`：连接类型，从优到差：system > const > eq_ref > ref > range > index > ALL。至少应达到 `range` 级别。
- `key`：实际使用的索引，应看是否使用了预期的索引。
- `rows`：估计扫描行数，越小越好。
- `Extra`：额外信息，`Using filesort`（需要文件排序优化）、`Using temporary`（需要临时表优化）、`Using index`（覆盖索引，好）、`Using where`（使用了 WHERE 过滤）。
- `key_len`：索引中使用的字节数，帮助判断联合索引命中了哪些列。

**第三步：索引优化**
- 为 WHERE、JOIN、ORDER BY、GROUP BY 涉及的列创建索引。
- 对联合索引检查是否满足最左前缀原则。
- 使用覆盖索引避免回表：将 SELECT 频繁查询的列加入联合索引。
- 对于排序字段，利用索引有序性避免 filesort：确保索引列顺序与 ORDER BY 一致。
- 使用 `SHOW PROFILES` 或 `performance_schema` 分析 SQL 各阶段耗时。

**第四步：SQL 改写优化**
- LIMIT 大偏移量优化：`LIMIT 1000000, 10` 改为基于索引条件的子查询 `WHERE id > last_id ORDER BY id LIMIT 10`（基于游标的分页）。
- COUNT 优化：`SELECT COUNT(*)` 在 MyISAM 中 O(1) 返回，InnoDB 中需全索引扫描。对不要求精确值的 COUNT 可用 EXPLAIN 的近似值或定期汇总统计。
- 避免 SELECT *，只查询需要的列，减少数据传输和内存占用。
- 将子查询改写为 JOIN（有时 IN 子查询性能差，优化器可能转换为半连接）。
- 使用批量操作代替逐条操作：`INSERT INTO ... VALUES (1),(2),(3)` 而非多次 INSERT。
- 避免在 WHERE 子句中对字段进行 NULL 值判断，合理使用默认值。

**第五步：数据库层优化**
- 检查表数据量和碎片率：`OPTIMIZE TABLE` 清理碎片。
- 调优 InnoDB 缓冲池大小（`innodb_buffer_pool_size`，建议设为物理内存的 50%-80%）。
- 分析锁等待：通过 `SHOW ENGINE INNODB STATUS` 和 `information_schema.innodb_locks` 检查锁竞争。

**工具总结：**
| 工具 | 用途 |
|------|------|
| `mysqldumpslow` | 慢查询日志分析 |
| `pt-query-digest` | 专业慢查询分析（Percona） |
| `EXPLAIN / EXPLAIN FORMAT=JSON` | 执行计划分析 |
| `SHOW PROFILES` | SQL 执行各阶段时间分析 |
| `SHOW PROCESSLIST` | 当前运行查询查看 |
| `performance_schema` | 详细性能监控 |

### 考查要点

- 慢查询日志配置和分析工具
- EXPLAIN 各字段的含义和优化判断
- 覆盖索引、索引排序优化
- LIMIT 大偏移量深分页优化
- 子查询转 JOIN、批量操作等 SQL 改写技巧
- InnoDB 缓冲池等参数调优
