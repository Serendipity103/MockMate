---
category: 算法
tags: [链表, LRU缓存, 哈希表, 双向链表, 设计题]
difficulty: 难
---

## LRU 缓存机制（LRU Cache）

设计和实现一个 LRU（Least Recently Used，最近最少使用）缓存机制。它应该支持以下操作：
- `get(key)`：如果关键字 key 存在于缓存中，则返回关键字的值，否则返回 -1
- `put(key, value)`：如果关键字已经存在，则变更其数据值；如果关键字不存在，则插入该组 key-value。当缓存容量达到上限时，应该在插入新数据之前删除最久未使用的数据值

要求 get 和 put 操作的时间复杂度均为 O(1)。

**示例**：
```
LRUCache cache = new LRUCache(2);  // 缓存容量为 2

cache.put(1, 1);
cache.put(2, 2);
cache.get(1);       // 返回 1
cache.put(3, 3);    // 该操作会使 key 2 作废
cache.get(2);       // 返回 -1 (未找到)
cache.put(4, 4);    // 该操作会使 key 1 作废
cache.get(1);       // 返回 -1 (未找到)
cache.get(3);       // 返回 3
cache.get(4);       // 返回 4
```

### 参考答案

LRU Cache 是面试中最重要的设计题之一，核心在于组合使用哈希表和双向链表。哈希表提供 O(1) 的键值查找，双向链表维护访问顺序——最近访问的节点放在链表头部，最久未访问的在尾部。

需要自定义双向链表节点类，包含 key、value、prev、next 四个字段。LRUCache 内部维护 head 哨兵节点和 tail 哨兵节点（简化边界处理），以及容量 capacity 和哈希表。

put 操作：若 key 已存在，更新 value 并将节点移到头部；若 key 不存在，创建新节点加入头部，若超出容量则删除尾部节点并从哈希表中移除。get 操作：在哈希表中查找，找到则将对应节点移到头部并返回 value，否则返回 -1。

双向链表的增删操作需要正确处理四个指针的衔接。使用 recentlyUsed（链表头部）和 leastRecentlyUsed（链表尾部）的命名有助于理解设计意图。Java 中可直接使用 LinkedHashMap 简化实现，但面试中通常要求手写。

```java
class LRUCache {
    class Node {
        int key, value;
        Node prev, next;
        Node(int k, int v) { key = k; value = v; }
    }
    
    private Map<Integer, Node> cache;
    private Node head, tail;
    private int capacity;
    
    public LRUCache(int capacity) {
        this.capacity = capacity;
        cache = new HashMap<>();
        head = new Node(0, 0);
        tail = new Node(0, 0);
        head.next = tail;
        tail.prev = head;
    }
    
    public int get(int key) {
        Node node = cache.get(key);
        if (node == null) return -1;
        moveToHead(node);
        return node.value;
    }
    
    public void put(int key, int value) {
        Node node = cache.get(key);
        if (node != null) {
            node.value = value;
            moveToHead(node);
        } else {
            Node newNode = new Node(key, value);
            cache.put(key, newNode);
            addToHead(newNode);
            if (cache.size() > capacity) {
                Node removed = removeTail();
                cache.remove(removed.key);
            }
        }
    }
    
    private void addToHead(Node node) {
        node.next = head.next;
        node.prev = head;
        head.next.prev = node;
        head.next = node;
    }
    
    private void removeNode(Node node) {
        node.prev.next = node.next;
        node.next.prev = node.prev;
    }
    
    private void moveToHead(Node node) {
        removeNode(node);
        addToHead(node);
    }
    
    private Node removeTail() {
        Node node = tail.prev;
        removeNode(node);
        return node;
    }
}
```

### 考查要点

- 哈希表 + 双向链表的组合设计思想
- 哨兵节点（head/tail dummy）简化边界处理的技巧
- 双向链表的增删操作中指针修改顺序
- get/put 均为 O(1) 时间的实现保证
- 设计题的代码组织：内部类、私有辅助方法、清晰的命名
- 扩展：LFU 缓存（按访问频率淘汰）、带过期时间的 LRU
