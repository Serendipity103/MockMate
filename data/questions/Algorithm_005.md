---
category: 算法
tags: [堆排序, 排序算法, 优先队列, 堆]
difficulty: 中
---

## 堆排序（Heap Sort）

实现堆排序算法。包括：
1. 建堆（heapify）过程
2. 利用大顶堆完成升序排序
3. 分析堆排序与快速排序、归并排序的优劣

**进阶**：使用堆实现 Top-K 问题的求解。

**示例**：
```
输入: [4, 10, 3, 5, 1, 2]
建堆后（大顶堆）: [10, 5, 3, 4, 1, 2]
堆排序过程逐步提取最大值，最终结果: [1, 2, 3, 4, 5, 10]
```

### 参考答案

堆排序利用堆这一数据结构进行排序。首先通过建堆操作（从最后一个非叶子节点开始向下调整 siftDown）构建大顶堆，时间复杂度 O(n)。然后反复将堆顶（最大值）与堆末尾元素交换，堆大小减一，再对新的堆顶执行 siftDown 恢复堆性质。共 n-1 次交换和调整，每次 O(log n)，总时间复杂度 O(n log n)。

堆排序是原地排序（空间 O(1)），但不是稳定排序。由于堆是数组实现的完全二叉树，对于节点 i，左子节点为 2i+1，右子节点为 2i+2，父节点为 (i-1)/2。相比快排和归并排序，堆排序的实际性能通常较慢，因为其跳跃式访问模式不利于 CPU 缓存。

堆的重要应用是求解 Top-K 问题：维护大小为 K 的小顶堆，遍历所有元素，当元素大于堆顶时替换并调整，最终堆中保留了最大的 K 个元素。时间复杂度 O(n log k)，当 k 远小于 n 时效率极高。

```java
public void heapSort(int[] nums) {
    int n = nums.length;
    // 建堆：从最后一个非叶子节点开始向下调整
    for (int i = n / 2 - 1; i >= 0; i--) {
        siftDown(nums, n, i);
    }
    // 排序：依次提取堆顶
    for (int i = n - 1; i > 0; i--) {
        swap(nums, 0, i);
        siftDown(nums, i, 0);
    }
}

private void siftDown(int[] nums, int heapSize, int i) {
    int largest = i;
    int left = 2 * i + 1, right = 2 * i + 2;
    if (left < heapSize && nums[left] > nums[largest]) largest = left;
    if (right < heapSize && nums[right] > nums[largest]) largest = right;
    if (largest != i) {
        swap(nums, i, largest);
        siftDown(nums, heapSize, largest);
    }
}
```

### 考查要点

- 堆的数组表示：对于索引 i，父子节点关系公式
- 建堆（heapify）的 O(n) 时间复杂度推导（自底向上 siftDown）
- siftDown 和 siftUp 操作的实现和区别
- 堆排序的原地性和不稳定性的原因
- Top-K 问题的堆解法：O(n log k) 时间，O(k) 空间
- 与其他排序算法的对比：实际性能、稳定性、空间复杂度
