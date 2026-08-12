---
category: 数据库
tags: [SQL优化, JOIN, 执行计划]
difficulty: 中
---

## SQL 中常见的 JOIN 类型有哪些？如何优化 JOIN 查询？

请列出 INNER JOIN、LEFT JOIN、RIGHT JOIN、FULL OUTER JOIN 和 CROSS JOIN 的定义与区别，并结合执行计划（EXPLAIN）说明如何优化 JOIN 查询的性能，包括驱动表选择、索引使用、避免笛卡尔积等。

### 参考答案

**常见 JOIN 类型：**

| JOIN 类型 | 说明 |
|-----------|------|
| INNER JOIN | 返回两个表中匹配的行（交集） |
| LEFT JOIN | 返回左表所有行，右表不匹配时填充 NULL |
| RIGHT JOIN | 返回右表所有行，左表不匹配时填充 NULL |
| FULL OUTER JOIN | 返回两表所有行，不匹配时填充 NULL（MySQL 不直接支持，需用 UNION） |
| CROSS JOIN | 笛卡尔积，两表每行都与另一表每行组合 |

**JOIN 底层实现算法：**

- **Nested-Loop Join（NLJ）**：外层表（驱动表）每行都去内层表中匹配。如果内层表的关联字段有索引，则用索引快速查找（Index Nested-Loop Join）。
- **Block Nested-Loop Join（BNLJ）**：内层表没有索引时，将外层表数据分批读入 Join Buffer，然后在内存中匹配（MySQL 8.0.18+ 已用 Hash Join 替代）。

**JOIN 优化策略：**

1. **小表驱动大表**：永远让小表（行数少的表）作为驱动表。在 LEFT JOIN 中左表是驱动表，在 INNER JOIN 中 MySQL 优化器会自动选择小表作为驱动表。可以使用 `STRAIGHT_JOIN` 强制指定驱动表。

2. **关联列建立索引**：JOIN 条件中的列（如 `ON a.id = b.aid`）必须在被驱动表上建立索引，使 Index Nested-Loop Join 生效，将被驱动表的扫描从全表扫描降为索引查找。

3. **减少 JOIN 表数量**：建议单个查询 JOIN 不超过 3 张表。过多 JOIN 不仅使 SQL 难以维护，也会导致优化器搜索空间爆炸，执行计划不稳定。

4. **避免笛卡尔积**：确保 JOIN 语句都有正确的 ON 条件。数据库在 `JOIN ... ON 1=1` 或忘记写 ON 时会进行笛卡尔积，产生 M×N 行的中间结果。

5. **使用覆盖索引**：SELECT 只选择需要的列，构建覆盖索引使得被驱动表的查询不用回表。

6. **用小结果集驱动**：在驱动表上使用 WHERE 条件提前过滤，减少驱动表的数据量。

**EXPLAIN 分析 JOIN 的关键字段**：`type` 字段的 `eq_ref` 说明使用了主键或唯一索引做等值关联，性能最优；`ref` 表示使用了普通索引关联；`ALL` 表示全表扫描，需优化。

### 考查要点

- 五种 JOIN 类型的区别
- NLJ、BNLJ、Hash Join 三种算法
- 小表驱动大表原则
- 被驱动表关联列建索引
- EXPLAIN 中 type 字段对 JOIN 性能的判断
