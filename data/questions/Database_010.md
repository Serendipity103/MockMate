---
category: 数据库
tags: [Redis, 持久化, RDB, AOF]
difficulty: 中
---

## Redis 的持久化机制有哪些？RDB 和 AOF 的区别以及各自优缺点是什么？

请详细介绍 RDB（快照持久化）和 AOF（追加文件持久化）的工作原理、配置方式、触发策略，以及在生产环境中如何选择合适的持久化方案。同时说明 Redis 4.0 引入的混合持久化机制。

### 参考答案

**RDB（Redis DataBase）快照持久化：**
- 原理：在指定时间间隔内，将内存中的数据快照写入磁盘，生成 `.rdb` 二进制文件。Redis fork 出一个子进程执行实际的持久化工作，主进程继续处理请求（Copy-On-Write 机制）。
- 触发方式：SAVE（阻塞主进程）、BGSAVE（fork 子进程异步执行）、配置文件中 `save <seconds> <changes>` 规则自动触发。
- 优点：文件紧凑，适合全量备份和灾难恢复；fork 子进程处理，对主进程影响小；大数据集恢复速度快。
- 缺点：在两次快照之间发生宕机会丢失最近一次快照之后的所有数据；fork 子进程在大数据集下可能耗时较长，造成短暂的服务不可用。

**AOF（Append Only File）追加文件持久化：**
- 原理：将每个写操作命令追加记录到 AOF 文件中，重启时通过重放 AOF 文件中的命令恢复数据。AOF 文件会随时间增大，Redis 提供 AOF rewrite 机制（BGREWRITEAOF）重新生成紧凑的 AOF 文件。
- 同步策略：`appendfsync always`（每次写都同步，最安全但慢）、`everysec`（每秒同步一次，推荐）、`no`（由操作系统决定，不安全）。
- 优点：数据安全性更高，`everysec` 配置下最多丢失 1 秒数据；AOF 文件可读性强（RESP 协议格式）；rewrite 机制控制文件大小。
- 缺点：AOF 文件通常比 RDB 大；恢复速度比 RDB 慢；频繁写入性能略低于 RDB。

**Redis 4.0 混合持久化：**
RDB 作为全量数据快照写入 AOF 文件头部，之后的增量写入以 AOF 格式追加。重启时先加载 RDB 部分（恢复快），再重放后续 AOF 命令（数据完整），兼顾了恢复速度和数据安全性。配置：`aof-use-rdb-preamble yes`。

**生产环境建议：** 同时开启 RDB 和 AOF（混合持久化），RDB 用于定期冷备，AOF 保证数据不丢失。`appendfsync everysec` 是性能与安全的最佳平衡。

### 考查要点

- RDB 的 fork + COW 工作原理
- AOF 的增量追加和 rewrite 机制
- 两种持久化的优缺点对比
- 混合持久化的设计思路
- appendfsync 三种策略的权衡
