---
category: 算法
tags: [快速排序, 排序算法, 分治法]
difficulty: 中
---

## 快速排序（Quick Sort）

实现快速排序算法，并回答以下问题：
1. 如何选择 pivot 以优化性能？
2. 如何处理包含大量重复元素的数组（三路快排）？
3. 分析快速排序的最好、最坏和平均时间复杂度

**示例**：
```
输入: [3, 1, 4, 1, 5, 9, 2, 6]
输出: [1, 1, 2, 3, 4, 5, 6, 9]
```

### 参考答案

快速排序的核心是分治思想：选择一个基准元素（pivot），将数组分为"小于 pivot"和"大于 pivot"两部分，然后递归排序两部分。关键操作是 partition（分区）。

基础版本中，pivot 选最左或最右元素，最坏情况发生在已排序数组上，退化为 O(n²)。优化策略包括：随机选择 pivot（期望 O(n log n)）、三数取中（median-of-three）选 pivot。对于包含大量重复元素的数组，三路快排（three-way partitioning）将数组分为小于、等于、大于 pivot 三部分，避免了对相等元素的重复处理，时间复杂度可达到 O(n) 当所有元素相同时。

快排的平均时间复杂度为 O(n log n)，最坏 O(n²)，空间复杂度 O(log n)（递归栈深度）。相比于归并排序，快排是原地排序，缓存友好，常数因子小，在实践中通常最快，因此被广泛使用。

```java
public void quickSort(int[] nums, int left, int right) {
    if (left >= right) return;
    int pivot = partition(nums, left, right);
    quickSort(nums, left, pivot - 1);
    quickSort(nums, pivot + 1, right);
}

private int partition(int[] nums, int left, int right) {
    // 随机选择 pivot 并交换到最右
    int randIdx = left + (int)(Math.random() * (right - left + 1));
    swap(nums, randIdx, right);
    int pivot = nums[right];
    int i = left - 1;
    for (int j = left; j < right; j++) {
        if (nums[j] < pivot) {
            swap(nums, ++i, j);
        }
    }
    swap(nums, i + 1, right);
    return i + 1;
}
```

### 考查要点

- partition 函数的实现细节（Lomuto 与 Hoare 分区方案的区别）
- pivot 选择策略对性能的影响（随机化、三数取中）
- 三路快排处理重复元素的思想和实现
- 时间复杂度分析：最好 O(n log n)、平均 O(n log n)、最坏 O(n²)
- 空间复杂度 O(log n)（递归栈），原地排序的优势
- 与归并排序的对比（稳定性、原地性、实际性能）
