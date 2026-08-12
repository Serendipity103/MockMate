---
category: 算法
tags: [二叉树, 遍历, 前序, 中序, 后序, 层序, 栈]
difficulty: 易
---

## 二叉树的遍历

实现二叉树的前序、中序、后序遍历（递归和迭代版本），以及层序遍历。请解释以下问题：
1. 为什么前序和后序遍历的迭代实现不能像中序一样简单地用一个栈？
2. 给定前序和中序遍历结果，如何重建二叉树？

**示例**：
```
二叉树:
    1
   / \
  2   3
 / \   \
4   5   6

前序: [1, 2, 4, 5, 3, 6]
中序: [4, 2, 5, 1, 3, 6]
后序: [4, 5, 2, 6, 3, 1]
层序: [1, 2, 3, 4, 5, 6]
```

### 参考答案

二叉树遍历是所有树操作的基础。递归实现最简单：按访问根节点的时机分为前序（根-左-右）、中序（左-根-右）、后序（左-右-根），递归函数天然利用调用栈维护遍历路径。

迭代实现中，中序遍历最直观：用一个栈模拟递归，不断将左子节点入栈直到叶子，弹出访问后再转向右子树。前序遍历迭代也较简单：入栈时先右后左确保左子树先处理。后序遍历迭代是最复杂的，常见技巧是使用"前序的逆序"（根-右-左再反转），或使用额外标志位标记节点是否已访问过其子节点。

层序遍历使用队列（BFS），按层输出时需要记录当前层的大小。重建二叉树：前序的第一个元素是根节点，在中序中找到根位置，左子树由中序左侧和前序对应部分构成，右子树同理，递归构建。

```java
// 迭代中序
public List<Integer> inorderTraversal(TreeNode root) {
    List<Integer> result = new ArrayList<>();
    Stack<TreeNode> stack = new Stack<>();
    TreeNode curr = root;
    while (curr != null || !stack.isEmpty()) {
        while (curr != null) {
            stack.push(curr);
            curr = curr.left;
        }
        curr = stack.pop();
        result.add(curr.val);
        curr = curr.right;
    }
    return result;
}

// 迭代前序
public List<Integer> preorderTraversal(TreeNode root) {
    List<Integer> result = new ArrayList<>();
    if (root == null) return result;
    Stack<TreeNode> stack = new Stack<>();
    stack.push(root);
    while (!stack.isEmpty()) {
        TreeNode node = stack.pop();
        result.add(node.val);
        if (node.right != null) stack.push(node.right);
        if (node.left != null) stack.push(node.left);
    }
    return result;
}

// 迭代后序（前序逆序法）
public List<Integer> postorderTraversal(TreeNode root) {
    LinkedList<Integer> result = new LinkedList<>();
    if (root == null) return result;
    Stack<TreeNode> stack = new Stack<>();
    stack.push(root);
    while (!stack.isEmpty()) {
        TreeNode node = stack.pop();
        result.addFirst(node.val);  // 头插，实现逆序
        if (node.left != null) stack.push(node.left);
        if (node.right != null) stack.push(node.right);
    }
    return result;
}
```

### 考查要点

- 三种深度优先遍历的递归实现及其本质
- 中序迭代的经典写法（栈模拟递归路径）
- 后序迭代的两种实现策略（双栈/标志位法、前序逆序法）
- 层序遍历：BFS + 队列 + 分层标记
- 前序+中序重建二叉树的原理和代码
- Morris 遍历：O(1) 空间的遍历方法（加分项）
