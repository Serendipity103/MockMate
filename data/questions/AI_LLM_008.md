---
category: AI/LLM
tags: [AI Agent, ReAct, 推理框架]
difficulty: 中
---

## 请解释ReAct（Reasoning and Acting）框架的工作原理

ReAct是AI Agent领域最经典的推理框架之一，它将推理（Reasoning）和行动（Acting）交织进行，使Agent能够边思考边执行，是目前大多数Agent框架的基础范式。

### 参考答案

ReAct（Reasoning and Acting）框架由Yao等人在2022年提出，核心思想是让大语言模型在解决复杂问题时交替进行推理（Thought）和行动（Action），并通过观察行动结果（Observation）来指导下一步推理，形成一个"思考-行动-观察"的循环。

**ReAct的完整循环包含三个阶段：**

**1. Thought（推理/思考）：** LLM根据当前的任务目标和已获得的信息进行推理，决定下一步应该采取什么行动。这一阶段的输出是模型内部的思考过程，通常以"Thought:"开头。例如，"我需要先搜索这家公司的最新财报数据来分析其盈利能力。"

**2. Action（行动）：** LLM根据推理结果选择并调用一个外部工具。这一阶段的输出包括工具名称和输入参数，通常以"Action:"开头。例如，"Action: search[公司A 2024年财报]"。系统解析这个输出并执行相应的工具调用，如调用搜索引擎API。

**3. Observation（观察）：** 系统将工具执行的结果返回给LLM作为观察信息。LLM基于这个新的观察结果进行下一轮推理，决定是否需要继续行动，或者已经收集到足够信息可以给出最终答案。这个循环持续进行直到任务完成。

**ReAct的优势与局限：**

优势方面，ReAct将推理与行动交织，使Agent能够根据实时的工具执行结果动态调整策略，避免了"一次性规划"可能导致的方向性错误。推理过程是显式的（Chain-of-Thought），提高了决策的可解释性和可调试性。通过工具调用获取外部信息，有效弥补了LLM知识截止和参数知识的不足。

局限方面，ReAct框架的每一步都需要等待LLM生成和工具执行，多步循环导致延迟较高。此外，LLM在生成Action格式时可能出现解析错误，需要额外的容错处理。当任务需要较多步骤时，过多的中间推理步骤会消耗大量Token，可能超出上下文窗口限制。同时，ReAct在每一步只做局部决策，缺乏对全局任务进度的跟踪和管理。

**实践中的改进：** 许多现代Agent框架在ReAct基础上进行了扩展，如引入显式的计划（Plan）阶段、添加反思（Reflection）机制、支持并行工具调用等。LangChain的AgentExecutor、LangGraph的Agent节点等都是在ReAct范式基础上的工程化实现。

### 考查要点

- 理解ReAct框架的Thought-Action-Observation循环机制
- 掌握ReAct相比纯推理（如CoT）和纯行动的优势
- 了解ReAct框架的局限性和改进方向
- 能够在实际Agent开发中应用和扩展ReAct范式
