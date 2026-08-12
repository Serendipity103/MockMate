---
category: 算法
tags: [哈希表, HashMap, 哈希函数, 数据结构]
difficulty: 中
---

## 哈希表设计与实现

请设计并实现一个简单的哈希表，支持 put(key, value)、get(key)、remove(key) 操作。请回答以下问题：

1. 如何设计哈希函数？为什么好的哈希函数需要均匀分布？
2. 为什么 HashMap 的容量通常选择 2 的幂次方？
3. 什么情况下会发生哈希碰撞？有哪些解决碰撞的方法？
4. 分析哈希表的装载因子（load factor）以及何时需要扩容（rehashing）

**示例**：
```
MyHashMap map = new MyHashMap();
map.put(1, "apple");
map.put(2, "banana");
map.get(1);    // 返回 "apple"
map.remove(2);
map.get(2);    // 返回 null
```

### 参考答案

哈希表通过哈希函数将 key 映射到数组索引，实现 O(1) 平均时间复杂度的增删查操作。核心组件包括哈希函数、底层数组、碰撞解决策略和动态扩容机制。

哈希函数设计原则：计算简单高效、分布均匀（减少碰撞）、确定性（同一 key 总是产生相同哈希值）。常用方法包括除留余数法（key.hashCode() % capacity）、乘法哈希等。Java HashMap 通过 `(n - 1) & hash` 实现取模，其中 n 为 2 的幂，位运算比取模快。

容量选择 2 的幂次方的好处：取模运算可优化为位运算（hash & (n-1)）；扩容时 rehash 更高效——元素在新数组中要么在原位置，要么在原位置 + 原容量。

装载因子 = 元素数量 / 数组容量。当装载因子超过阈值（Java HashMap 为 0.75）时触发扩容（通常扩大为 2 倍），所有元素需要重新哈希到新数组。阈值 0.75 在空间利用和时间性能之间取得平衡——过低浪费空间，过高增加碰撞概率。

```java
class MyHashMap<K, V> {
    static class Node<K, V> {
        K key; V value; Node<K, V> next;
        Node(K k, V v) { key = k; value = v; }
    }
    
    private Node<K, V>[] buckets;
    private int size;
    private static final double LOAD_FACTOR = 0.75;
    private static final int INITIAL_CAPACITY = 16;
    
    public MyHashMap() {
        buckets = new Node[INITIAL_CAPACITY];
    }
    
    private int hash(K key) {
        return (key.hashCode() & 0x7FFFFFFF) % buckets.length;
    }
    
    public void put(K key, V value) {
        int idx = hash(key);
        Node<K, V> curr = buckets[idx];
        while (curr != null) {
            if (curr.key.equals(key)) { curr.value = value; return; }
            curr = curr.next;
        }
        Node<K, V> newNode = new Node<>(key, value);
        newNode.next = buckets[idx];
        buckets[idx] = newNode;
        size++;
        if ((double) size / buckets.length > LOAD_FACTOR) rehash();
    }
    
    public V get(K key) {
        Node<K, V> curr = buckets[hash(key)];
        while (curr != null) {
            if (curr.key.equals(key)) return curr.value;
            curr = curr.next;
        }
        return null;
    }
    
    public void remove(K key) {
        int idx = hash(key);
        Node<K, V> curr = buckets[idx], prev = null;
        while (curr != null) {
            if (curr.key.equals(key)) {
                if (prev == null) buckets[idx] = curr.next;
                else prev.next = curr.next;
                size--; return;
            }
            prev = curr; curr = curr.next;
        }
    }
    
    private void rehash() {
        Node<K, V>[] old = buckets;
        buckets = new Node[old.length * 2];
        size = 0;
        for (Node<K, V> node : old) {
            while (node != null) {
                put(node.key, node.value);
                node = node.next;
            }
        }
    }
}
```

### 考查要点

- 哈希函数的设计原则：均匀分布、确定性、高效计算
- 容量为 2 的幂的优化（位运算取模、扩容时 rehash 简化）
- 装载因子的含义和扩容阈值的选取（0.75 的 trade-off）
- 扩容（rehash）的触发条件和实现
- equals() 和 hashCode() 的契约关系：相等的对象必须有相同的 hashCode
- 关键哈希值 `0x7FFFFFFF` 去掉符号位，保证取模结果为非负索引
