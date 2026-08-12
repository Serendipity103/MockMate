---
category: AI/LLM
tags: [LangChain, LCEL, Chain, 框架演进]
difficulty: 中
---

## 请说明LangChain中Chain和LCEL（LangChain Expression Language）的区别与演进

LangChain经历了从传统Chain类到LCEL的架构演进，理解这一变化对于高效使用LangChain和构建可维护的LLM应用至关重要。

### 参考答案

LangChain中的Chain和LCEL代表了该框架在LLM应用编排上的两个发展阶段，反映了从命令式API到声明式编程的设计理念转变。

**一、传统Chain（LLMChain、SequentialChain等）：**

传统Chain是LangChain早期提供的编排方式，通过预定义的Chain类组合组件。例如LLMChain将PromptTemplate、LLM和OutputParser组合在一起；SequentialChain将多个Chain串联形成流水线；ConversationChain在LLMChain基础上加入Memory实现多轮对话。

传统Chain的设计采用面向对象的继承模式——每种Chain是一个类，有自己的初始化参数和运行方法。这种方式的问题在于：扩展性差，自定义Chain需要继承并重写大量方法；组合不灵活，不同Chain之间的接口可能不兼容；可观测性弱，Chain内部的执行流不够透明，调试困难；流式输出支持有限。随着应用复杂度增长，传统Chain的局限性日益明显。

**二、LCEL（LangChain Expression Language）：**

LCEL是LangChain从v0.1开始主推的声明式编排语法，采用管道操作符 `|` 将Runnable组件串联组合。例如：`chain = prompt | model | parser`。每个组件（prompt、model、parser）都实现了Runnable接口，可以像Unix管道一样串联。

**LCEL的核心优势：**

1. **统一接口：** 所有组件实现Runnable接口，具备 `invoke`（同步）、`ainvoke`（异步）、`stream`（流式）、`batch`（批量）四种调用方式。无需为不同Chain编写不同的调用逻辑。

2. **流式输出原生支持：** LCEL的管道设计天然支持流式输出——前一个组件输出Token后可以立即传递给下一个组件处理，无需等待整个输出完成。这对流式对话体验至关重要。

3. **异步支持：** 所有Runnable组件都支持异步执行，可以轻松实现并行调用和并发优化，适合高吞吐的API服务。

4. **可组合性：** 组件通过 `|` 灵活组合，支持条件分支（RunnableBranch）、并行（RunnableParallel）、回退（with_fallbacks）、路由等复杂模式。自定义组件只需实现Runnable接口。

5. **可观测性：** LCEL的执行链路天然可追踪——每个Runnable组件的输入输出可以被记录和可视化，结合LangSmith可以实现全链路的调试和监控。

6. **回退与重试：** 通过 `.with_fallbacks()` 方法，可以配置备用组件——如主模型超时后自动切换到备用模型。结合重试策略，增强系统的鲁棒性。

**三、演进趋势：**

LangChain官方已明确推荐使用LCEL替代传统Chain类来构建新应用。传统Chain（如LLMChain）在代码中被标记为deprecated，虽然仍可使用但不再获得新功能。LCEL的声明式语法更接近函数式编程的思想——关注数据流转和组件组合，而非对象继承，更符合现代LLM应用开发的需求。

对于从传统Chain迁移到LCEL的应用，基本思路是将Chain类替换为Runnable管道组合。例如 `LLMChain(llm=model, prompt=template)` 变为 `template | model`，`ConversationChain` 变为 `RunnableWithMessageHistory` 包装的管道。

### 考查要点

- 理解传统Chain的面向对象继承模式和局限
- 掌握LCEL的管道式组合语法和Runnable统一接口
- 理解LCEL在流式输出、异步、可观测性方面的优势
- 了解从传统Chain到LCEL的迁移思路
- 理解LCEL代表了LLM应用编排从命令式到声明式的演进
