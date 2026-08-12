---
category: 数据库
tags: [事务, MVCC, 并发控制, MySQL]
difficulty: 中
---

## 什么是 MVCC（多版本并发控制）？请解释 InnoDB 中 MVCC 的实现原理。

请说明 MVCC 的核心思想、它如何在不加锁的情况下实现事务隔离，以及 InnoDB 中 MVCC 涉及到的重要概念：隐藏列（DB_TRX_ID、DB_ROLL_PTR、DB_ROW_ID）、undo log、Read View 以及快照读的实现流程。

### 参考答案

MVCC（Multi-Version Concurrency Control，多版本并发控制）的核心思想是通过维护数据的多个历史版本，使读操作不加锁即可读取到一致的数据快照，从而在保证事务隔离性的同时大幅提升并发读性能。MVCC 实现了「读不阻塞写、写不阻塞读」的并发模型。

**InnoDB MVCC 实现要点：**

1. **隐藏列**：InnoDB 为每行数据添加三个隐藏列：
   - `DB_TRX_ID`（6 字节）：最近修改该行的事务 ID
   - `DB_ROLL_PTR`（7 字节）：指向 undo log 中该行上一个版本的指针
   - `DB_ROW_ID`（6 字节）：行 ID（当没有主键时使用）

2. **undo log 版本链**：每次修改数据时，先将当前版本拷贝到 undo log，然后修改数据并更新 DB_TRX_ID 和 DB_ROLL_PTR。undo log 中的多个版本通过 DB_ROLL_PTR 指针形成一条版本链，链头是最新版本。

3. **Read View（读视图）**：在事务进行快照读时创建，包含当前活跃事务 ID 列表。Read View 通过比较行数据的 DB_TRX_ID 与 Read View 中的信息来判断该版本是否对当前事务可见：
   - 如果 DB_TRX_ID < Read View 的最小事务 ID，该版本可见（由已提交事务修改）
   - 如果 DB_TRX_ID 在活跃事务列表中，不可见（由未提交事务修改），沿版本链回退
   - 如果 DB_TRX_ID = 当前事务 ID，可见（自己修改的）

4. **快照读 vs 当前读**：普通 SELECT 是快照读，读的是可见版本；`SELECT ... FOR UPDATE`、`SELECT ... LOCK IN SHARE MODE`、UPDATE、DELETE、INSERT 是当前读，始终读最新版本并加锁。

MVCC 只在 READ COMMITTED 和 REPEATABLE READ 隔离级别下生效，两者的区别在于 Read View 的生成时机：RC 级别每次快照读都生成新的 Read View，RR 级别只在事务第一次快照读时生成一次。

### 考查要点

- MVCC 无锁读的核心思想
- 隐藏列和 undo log 版本链结构
- Read View 的可见性判断规则
- RC 与 RR 隔离级别下 Read View 生成时机差异
- 快照读与当前读的区别
