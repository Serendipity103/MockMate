---
category: AI/LLM
tags: [Transformer, Self-Attention, 基础架构]
difficulty: 易
---

## Transformer架构中的Self-Attention机制是如何工作的？

Self-Attention（自注意力）机制是Transformer架构的核心创新，它是理解所有现代大语言模型（GPT、BERT、LLaMA等）工作原理的基础。

### 参考答案

Self-Attention机制允许序列中的每个位置"关注"序列中所有其他位置的信息，通过注意力权重自动学习哪些位置与当前位置最相关，从而动态地融合上下文信息。

**一、Self-Attention的计算过程：**

对于输入序列的每个Token，Self-Attention通过三个矩阵变换生成三个向量：查询向量（Query, Q）、键向量（Key, K）和值向量（Value, V）。这三个向量都由输入嵌入向量乘以可学习的权重矩阵（W_Q, W_K, W_V）得到。

注意力计算的核心公式为：`Attention(Q, K, V) = softmax(Q × K^T / √d_k) × V`

具体步骤分解：
1. **计算注意力分数：** 对于当前位置的Query向量，与序列中所有位置的Key向量计算点积，得到注意力分数。点积衡量了两个向量的相似度——相似度越高分数越大。
2. **缩放（Scaling）：** 将注意力分数除以√d_k（d_k是Key向量的维度），防止点积值过大导致softmax梯度消失。这是稳定训练的关键技巧。
3. **Softmax归一化：** 对缩放后的分数进行Softmax，使其归一化为概率分布（和为1）。这确保了注意力权重表示"分配给各位置的关注比例"。
4. **加权求和：** 用注意力权重对所有位置的Value向量进行加权求和，得到当前位置的输出。权重高的位置贡献大，权重低的位置贡献小。

**二、Multi-Head Attention（多头注意力）：**

实际Transformer使用的是多头注意力——将Q、K、V分成h个头（如8头），每个头独立计算Self-Attention，最后将所有头的结果拼接后通过线性变换输出。多头机制使模型能同时关注不同维度的信息——一些头关注语法结构，一些头关注语义关系，一些头关注长距离依赖。

**三、Self-Attention的意义：**

相比RNN的序列化计算，Self-Attention可以并行计算所有位置的注意力，大幅提升了训练效率。同时每个位置都能直接"看到"序列中所有其他位置（全局视野），不受距离限制，这使Transformer在捕捉长距离依赖方面远优于RNN。

Self-Attention的局限是计算复杂度为O(n²)（n为序列长度），因为每对Token都要计算注意力分数。这使得Transformer处理超长序列（如数十万Token）时面临性能瓶颈，催生了如Linformer、Longformer等近似注意力的变体。

### 考查要点

- 理解Query、Key、Value三个向量的作用和计算方式
- 掌握注意力计算的四个步骤：点积打分→缩放→Softmax→加权求和
- 理解多头注意力的并行计算和多样化关注能力
- 理解Self-Attention相比RNN的优势（并行计算、全局视野）和局限（O(n²)复杂度）
