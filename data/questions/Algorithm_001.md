---
category: 算法
tags: [二分搜索, 查找, 搜索算法]
difficulty: 易
---

## 二分搜索（Binary Search）

实现一个二分搜索算法，在已排序的整数数组中查找目标值。如果目标值存在，返回其索引；如果不存在，返回 -1。

**进阶要求**：
1. 在包含重复元素的排序数组中，找到目标值第一次出现的位置（lower_bound）
2. 分析二分搜索的边界条件处理，避免死循环

**示例**：
```
输入: nums = [-1,0,3,5,9,12], target = 9
输出: 4

输入: nums = [-1,0,3,5,9,12], target = 2
输出: -1
```

### 参考答案

二分搜索的核心思想是每次将搜索空间减半，从而在对数时间内找到目标。时间复杂度 O(log n)，空间复杂度 O(1)。实现中最大的难点在于边界条件的处理，尤其是 while 循环条件和 mid 的更新方式。

对于标准二分搜索，使用左闭右闭区间 `[left, right]`，循环条件为 `left <= right`，当 target 小于中间值时 `right = mid - 1`，大于时 `left = mid + 1`。这种写法最直观且不易出错。

对于查找目标值第一次出现的位置（lower_bound），当 `nums[mid] >= target` 时 `right = mid - 1`，但需要额外记录答案。另一种常见技巧是使用左闭右开区间 `[left, right)`，循环条件为 `left < right`。这两种写法都需要根据具体问题灵活选择。

```java
public int binarySearch(int[] nums, int target) {
    int left = 0, right = nums.length - 1;
    while (left <= right) {
        int mid = left + (right - left) / 2;  // 防止溢出
        if (nums[mid] == target) return mid;
        else if (nums[mid] < target) left = mid + 1;
        else right = mid - 1;
    }
    return -1;
}

// 查找第一个 >= target 的位置（lower_bound）
public int lowerBound(int[] nums, int target) {
    int left = 0, right = nums.length;
    while (left < right) {
        int mid = left + (right - left) / 2;
        if (nums[mid] >= target) right = mid;
        else left = mid + 1;
    }
    return left;  // 返回插入位置
}
```

### 考查要点

- 二分搜索的边界条件处理（left <= right vs left < right）
- mid 计算时 `left + (right - left) / 2` 防止整数溢出
- lower_bound / upper_bound 等变体问题的实现
- 识别可以转化为二分搜索的问题（如"最大值最小化"等二分答案场景）
- 时间/空间复杂度分析：O(log n) 的时间优势
