---
category: 算法
tags: [哈希碰撞, 开放寻址法, 拉链法, 哈希冲突]
difficulty: 中
---

## 哈希碰撞（Hash Collision）解决策略

哈希碰撞是指不同的 key 通过哈希函数映射到同一个数组索引位置。请详细阐述以下碰撞解决策略，并给出示例代码：

1. **分离链表法（Separate Chaining）**：每个桶维护一个链表（或红黑树）
2. **开放寻址法（Open Addressing）**：
   - 线性探测（Linear Probing）
   - 二次探测（Quadratic Probing）
   - 双哈希（Double Hashing）

请分析各种策略的优缺点，以及为什么 Java HashMap 在 Java 8 中将链表改为红黑树。

### 参考答案

哈希碰撞是哈希表设计中不可避免的问题。解决策略主要分为两大类：

**分离链表法（链地址法）**：每个桶维护一个链表，碰撞时新元素追加到链表尾部（或头部）。优点是实现简单、装载因子可大于 1、删除方便；缺点是内存碎片化、缓存不友好（链表节点分散）。Java 7 及之前的 HashMap 使用此方式。Java 8 优化：当链表长度超过 8 时转化为红黑树，搜索时间从 O(n) 降为 O(log n)，有效抵御哈希碰撞攻击——攻击者精心构造大量碰撞 key 导致链表退化为 O(n) 的拒绝服务攻击。

**开放寻址法**：所有元素直接存储在数组中，通过探测序列寻找空位。
- **线性探测**：`index = (hash + i) % capacity`。实现最简单、缓存友好，但会产生"一次聚集"（primary clustering）——连续的已占用位置形成簇，新元素更容易落入簇中。
- **二次探测**：`index = (hash + i²) % capacity`。减少一次聚集，但可能导致"二次聚集"（secondary clustering）——相同初始哈希的元素探测序列相同。
- **双哈希**：`index = (hash1 + i × hash2) % capacity`。使用第二个独立哈希函数生成步长，几乎消除聚集问题，但需要保证 hash2 与 capacity 互质。

删除操作在开放寻址中较复杂：不能简单置空（会打断探测链），通常使用惰性删除（标记为删除状态）。ThreadLocal 的 ThreadLocalMap 使用线性探测的开放寻址法。

```java
// 开放寻址法 - 线性探测
class LinearProbingHashMap<K, V> {
    private K[] keys;
    private V[] values;
    private boolean[] deleted;
    private int size, capacity;
    
    public void put(K key, V value) {
        int idx = hash(key);
        int i = 0;
        while (keys[idx] != null && !keys[idx].equals(key)) {
            idx = (idx + 1) % capacity;
        }
        if (keys[idx] == null) {
            keys[idx] = key;
            size++;
        }
        values[idx] = value;
        if ((double) size / capacity > 0.5) rehash();
    }
    
    public V get(K key) {
        int idx = hash(key);
        while (keys[idx] != null) {
            if (keys[idx].equals(key)) return values[idx];
            idx = (idx + 1) % capacity;
        }
        return null;
    }
    
    public void remove(K key) {
        int idx = hash(key);
        while (keys[idx] != null) {
            if (keys[idx].equals(key)) {
                keys[idx] = null; // 简化版，实际需惰性删除
                size--; return;
            }
            idx = (idx + 1) % capacity;
        }
    }
}
```

### 考查要点

- 分离链表法 vs 开放寻址法的核心区别和选择依据
- 线性探测的一次聚集（Primary Clustering）问题及成因
- 二次探测的步长计算公式（i²）和二次聚集问题
- 双哈希如何消除聚集：hash2 需与容量互质且不为 0
- 开放寻址中删除操作的惰性删除策略
- Java 8 HashMap 链表转红黑树的阈值（8）及其安全意义（防 DDoS）
