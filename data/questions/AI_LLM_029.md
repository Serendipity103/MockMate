---
category: AI/LLM
tags: [LLM, KV Cache, 推理优化, 自回归生成]
difficulty: 中
---

## 大语言模型中的KV Cache是什么？它如何加速推理？

KV Cache是大语言模型推理优化中最核心的技术之一。理解KV Cache的原理对于LLM部署和性能优化至关重要，几乎所有生产级LLM推理框架都依赖这一机制。

### 参考答案

**一、KV Cache的基本原理：**

大语言模型采用自回归生成方式——逐个Token生成，每次生成新Token时将之前所有Token作为输入。在Self-Attention计算中，每个Token的Query与所有之前Token的Key计算注意力分数，再与对应的Value加权求和。

如果不做优化，每生成一个新Token，模型就需要对所有之前Token重新计算Key和Value。但关键发现是：前面Token的Key和Value向量在生成新Token时不会改变——因为它们只取决于自身位置和之前的上下文，而之前的上下文是固定的。

KV Cache的思路是：将每个位置计算得到的Key和Value向量缓存下来，生成新Token时只需计算新Token的Key和Value，与缓存中的历史KV拼接后进行注意力计算。这样就避免了重复计算历史Token的KV，将每步生成的复杂度从O(n²)降低到O(n)。

**二、KV Cache的工作流程：**

1. **首次推理（Prefill阶段）：** 处理整个输入Prompt，计算所有输入Token的Key和Value并缓存。这个阶段是计算密集型的，相当于一次完整的前向传播。
2. **逐步生成（Decode阶段）：** 每生成一个新Token，计算该Token的Q、K、V，将新的K和V追加到缓存中，然后用新Q与缓存中所有K计算注意力，与缓存中所有V加权求和。这个阶段是内存带宽密集型的——每步计算量小但需要读取整个KV Cache。

**三、KV Cache的内存开销：**

KV Cache的内存占用随序列长度线性增长。对于有L层Transformer、每层有h个注意力头、每个头维度d、序列长度n的模型，KV Cache的总大小为 `2 × L × h × d × n × 精度字节数`。以LLaMA-2 70B（80层、64头、128维）为例，序列长度4096时，KV Cache在FP16精度下约占用5GB显存——这接近模型参数本身的大小。长上下文模型（如32K或128K）的KV Cache开销更为惊人，成为LLM推理的主要瓶颈。

**四、KV Cache优化技术：**

1. **PagedAttention（vLLM）：** 借鉴操作系统的虚拟内存分页机制，将KV Cache分成固定大小的"页"（Block），按需分配，避免了传统连续分配导致的碎片化浪费。支持在同一GPU上高效服务多个不同长度的请求。vLLM框架因此实现了显著的吞吐量提升。

2. **量化压缩：** 将KV Cache从FP16量化为INT8或INT4，减少显存占用。研究表明KV Cache量化对生成质量的影响较小，因为Key和Value的分布相对集中。但需注意量化/反量化的计算开销。

3. **KV Cache Eviction（选择性丢弃）：** 基于注意力分数分析，丢弃不重要的历史Token的KV（如StreamingLLM方法保留"注意力Sink"Token+最近的Token），实现固定长度的KV Cache，支持无限长度生成。

4. **Multi-Query Attention（MQA）/Grouped-Query Attention（GQA）：** 在模型架构层面减少KV头的数量。标准Multi-Head Attention中每层有h个KV头，MQA将KV头减少为1个（所有Query头共享），GQA将KV头减少为g个分组。这直接成倍减少KV Cache大小，且对生成质量影响有限。LLaMA-2 70B和GPT-4等都采用了GQA。

### 考查要点

- 理解KV Cache的基本原理和避免重复计算的价值
- 掌握Prefill和Decode两阶段的特点（计算密集vs内存密集）
- 理解KV Cache内存占用的计算方式和瓶颈分析
- 了解PagedAttention、量化压缩、KV Eviction等优化技术
- 理解MQA/GQA在架构层面减少KV Cache的原理
