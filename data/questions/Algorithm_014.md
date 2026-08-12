---
category: 算法
tags: [二叉搜索树, BST, 搜索, 插入, 删除, 验证]
difficulty: 中
---

## 二叉搜索树操作（BST Operations）

实现二叉搜索树（BST）的以下核心操作：
1. 搜索指定值：返回对应节点
2. 插入新节点（保持 BST 性质）
3. 删除指定节点（处理三种情况：叶子节点、单子节点、双子节点）
4. 验证一棵二叉树是否为有效的 BST

**进阶**：实现 BST 中第 K 小的元素查找、前驱和后继节点查找。

**示例**：
```
BST:
    5
   / \
  3   6
 / \   \
2   4   7

插入 1 后:        删除 3 后:
    5                5
   / \              / \
  3   6            4   6
 / \   \          /     \
2   4   7        2       7
/              /
1              1
```

### 参考答案

BST 的核心性质：左子树所有节点值 < 根节点值 < 右子树所有节点值。这一性质使得搜索和插入操作非常直观——每次比较后只需进入一个子树，平均时间复杂度 O(log n)，最坏（退化为链表）O(n)。

搜索和插入的递归实现简洁，迭代实现可避免栈开销。删除操作是 BST 中最复杂的操作，分三种情况：
- 叶子节点：直接删除
- 单子节点：用子节点替换
- 双子节点：用后继节点（右子树最小值）或前驱节点（左子树最大值）替换，然后删除后继/前驱

验证 BST 的关键陷阱：不能仅比较节点与其直接子节点，需要维护一个合法范围（min, max）。第 K 小元素可利用中序遍历有序的性质——中序遍历到第 K 个访问的节点即为所求。查找前驱和后继：中序遍历中的前一个和后一个节点，或利用 BST 结构性质查找。

```java
// 验证 BST
public boolean isValidBST(TreeNode root) {
    return isValidBST(root, Long.MIN_VALUE, Long.MAX_VALUE);
}

private boolean isValidBST(TreeNode node, long min, long max) {
    if (node == null) return true;
    if (node.val <= min || node.val >= max) return false;
    return isValidBST(node.left, min, node.val) 
        && isValidBST(node.right, node.val, max);
}

// 删除节点
public TreeNode deleteNode(TreeNode root, int key) {
    if (root == null) return null;
    if (key < root.val) {
        root.left = deleteNode(root.left, key);
    } else if (key > root.val) {
        root.right = deleteNode(root.right, key);
    } else {
        // 找到目标节点
        if (root.left == null) return root.right;
        if (root.right == null) return root.left;
        // 双子节点：找后继
        TreeNode successor = root.right;
        while (successor.left != null) successor = successor.left;
        root.val = successor.val;
        root.right = deleteNode(root.right, successor.val);
    }
    return root;
}
```

### 考查要点

- BST 的性质：中序遍历得到有序序列
- 搜索和插入的递归/迭代实现，平均 O(log n) 的复杂度条件
- 删除操作三种情况的完整处理，尤其是双子节点时的后继替换策略
- 验证 BST 时使用上下界（min, max）而非仅比较直接子节点
- BST 退化为链表的场景及解决方法（引入平衡机制）
- 第 K 小元素的两种解法：中序遍历计数、节点维护子树大小
