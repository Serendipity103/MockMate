---
category: 算法
tags: [动态规划, 找零钱问题, 背包问题变体]
difficulty: 易
---

## 零钱兑换（Coin Change）

给定不同面额的硬币 coins 和一个总金额 amount，编写一个函数来计算可以凑成总金额所需的最少硬币个数。如果没有任何一种硬币组合能组成总金额，返回 -1。你可以认为每种硬币的数量是无限的。

请分别使用自顶向下（记忆化递归）和自底向上（动态规划）两种方式实现。

**示例**：
```
输入: coins = [1, 2, 5], amount = 11
输出: 3
解释: 11 = 5 + 5 + 1

输入: coins = [2], amount = 3
输出: -1
```

### 参考答案

零钱兑换是动态规划的经典入门问题。定义 dp[i] 表示凑出金额 i 所需的最少硬币数。状态转移方程为 dp[i] = min(dp[i - coin] + 1) 对所有 coin ≤ i。边界条件 dp[0] = 0（凑出 0 元不需要硬币）。

自顶向下方法使用记忆化递归，从 amount 开始递归分解，用数组或 Map 缓存已计算结果避免重复计算。自底向上方法从小额到大额递推填充 dp 数组。两种方法时间均为 O(n × k)（n 为金额，k 为硬币种类数），空间 O(n)。

这个问题本质上是完全背包问题的变体（每种硬币无限使用），理解其状态转移和初始化方式（dp 初始化为无穷大或 amount+1）是掌握 DP 的关键一步。当问题从"最少硬币数"变为"组合总数"时，状态转移方程变为 dp[i] = dp[i] + dp[i-coin]，即 Coin Change 2，解法思路有本质不同。

```java
// 自底向上 DP
public int coinChange(int[] coins, int amount) {
    int[] dp = new int[amount + 1];
    Arrays.fill(dp, amount + 1);  // 初始化为不可达
    dp[0] = 0;
    for (int i = 1; i <= amount; i++) {
        for (int coin : coins) {
            if (i >= coin) {
                dp[i] = Math.min(dp[i], dp[i - coin] + 1);
            }
        }
    }
    return dp[amount] > amount ? -1 : dp[amount];
}

// 自顶向下（记忆化递归）
public int coinChangeMemo(int[] coins, int amount) {
    int[] memo = new int[amount + 1];
    Arrays.fill(memo, -2);  // -2 表示未计算
    return dfs(coins, amount, memo);
}

private int dfs(int[] coins, int amount, int[] memo) {
    if (amount < 0) return -1;
    if (amount == 0) return 0;
    if (memo[amount] != -2) return memo[amount];
    int min = Integer.MAX_VALUE;
    for (int coin : coins) {
        int sub = dfs(coins, amount - coin, memo);
        if (sub >= 0) min = Math.min(min, sub + 1);
    }
    memo[amount] = (min == Integer.MAX_VALUE) ? -1 : min;
    return memo[amount];
}
```

### 考查要点

- 动态规划的核心要素：最优子结构、状态定义、状态转移方程、边界条件
- dp 数组的初始化技巧（无穷大/不可达值的选取）
- 自顶向下（记忆化递归）与自底向上（递推）的等价性和转换
- 完全背包问题（物品无限）与 0-1 背包（物品有限）的状态转移区别
- 时间/空间复杂度分析，以及空间优化（滚动数组）的可能
