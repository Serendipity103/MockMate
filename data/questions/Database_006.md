---
category: 数据库
tags: [事务, 隔离级别, 并发控制]
difficulty: 中
---

## MySQL 的事务隔离级别有哪些？分别解决了哪些并发问题？

请列出 MySQL 四种事务隔离级别，并说明每种级别下可能出现的并发问题（脏读、不可重复读、幻读），以及 InnoDB 默认使用的是哪个隔离级别，为什么。

### 参考答案

**四种隔离级别（隔离性递增）：**

| 隔离级别 | 脏读 | 不可重复读 | 幻读 |
|---------|------|-----------|------|
| READ UNCOMMITTED（读未提交） | 可能 | 可能 | 可能 |
| READ COMMITTED（读已提交） | 不会 | 可能 | 可能 |
| REPEATABLE READ（可重复读） | 不会 | 不会 | 可能（InnoDB 通过 Next-Key Lock 基本解决） |
| SERIALIZABLE（串行化） | 不会 | 不会 | 不会 |

**三种并发问题解释：**

- **脏读（Dirty Read）**：事务 A 读取了事务 B 尚未提交的修改数据，如果事务 B 回滚，事务 A 读取的数据就是无效的「脏数据」。READ COMMITTED 及以上级别通过 MVCC 机制避免了脏读。

- **不可重复读（Non-Repeatable Read）**：事务 A 内两次读取同一行数据，中间事务 B 修改了该行数据并提交，导致事务 A 两次读取结果不一致。REPEATABLE READ 通过在事务开始时建立一致性快照来解决。

- **幻读（Phantom Read）**：事务 A 内两次查询同一个范围的数据，中间事务 B 在这个范围内插入了新数据并提交，导致事务 A 第二次查询出现了「幻影」行。InnoDB 的 REPEATABLE READ 通过 Next-Key Lock（间隙锁 + 行锁）基本解决了幻读问题。

InnoDB 默认使用 REPEATABLE READ，是因为它通过 MVCC 和 Next-Key Lock 在提供较高隔离性的同时保持了良好的并发性能，且在 Binlog 为 STATEMENT 格式时需要 RR 级别来保证主从数据一致性。

### 考查要点

- 四种隔离级别的名称和定义
- 脏读、不可重复读、幻读的区别
- MVCC 与隔离级别的实现关系
- InnoDB Next-Key Lock 解决幻读
- Binlog 格式与隔离级别的配合
