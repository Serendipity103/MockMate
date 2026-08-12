---
category: 算法
tags: [动态规划, 编辑距离, 字符串匹配, 二维DP]
difficulty: 难
---

## 编辑距离（Edit Distance / Levenshtein Distance）

给定两个单词 word1 和 word2，计算将 word1 转换成 word2 所使用的最少操作数。你可以对一个单词进行如下三种操作：
- 插入一个字符
- 删除一个字符
- 替换一个字符

请推导状态转移方程，并分析如何空间优化、如何回溯得到具体操作序列。

**示例**：
```
输入: word1 = "horse", word2 = "ros"
输出: 3
解释:
horse -> rorse (替换 'h' 为 'r')
rorse -> rose  (删除 'r')
rose  -> ros   (删除 'e')

输入: word1 = "intention", word2 = "execution"
输出: 5
```

### 参考答案

编辑距离（Levenshtein Distance）是动态规划的又一经典问题。定义 dp[i][j] 表示将 word1 的前 i 个字符转换为 word2 的前 j 个字符所需的最少操作数。

状态转移方程关键分析：
- 若 word1[i-1] == word2[j-1]，则无需操作：dp[i][j] = dp[i-1][j-1]
- 否则，有三种选择取最小：
  - 替换：dp[i-1][j-1] + 1
  - 删除（从 word1 删字符等价于从 word1 前进）：dp[i-1][j] + 1
  - 插入（向 word1 插字符等价于从 word2 回退）：dp[i][j-1] + 1

初始化：dp[i][0] = i（全删除），dp[0][j] = j（全插入）。时间 O(m×n)，空间 O(m×n)，可用滚动数组优化为 O(min(m,n))。

回溯操作序列：从 dp[m][n] 出发，根据 dp 值判断当前选择了哪种操作，逆向追踪并记录。编辑距离在实际中有广泛应用，如拼写检查、DNA 序列比对、模糊匹配、差异性计算等。

```java
public int minDistance(String word1, String word2) {
    int m = word1.length(), n = word2.length();
    int[][] dp = new int[m + 1][n + 1];
    for (int i = 0; i <= m; i++) dp[i][0] = i;
    for (int j = 0; j <= n; j++) dp[0][j] = j;
    
    for (int i = 1; i <= m; i++) {
        for (int j = 1; j <= n; j++) {
            if (word1.charAt(i - 1) == word2.charAt(j - 1)) {
                dp[i][j] = dp[i - 1][j - 1];
            } else {
                dp[i][j] = 1 + Math.min(dp[i - 1][j - 1],
                               Math.min(dp[i - 1][j], dp[i][j - 1]));
            }
        }
    }
    return dp[m][n];
}
```

### 考查要点

- 问题建模：将字符串转换抽象为二维 DP 表格
- 三种操作在 DP 表中的几何含义：替换（斜对角）、删除（下移）、插入（右移）
- 初始条件的正确设置（第一行和第一列的含义）
- 空间优化：滚动数组/一维数组实现
- 回溯操作序列的方法
- 编辑距离的变体：只允许删除（最长公共子序列）、Damerau-Levenshtein（允许相邻字符交换）、带权重的编辑距离
