---
category: AI/LLM
tags: [LangChain, LLM框架, 核心组件]
difficulty: 易
---

## 什么是LangChain？它的核心组件和架构设计是什么？

LangChain是当前最流行的LLM应用开发框架之一，它提供了一套完整的工具和抽象层来简化LLM应用的开发。理解LangChain的架构设计有助于高效构建LLM应用。

### 参考答案

LangChain是一个开源的LLM应用开发框架，由Harrison Chase于2022年创建。它提供了一系列模块化的组件和编排工具，帮助开发者快速构建基于LLM的应用，包括RAG系统、AI Agent、文档问答、聊天机器人等。LangChain支持Python和JavaScript/TypeScript两种语言。

**一、LangChain的核心组件：**

1. **Models（模型接口）：** 封装了对不同LLM提供商（OpenAI、Anthropic、HuggingFace等）和嵌入模型的统一接口。开发者只需更改配置即可切换底层模型，无需修改业务逻辑。包括LLM（文本输入输出）和ChatModel（消息列表输入输出）两种接口。

2. **Prompts（提示词管理）：** 提供PromptTemplate（提示模板）用于动态构建Prompt，支持变量注入和模板组合。FewShotPromptTemplate支持Few-Shot示例的管理。PromptHub支持Prompt的版本管理和共享。

3. **Memory（记忆模块）：** 管理对话历史和上下文。提供多种记忆实现，如ConversationBufferMemory（全量保存）、ConversationSummaryMemory（摘要压缩）、ConversationBufferWindowMemory（滑动窗口）等，满足不同场景对上下文管理的需求。

4. **Retrievers（检索器）：** 封装了从各种数据源（向量数据库、搜索引擎、文档等）检索相关信息的统一接口。支持多种检索策略，包括向量检索、BM25检索、混合检索和多查询检索等。Retriever接口与具体的存储后端解耦，便于切换和扩展。

5. **Tools & Agents（工具与代理）：** 提供工具定义接口和Agent执行器。AgentExecutor管理ReAct式的推理-行动循环，支持多种工具调用（搜索引擎、计算器、代码执行、API调用等）。这是构建AI Agent的核心组件。

6. **Output Parsers（输出解析器）：** 将LLM的文本输出解析为结构化数据。支持JSON解析、列表解析、日期解析等。结合Pydantic模型，可以实现从自然语言到结构化对象的自动转换。

**二、架构设计理念：**

LangChain的设计哲学是"组合优于继承"（Composition over Inheritance）。它通过LCEL（LangChain Expression Language）提供了一种声明式的组件组合语法——使用管道操作符 `|` 将组件串联，如 `prompt | model | parser` 形成完整的处理链。LCEL支持流式输出、异步执行、批处理和回退策略等高级特性。

LangChain还通过LangGraph扩展了复杂Agent编排能力——使用图结构定义Agent间的关系和状态流转，支持循环、条件分支、并行执行和人工介入（Human-in-the-Loop）等复杂模式。LangSmith提供全链路的可观测性和评估能力。

### 考查要点

- 了解LangChain的定义和核心价值
- 掌握LangChain的六大核心组件（Models、Prompts、Memory、Retrievers、Tools&Agents、Output Parsers）
- 理解LCEL的组合式设计理念
- 了解LangGraph和LangSmith的扩展能力
