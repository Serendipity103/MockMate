---
category: 算法
tags: [链表, 链表反转, 双指针]
difficulty: 易
---

## 反转链表（Reverse Linked List）

反转一个单链表。请分别实现迭代法和递归法，并分析两种方法的优缺点。

**进阶**：反转链表中从位置 m 到 n 的部分（1 ≤ m ≤ n ≤ 链表长度）。

**示例**：
```
输入: 1 -> 2 -> 3 -> 4 -> 5 -> NULL
输出: 5 -> 4 -> 3 -> 2 -> 1 -> NULL

进阶 - 输入: 1 -> 2 -> 3 -> 4 -> 5, m = 2, n = 4
输出: 1 -> 4 -> 3 -> 2 -> 5
```

### 参考答案

链表反转是链表操作的基本功。迭代法使用三个指针 prev、curr、next，遍历链表同时改变指针方向。核心步骤：保存 next = curr.next，将 curr.next 指向 prev，然后 prev 和 curr 同步前移。时间复杂度 O(n)，空间 O(1)。

递归法利用函数调用栈实现隐式反转。递归到链表尾部，回溯时让当前节点的下一个节点指向当前节点（head.next.next = head），并将当前节点的 next 置空切断环。递归法代码简洁但空间复杂度 O(n)（调用栈深度），对于极长链表可能栈溢出。

部分链表反转（m 到 n）需要先定位到第 m-1 个节点，然后对后续 n-m+1 个节点执行标准的链表反转，最后正确连接前后部分。这要求维护反转区间的前驱和后继节点，考验对链表指针操作的掌握程度。

```java
// 迭代法
public ListNode reverseList(ListNode head) {
    ListNode prev = null, curr = head;
    while (curr != null) {
        ListNode next = curr.next;
        curr.next = prev;
        prev = curr;
        curr = next;
    }
    return prev;
}

// 递归法
public ListNode reverseListRecursive(ListNode head) {
    if (head == null || head.next == null) return head;
    ListNode newHead = reverseListRecursive(head.next);
    head.next.next = head;
    head.next = null;
    return newHead;
}

// 部分反转 (m 到 n)
public ListNode reverseBetween(ListNode head, int m, int n) {
    ListNode dummy = new ListNode(0, head);
    ListNode pre = dummy;
    for (int i = 0; i < m - 1; i++) pre = pre.next;
    ListNode curr = pre.next;
    for (int i = 0; i < n - m; i++) {
        ListNode next = curr.next;
        curr.next = next.next;
        next.next = pre.next;
        pre.next = next;
    }
    return dummy.next;
}
```

### 考查要点

- 迭代法反转：三指针操作，指针重定向的精确顺序
- 递归法反转：理解递归调用栈和 head.next.next 的含义
- 哨兵节点（dummy node）在处理头节点可能变化时的应用
- 部分反转中"头插法"反转子链表的技巧
- 链表操作中的空指针风险及防御性编程
- 扩展：K 个一组反转链表（Hard 变体）
