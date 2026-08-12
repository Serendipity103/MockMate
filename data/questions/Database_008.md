---
category: 数据库
tags: [Redis, 过期策略, 内存淘汰, 缓存]
difficulty: 中
---

## Redis 的过期键删除策略和内存淘汰机制是什么？

请介绍 Redis 中过期的 Key 是如何被删除的（惰性删除 + 定期删除），以及当内存使用达到上限（maxmemory）时的八种内存淘汰策略，包括它们的工作原理和适用场景。

### 参考答案

**过期键删除策略：**

Redis 采用「惰性删除 + 定期删除」组合策略：

1. **惰性删除（Lazy Expiration）**：当客户端访问某个 Key 时，Redis 先检查该 Key 是否过期，如果过期则立即删除并返回空。这种方式的优点是 CPU 友好，只在访问时才检查；缺点是如果过期的 Key 一直不被访问，就会一直占用内存，造成内存泄漏。

2. **定期删除（Active Expiration）**：Redis 默认每秒执行 10 次（由 `hz` 参数控制，`hz 10` 表示每秒 10 次）过期扫描。每次从过期字典中随机抽取 20 个 Key，删除其中已过期的 Key；如果本次扫描中有超过 25%（即 5 个以上）的 Key 过期，则继续重复扫描，但总扫描时间有上限（不超过 25ms），防止阻塞主线程。

通过惰性删除保证不返回过期数据，通过定期删除主动清理过期 Key 释放内存。

**内存淘汰机制（maxmemory-policy）：**

当 Redis 内存使用达到 `maxmemory` 限制时，触发内存淘汰：

- **noeviction**（默认）：不淘汰任何 Key，写入操作返回错误。适用于数据不可丢失的场景。

- **volatile-lru**：从设置了过期时间的 Key 中使用 LRU（Least Recently Used）算法淘汰最久未使用的 Key。

- **allkeys-lru**：从所有 Key 中使用 LRU 算法淘汰。适用于缓存场景，对所有数据一视同仁。

- **volatile-lfu**（Redis 4.0+）：从设置了过期时间的 Key 中使用 LFU（Least Frequently Used）算法淘汰最不频繁使用的 Key。LFU 相比 LRU 更能保留热点数据，因为 LRU 可能误淘汰偶尔被访问的大量冷数据。

- **allkeys-lfu**（Redis 4.0+）：从所有 Key 中使用 LFU 算法淘汰。

- **volatile-random**：从设置了过期时间的 Key 中随机淘汰。

- **allkeys-random**：从所有 Key 中随机淘汰。

- **volatile-ttl**：从设置了过期时间的 Key 中淘汰 TTL 最短（即将过期）的 Key。

**LRU vs LFU：** LRU 关注「最近是否被使用」，如果一个 Key 很久没被访问就会被淘汰；LFU 关注「被使用的频率」，即使最近被使用过，如果使用频率低也可能被淘汰。LFU 更适合存在明显冷热数据区分的场景。

**生产环境推荐：** 缓存场景使用 `allkeys-lru` 或 `allkeys-lfu`；如果缓存和数据存储混用，使用 `volatile-lru` 以保护未设置过期的持久数据。

### 考查要点

- 惰性删除 + 定期删除的工作机制
- 定期删除的采样策略和频率控制
- 八种淘汰策略的名称和使用场景
- LRU 与 LFU 算法的区别
- 根据业务场景选择合适的淘汰策略
