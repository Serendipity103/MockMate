---
category: 数据库
tags: [Redis, 数据结构, 缓存]
difficulty: 中
---

## Redis 有哪些基本数据类型？分别适用于什么场景？

请列举 Redis 的基本数据类型，并说明每种类型的底层实现数据结构和典型应用场景，如 String 的简单键值缓存、Hash 的对象存储、List 的消息队列、Set 的去重和交集运算、Sorted Set 的排行榜等。

### 参考答案

**Redis 五大基本数据类型：**

1. **String（字符串）**：最基础的类型，底层为 SDS（Simple Dynamic String），可存储字符串、整数、浮点数。支持自增自减、位操作等。
   - 场景：缓存 JSON 序列化对象、计数器（INCR）、分布式锁（SET NX EX）、Session 共享、限流器。

2. **Hash（哈希）**：键值对集合，底层在数据量小时使用 ziplist（压缩列表），大时使用 hashtable。
   - 场景：存储用户对象（用户 ID 为 Key，各字段为 Field-Value 对，如 `HSET user:1001 name "张三" age 25`），相比 String 存储整个 JSON，Hash 可以单独更新某个字段，节省网络开销。

3. **List（列表）**：有序可重复的双向链表，底层在数据量小时使用 ziplist（后改为 quicklist 即 ziplist 组成的双向链表）。
   - 场景：消息队列（LPUSH + RPOP 或 BLPOP 阻塞消费）、最新消息列表、时间线、栈操作。

4. **Set（集合）**：无序不重复集合，底层在数据量小且元素为整数时使用 intset，大时使用 hashtable。
   - 场景：用户标签去重、共同好友（SINTER 交集）、抽奖去重、点赞用户集合。

5. **Sorted Set（有序集合）**：每个元素关联一个 score，按 score 排序。底层使用 skiplist（跳表）+ hashtable。
   - 场景：排行榜（ZADD 添加分数，ZRANGE 按排名获取）、延时队列（score 为执行时间戳，ZRANGEBYSCORE 获取到期任务）、带权重的标签系统。

**高级类型：**
- **Bitmap**：基于 String 的位图，适合签到统计、活跃用户统计
- **HyperLogLog**：基数统计，适合 UV 统计
- **GEO**：地理位置，基于 Sorted Set 实现，适合附近的人、距离计算
- **Stream**：消息流，支持消费者组，适合可靠消息队列

### 考查要点

- 五种基本数据类型与底层数据结构
- 每种类型的典型应用场景
- Hash 与 String 存储对象的选择权衡
- Sorted Set 的排行和延时队列应用
- 高级数据结构和适用场景
