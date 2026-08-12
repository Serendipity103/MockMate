---
category: 算法
tags: [贪心算法, 活动选择, 区间调度, 最优子结构]
difficulty: 中
---

## 贪心算法：活动选择问题（Activity Selection）

给定 n 个活动，每个活动有一个开始时间 start_i 和结束时间 end_i。同一时间只能进行一个活动。请设计算法找出最多可以参加的活动数量，并输出具体的活动选择方案。

**进阶问题**：
1. 为什么按结束时间排序的贪心策略能保证最优解？请给出证明。
2. 如果每个活动有权重（收益），要求总收益最大化，贪心是否仍然适用？应使用什么算法？

**示例**：
```
输入: start = [1, 3, 0, 5, 8, 5]
       end  = [2, 4, 6, 7, 9, 9]

按结束时间排序后:
活动1: [1, 2)  活动2: [3, 4)  活动3: [0, 6)
活动4: [5, 7)  活动5: [5, 9)  活动6: [8, 9)

贪心选择: 活动1 → 活动2 → 活动4 → 活动6
输出: 4
```

### 参考答案

活动选择问题是贪心算法的经典入门问题。贪心策略：每次选择结束时间最早且不与已选活动冲突的活动。算法步骤：(1) 按结束时间排序；(2) 遍历排序后的活动，若当前活动的开始时间 >= 上一个选择活动的结束时间，则选择该活动。时间复杂度 O(n log n)（排序开销）。

**贪心正确性证明**（交换论证法）：设贪心解为 G = {g₁, g₂, ..., g_k}，最优解为 O = {o₁, o₂, ..., o_m}（均按结束时间排序）。可以证明贪心解和最优解的活动数相同。证明思路：(1)贪心选择的第一个活动 g₁ 结束时间一定 ≤ o₁ 的结束时间（因为贪心选择结束最早的活动）；(2)可将 o₁ 替换为 g₁，新解仍为可行解；(3)递归地应用此替换，最终得到贪心解与最优解大小相同。

**加权活动选择问题**：如果每个活动有权重，要求总收益最大化，贪心策略不再适用。例如：活动 A [1, 3, 收益 1]，活动 B [2, 5, 收益 100]，贪心会选择 A（结束早），但最优解是 B。应改用动态规划：dp[i] = max(dp[i-1], weight[i] + dp[p[i]])，其中 p[i] 是与活动 i 不冲突的最近活动。

贪心算法的适用条件：问题具有最优子结构和贪心选择性质（局部最优选择能导致全局最优）。验证贪心选择性质通常需要归纳法或交换论证法。

```java
public int maxActivities(int[] start, int[] end) {
    int n = start.length;
    int[][] activities = new int[n][2];
    for (int i = 0; i < n; i++) {
        activities[i][0] = start[i];
        activities[i][1] = end[i];
    }
    // 按结束时间排序
    Arrays.sort(activities, (a, b) -> Integer.compare(a[1], b[1]));
    
    int count = 1;
    int lastEnd = activities[0][1];
    for (int i = 1; i < n; i++) {
        if (activities[i][0] >= lastEnd) {
            count++;
            lastEnd = activities[i][1];
        }
    }
    return count;
}

// 输出具体选择方案
public List<int[]> selectActivities(int[] start, int[] end) {
    int n = start.length;
    int[][] acts = new int[n][3]; // [start, end, originalIndex]
    for (int i = 0; i < n; i++) {
        acts[i][0] = start[i]; acts[i][1] = end[i]; acts[i][2] = i;
    }
    Arrays.sort(acts, (a, b) -> Integer.compare(a[1], b[1]));
    
    List<int[]> result = new ArrayList<>();
    int lastEnd = -1;
    for (int[] act : acts) {
        if (act[0] >= lastEnd) {
            result.add(new int[]{act[0], act[1], act[2]});
            lastEnd = act[1];
        }
    }
    return result;
}
```

### 考查要点

- 贪心策略的核心：按结束时间排序 + 逐个选择不冲突的活动
- 贪心正确性的证明方法（交换论证法）
- 贪心与动态规划的关系：带权重时贪心失效，必须用 DP 处理
- 其他经典贪心问题：分数背包、霍夫曼编码、最小生成树（Prim/Kruskal）、区间覆盖
- 贪心选择性质（Greedy Choice Property）的含义和验证
- 区间类问题的通用处理模式：排序 + 贪心/堆/DP
