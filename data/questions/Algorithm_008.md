---
category: 算法
tags: [动态规划, LCS, 字符串匹配, 二维DP]
difficulty: 中
---

## 最长公共子序列（Longest Common Subsequence）

给定两个字符串 text1 和 text2，返回它们的最长公共子序列（LCS）的长度。如果不存在公共子序列，返回 0。

子序列是指在不改变字符相对顺序的情况下，删除某些字符（也可以不删除）后得到的新序列。例如 "ace" 是 "abcde" 的子序列。

**进阶**：不仅返回长度，还要求输出具体的 LCS 字符串。如果存在多个，任意输出一个即可。

**示例**：
```
输入: text1 = "abcde", text2 = "ace"
输出: 3
解释: 最长公共子序列为 "ace"，长度为 3

输入: text1 = "abc", text2 = "def"
输出: 0
```

### 参考答案

最长公共子序列是二维动态规划的经典问题。定义 dp[i][j] 表示 text1[0..i-1] 与 text2[0..j-1] 的 LCS 长度。状态转移：
- 若 text1[i-1] == text2[j-1]：dp[i][j] = dp[i-1][j-1] + 1
- 否则：dp[i][j] = max(dp[i-1][j], dp[i][j-1])

时间 O(m×n)，空间 O(m×n)，其中 m 和 n 分别是两个字符串的长度。空间可优化为 O(min(m, n))，使用滚动数组只保留上一行。

回溯输出具体 LCS：从 dp[m][n] 出发，当字符相等时加入结果并向左上移动，否则向 dp 值更大的方向移动（左或上）。另一种理解方式是将 dp 表看作编辑图的路径搜索。

LCS 的变体非常多：最长公共子串（要求连续）、最短公共超序列（SCS）、编辑距离（通过 LCS 可推出）等。理解 LCS 的状态转移思想对于解决更复杂的字符串 DP 问题至关重要。

```java
public int longestCommonSubsequence(String text1, String text2) {
    int m = text1.length(), n = text2.length();
    int[][] dp = new int[m + 1][n + 1];
    for (int i = 1; i <= m; i++) {
        for (int j = 1; j <= n; j++) {
            if (text1.charAt(i - 1) == text2.charAt(j - 1)) {
                dp[i][j] = dp[i - 1][j - 1] + 1;
            } else {
                dp[i][j] = Math.max(dp[i - 1][j], dp[i][j - 1]);
            }
        }
    }
    return dp[m][n];
}

// 回溯输出 LCS 字符串
public String getLCS(String text1, String text2) {
    int m = text1.length(), n = text2.length();
    int[][] dp = new int[m + 1][n + 1];
    // ... 填充 dp 表（同上）...
    StringBuilder sb = new StringBuilder();
    int i = m, j = n;
    while (i > 0 && j > 0) {
        if (text1.charAt(i - 1) == text2.charAt(j - 1)) {
            sb.append(text1.charAt(i - 1));
            i--; j--;
        } else if (dp[i - 1][j] > dp[i][j - 1]) {
            i--;
        } else {
            j--;
        }
    }
    return sb.reverse().toString();
}
```

### 考查要点

- 二维 DP 表的设计：dp[i][j] 含义的定义
- 状态转移方程的理解和推导（子序列 vs 子串的区别）
- 空间优化：滚动数组 O(min(m, n)) 的实现
- 回溯输出具体解的方法（从 dp 表末尾逆向追踪）
- LCS 与编辑距离、最长回文子序列等问题的关联
- 扩展到三个或更多字符串的 LCS
