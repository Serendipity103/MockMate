---
category: 算法
tags: [归并排序, 排序算法, 分治法]
difficulty: 中
---

## 归并排序（Merge Sort）

实现归并排序（自顶向下递归版本和自底向上迭代版本），并分析算法的稳定性、适用场景和空间复杂度。

**进阶**：如何使用归并排序求解数组中的逆序对数量？

**示例**：
```
输入: [38, 27, 43, 3, 9, 82, 10]
输出: [3, 9, 10, 27, 38, 43, 82]
```

### 参考答案

归并排序同样基于分治思想：将数组递归地分成两半，分别排序后合并（merge）。合并操作是核心，需要额外数组存储临时结果。归并排序是稳定的排序算法（合并时若元素相等，优先取左侧元素）。

时间复杂度始终为 O(n log n)，不受输入数据影响，这是它相对于快排的主要优势。空间复杂度 O(n)，因为需要额外的临时数组。对于链表排序，归并排序特别适合，因为链表合并不需要额外空间且归并操作天然适合链表结构。

自底向上的迭代版本避免了递归开销，通过逐步增大子数组尺寸（size=1,2,4,...）进行合并。求解逆序对是归并排序的经典应用：在合并过程中，当右侧元素小于左侧元素时，左侧剩余元素都与该右侧元素构成逆序对。

```java
public void mergeSort(int[] nums, int left, int right, int[] temp) {
    if (left >= right) return;
    int mid = left + (right - left) / 2;
    mergeSort(nums, left, mid, temp);
    mergeSort(nums, mid + 1, right, temp);
    merge(nums, left, mid, right, temp);
}

private void merge(int[] nums, int left, int mid, int right, int[] temp) {
    int i = left, j = mid + 1, k = left;
    while (i <= mid && j <= right) {
        temp[k++] = nums[i] <= nums[j] ? nums[i++] : nums[j++];
    }
    while (i <= mid) temp[k++] = nums[i++];
    while (j <= right) temp[k++] = nums[j++];
    System.arraycopy(temp, left, nums, left, right - left + 1);
}
```

### 考查要点

- 归并排序的分治过程：递归分解 + 有序合并
- 稳定性分析：合并时"相等取左"保证稳定性
- 时间复杂度 O(n log n) 不受输入影响的原因
- 空间复杂度 O(n)（临时数组），非原地排序
- 自顶向下（递归）与自底向上（迭代）两种实现方式
- 经典应用：求解逆序对数量、合并 K 个有序链表、外部排序
