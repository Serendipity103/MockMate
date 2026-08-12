---
category: AI/LLM
tags: [LLM, Decoder-only, Encoder-only, 架构对比]
difficulty: 中
---

## 请解释Decoder-only和Encoder-only架构的区别及其适用场景

Transformer架构自提出以来演化出了多种变体，其中Decoder-only和Encoder-only是最重要的两大分支。理解它们的架构差异有助于理解为什么当前主流大语言模型几乎都采用Decoder-only架构。

### 参考答案

**一、原始Transformer架构回顾：**

原始Transformer（2017年）是一个Encoder-Decoder架构，用于机器翻译。Encoder将源语言文本编码为一系列向量表示，Decoder基于这些表示自回归地生成目标语言翻译。Encoder使用双向注意力（每个位置可看到所有位置），Decoder使用因果注意力（每个位置只能看到自己和之前的位置，不能看到未来）。

**二、Encoder-only架构（如BERT）：**

Encoder-only架构只保留Transformer的Encoder部分，使用双向自注意力——每个Token可以同时关注前后所有Token。代表模型是BERT（2018年），通过掩码语言建模（MLM）预训练——随机遮盖部分Token让模型预测。

优势：双向注意力使每个Token的表示都融合了完整的上下文信息，表示能力强，特别适合"理解"类任务——文本分类、命名实体识别、语义相似度计算、信息抽取等。嵌入质量高，适合作为嵌入模型。

局限：因果掩码的缺失使其不自然适合自回归生成——它无法像Decoder那样"逐个生成"，因为每个Token的表示依赖于上下文所有Token（包括"未来"的Token）。虽然可以通过迭代MLM实现生成，但效率低且效果不如Decoder。因此Encoder-only模型主要用于理解和表示任务，较少用于生成。

**三、Decoder-only架构（如GPT系列、LLaMA）：**

Decoder-only架构只保留Transformer的Decoder部分（去除与Encoder的Cross-Attention），使用因果自注意力——每个位置只能看到自己和之前的Token，看不到未来。预训练方式是下一个Token预测（Next Token Prediction, NTP）——给定前n个Token，预测第n+1个Token。

优势：因果注意力天然支持自回归生成——生成第n+1个Token时只用到前n个Token的信息，不会泄露未来信息。这种"预测下一个Token"的训练目标简单且通用，在足够大的数据规模和模型规模下，Decoder-only模型展现出强大的零样本和少样本能力，在生成、推理、对话等各类任务上全面超越Encoder-only。这也是为什么GPT系列、LLaMA、Qwen、Mistral等现代大语言模型几乎都采用Decoder-only架构。

局限：因果注意力使得每个Token只能看到之前的内容，表示不如Encoder的双向注意力完整。在纯理解任务（如分类、嵌入）上，同样规模的Encoder-only可能略优于Decoder-only。此外，自回归生成的序列性使得训练时需要更巧妙的并行化（如Flash Attention中的Causal Mask优化）。

**四、为什么Decoder-only成为主流：**

1. **Scaling Laws的验证：** 研究表明，在相同参数量和训练数据量下，Decoder-only架构的NTP训练目标具有最优的Scaling特性——随着模型和数据规模增大，性能持续提升且没有明显的饱和点。
2. **任务通用性：** Decoder-only通过Prompt可以统一处理理解和生成任务，而Encoder-only在生成方面有天然劣势。统一范式简化了模型架构和应用开发。
3. **推理效率：** KV Cache优化在Decoder-only上最为自然和高效，配合GQA等技术可以实现高吞吐推理。
4. **实践验证：** GPT-3、GPT-4、LLaMA等里程碑模型采用Decoder-only架构的成功，使整个行业形成了路径依赖和生态聚焦。

### 考查要点

- 理解Encoder-only和Decoder-only架构的核心区别（双向注意力vs因果注意力）
- 了解BERT和GPT分别代表的两大范式
- 理解Encoder-only适合理解任务、Decoder-only适合生成任务的内在原因
- 掌握Decoder-only成为主流大模型架构的关键因素（Scaling、通用性、推理效率）
