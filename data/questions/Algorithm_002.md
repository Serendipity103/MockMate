---
category: 算法
tags: [BFS, DFS, 图搜索, 搜索算法]
difficulty: 中
---

## BFS 与 DFS 图搜索

给定一个无向图，分别使用 BFS（广度优先搜索）和 DFS（深度优先搜索）实现从起点到终点的路径搜索。请实现两种遍历方式的代码，并分析它们的区别、适用场景和空间复杂度差异。

**示例**：
```
图结构:
  0 -- 1 -- 3
  |    |
  2 -- 4

从节点 0 到节点 3：
BFS 路径: 0 -> 1 -> 3（最短路径）
DFS 路径: 0 -> 1 -> 3 或 0 -> 2 -> 4 -> 1 -> 3（取决于遍历顺序）
```

### 参考答案

BFS 使用队列实现，逐层遍历，保证首次访问到目标节点时的路径是最短路径（无权图）。典型实现中，使用 visited 数组或 Set 避免重复访问，队列存储待访问节点。

DFS 使用栈（或递归）实现，沿着一条路径深入到底再回溯。递归实现简洁但可能栈溢出（深度过大时），迭代实现使用显式栈更安全。DFS 不保证最短路径，但适合拓扑排序、连通分量、回溯搜索等场景。

两者时间复杂度均为 O(V + E)，但空间复杂度不同：BFS 队列在最坏情况下可能存储一整层节点（O(V)），而 DFS 栈深度取决于图的深度（也可能是 O(V)）。在搜索空间巨大且解位于深层时，DFS 可能更合适；当需要最短路径或逐层处理时，BFS 更合适。

```java
// BFS
public boolean bfs(Map<Integer, List<Integer>> graph, int start, int target) {
    Queue<Integer> queue = new LinkedList<>();
    Set<Integer> visited = new HashSet<>();
    queue.offer(start);
    visited.add(start);
    while (!queue.isEmpty()) {
        int node = queue.poll();
        if (node == target) return true;
        for (int next : graph.getOrDefault(node, Collections.emptyList())) {
            if (!visited.contains(next)) {
                visited.add(next);
                queue.offer(next);
            }
        }
    }
    return false;
}

// DFS (迭代，使用栈)
public boolean dfsIterative(Map<Integer, List<Integer>> graph, int start, int target) {
    Stack<Integer> stack = new Stack<>();
    Set<Integer> visited = new HashSet<>();
    stack.push(start);
    while (!stack.isEmpty()) {
        int node = stack.pop();
        if (node == target) return true;
        if (!visited.contains(node)) {
            visited.add(node);
            for (int next : graph.getOrDefault(node, Collections.emptyList())) {
                if (!visited.contains(next)) stack.push(next);
            }
        }
    }
    return false;
}
```

### 考查要点

- BFS 和 DFS 的核心数据结构：队列 vs 栈（或递归）
- BFS 在无权图中保证最短路径，DFS 不保证
- visited 标记的时机：入队/入栈时标记 vs 出队/出栈时标记
- 递归 DFS 的栈溢出风险及迭代实现的优势
- 两者时间复杂度 O(V+E)，空间复杂度的差异和极限情况分析
- 实际应用场景：BFS 适合最短路径、层序遍历；DFS 适合拓扑排序、连通性检测、回溯
