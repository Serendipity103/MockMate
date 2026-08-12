---
category: 算法
tags: [平衡树, AVL树, 红黑树, 旋转操作, 自平衡]
difficulty: 难
---

## 平衡二叉树（Balanced Binary Search Tree）

请深入分析平衡二叉树（AVL 树和红黑树）的平衡机制：

1. AVL 树：解释四种旋转操作（LL、RR、LR、RL），并推导平衡因子的维护方式
2. 红黑树：解释五条性质，以及插入和删除时的修复策略
3. 对比 AVL 树和红黑树的适用场景

请实现 AVL 树的插入操作（包含旋转和平衡因子更新）。

**示例**：
```
AVL 插入过程:
插入序列 [3, 2, 1] → LL 不平衡，需要右旋
  3        3        2
 /   →    /   →    / \
2        2        1   3
        /
       1

插入序列 [1, 3, 2] → LR 不平衡，先左旋再右旋
  1        1        2
   \   →    \   →  / \
    3        2    1   3
   /          \
  2            3
```

### 参考答案

平衡二叉树的核心目标是保证树高度为 O(log n)，从而保证搜索、插入、删除的最坏时间复杂度为 O(log n)。AVL 树通过维护每个节点的平衡因子（左子树高度 - 右子树高度）来实现严格平衡（|BF| ≤ 1）。

四种旋转操作：
- **LL（右旋）**：插入在左子树的左子树导致失衡，以失衡节点为中心右旋
- **RR（左旋）**：插入在右子树的右子树导致失衡，以失衡节点为中心左旋
- **LR（先左旋再右旋）**：插入在左子树的右子树导致失衡，先对失衡节点的左子节点左旋，再对失衡节点右旋
- **RL（先右旋再左旋）**：插入在右子树的左子树导致失衡，先对失衡节点的右子节点右旋，再对失衡节点左旋

红黑树通过颜色标记（红/黑）和五条性质实现宽松平衡：根黑、叶黑、红节点的子节点为黑、任意节点到其所有叶子的黑色节点数相同、节点非红即黑。红黑树最多允许两倍的树高差异，因此插入和删除时需要的旋转次数通常少于 AVL 树。

AVL 树搜索性能更好（严格平衡），适合读多写少的场景；红黑树插入删除效率更高（旋转次数少），适合读写均衡的场景（如 Java TreeMap、C++ std::map）。

```java
class AVLNode {
    int val, height;
    AVLNode left, right;
    AVLNode(int v) { val = v; height = 1; }
}

public AVLNode insert(AVLNode node, int val) {
    if (node == null) return new AVLNode(val);
    if (val < node.val) node.left = insert(node.left, val);
    else if (val > node.val) node.right = insert(node.right, val);
    else return node;
    
    node.height = 1 + Math.max(getHeight(node.left), getHeight(node.right));
    int balance = getBalance(node);
    
    // LL
    if (balance > 1 && val < node.left.val) return rightRotate(node);
    // RR
    if (balance < -1 && val > node.right.val) return leftRotate(node);
    // LR
    if (balance > 1 && val > node.left.val) {
        node.left = leftRotate(node.left);
        return rightRotate(node);
    }
    // RL
    if (balance < -1 && val < node.right.val) {
        node.right = rightRotate(node.right);
        return leftRotate(node);
    }
    return node;
}

private AVLNode rightRotate(AVLNode y) {
    AVLNode x = y.left;
    AVLNode T2 = x.right;
    x.right = y;
    y.left = T2;
    y.height = 1 + Math.max(getHeight(y.left), getHeight(y.right));
    x.height = 1 + Math.max(getHeight(x.left), getHeight(x.right));
    return x;
}
```

### 考查要点

- 为什么要平衡：BST 退化为链表时的 O(n) 风险
- AVL 四种旋转（LL/RR/LR/RL）的触发条件和旋转过程
- 平衡因子的计算和更新时机（自底向上回溯）
- 红黑树五条核心性质及其如何保证 O(log n) 高度
- AVL vs 红黑树：严格平衡 vs 宽松平衡，搜索密集型 vs 修改密集型
- 实际应用：Java HashMap 的树化（红黑树）、数据库索引（B+树与平衡树的区别）
