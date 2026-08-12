# MockMate

> 基于 RAG + Agent 多轮对话的 AI 面试模拟系统

MockMate 是一个桌面端面试辅助工具，通过 AI 驱动的模拟面试帮助你高效备考。它结合检索增强生成（RAG）与多轮对话 Agent，模拟真实面试场景中的提问、追问、评估全流程，并提供知识库管理、面试归档、成本统计等功能。

## 核心功能

### 模拟面试

- **多轮对话面试**：Agent 状态机驱动完整的面试流程（开场 → 提问 → 追问 → 评估 → 结束）
- **智能追问**：根据你的回答质量自动生成跟进问题，模拟真实面试官的深挖行为
- **即时评估**：每轮回答后给出评分和改进建议
- **自动归档**：面试结束后自动保存记录，支持导出为 Markdown / HTML / PDF / DOCX

### 知识检索 (RAG)

- **双模式检索**：支持 TF-IDF（离线默认）和外部 Embedding API 两种向量检索方式
- **知识库管理**：加载 Markdown 知识文件，自动解析 YAML frontmatter 元数据
- **文件监听**：知识库文件变更时自动重建索引，无需手动刷新
- **上下文注入**：检索到的知识片段自动注入 LLM 提示词，让面试问答更精准

### 其他功能

- **RAG 对话**：独立于模拟面试的知识问答模式，随时查阅知识点
- **成本追踪**：按日/周/月统计 LLM Token 消耗与费用
- **多供应商**：支持配置多个 LLM 供应商，灵活切换
- **主题切换**：浅色/深色/跟随系统三种主题模式

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 桌面壳 | PyQt6 + QWebEngine | 窗口容器、系统托盘 |
| 前端 | Vue 3 + TypeScript + Element Plus + Pinia + ECharts | 单页应用 |
| 通信 | QWebChannel | Python ↔ JavaScript 双向调用 |
| LLM | DeepSeek API（OpenAI 兼容协议） | 面试问答、内容生成 |
| 检索 | TF-IDF (scikit-learn) / 外部 Embedding API | 向量检索 |
| 打包 | PyInstaller | Windows 单目录 EXE |

## 安装

### 环境要求

- **Python** >= 3.11
- **Node.js** >= 18（仅构建前端时需要）
- **操作系统**：Windows（主要支持），Linux/macOS 可运行但未充分测试

### 步骤

```bash
# 1. 克隆仓库
git clone https://github.com/Serendipity103/MockMate.git
cd MockMate

# 2. 创建虚拟环境并安装 Python 依赖
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
# source venv/bin/activate

pip install -r requirements.txt

# 3. 构建前端
cd frontend
npm install
npm run build
cd ..

# 4. 配置
cp config.example.json config.json
# 编辑 config.json，填入你的 DeepSeek API Key
```

## 使用方法

### 启动应用

```bash
python run.py
```

应用启动后会打开桌面窗口，左侧导航栏提供以下页面：

| 页面 | 功能 |
|------|------|
| **模拟面试** | 开始一场 AI 驱动的模拟面试，包含提问、追问、评估全流程 |
| **RAG 对话** | 基于知识库的问答对话，随时查阅知识点 |
| **知识库** | 浏览已加载的知识文件，查看索引状态 |
| **历史记录** | 查看过往面试记录，支持跨路径汇总 |
| **成本统计** | 查看 Token 消耗和费用统计（日/周/月） |
| **设置** | 配置 LLM 供应商、检索模式、知识库路径等 |
| **关于** | 版本信息与环境检测 |

### 配置说明

编辑 `config.json` 进行配置：

```jsonc
{
  "knowledge_base_path": "/path/to/your/knowledge-base",  // Markdown 知识文件目录
  "interviews_path": "/path/to/your/interviews",          // 面试记录保存目录
  "providers": [
    {
      "id": "default",
      "name": "DeepSeek",
      "api_key": "sk-xxxx",                               // 你的 API Key
      "base_url": "https://api.deepseek.com",
      "model": "deepseek-chat",
      "enabled": true
    }
  ],
  "active_provider_id": "default",
  "rag_mode": "tfidf",           // "tfidf"（离线）或 "embedding"（需配置 embedding_api）
  "max_follow_ups": 2,           // 每题最大追问次数
  "context_window": 3,           // 对话上下文窗口大小
  "top_k": 5,                    // RAG 检索返回数量
  "theme": "light"               // "light" / "dark" / "system"
}
```

### 知识库文件格式

知识库使用 Markdown 文件，支持 YAML frontmatter：

```markdown
---
title: "React Hooks 原理"
tags: ["React", "前端", "Hooks"]
difficulty: "中级"
---

# React Hooks 原理

Hooks 是 React 16.8 引入的特性，允许在函数组件中使用状态和生命周期...
```

## 开发

### 项目结构

```
MockMate/
├── run.py                      # 应用入口
├── config.example.json         # 配置模板
├── requirements.txt            # Python 依赖
├── pyproject.toml              # 项目元数据
├── interview-assistant.spec    # PyInstaller 打包配置
│
├── src/                        # Python 后端
│   ├── app.py                  #   PyQt6 窗口管理
│   ├── bridge.py               #   QWebChannel 前后端桥接
│   ├── config.py               #   配置管理
│   ├── version.py              #   版本号
│   ├── core/                   #   核心逻辑
│   │   ├── agent.py            #     面试 Agent 状态机
│   │   ├── rag.py              #     RAG 检索管线
│   │   ├── vector_store.py     #     向量存储（TF-IDF / Embedding）
│   │   ├── cost_tracker.py     #     Token 成本追踪
│   │   └── prompts.py          #     提示词模板
│   ├── knowledge/              #   知识库管理
│   │   ├── loader.py           #     Markdown 加载器
│   │   ├── indexer.py          #     文件变更监听
│   │   ├── models.py           #     数据模型
│   │   └── question_gen.py     #     面试题生成
│   └── obsidian/               #   面试记录归档
│       └── archive.py          #     归档与导出
│
├── frontend/                   # Vue 3 前端
│   ├── src/
│   │   ├── App.vue             #   根组件
│   │   ├── views/              #   7 个页面组件
│   │   ├── stores/             #   Pinia 状态管理
│   │   ├── utils/bridge.ts     #   QWebChannel 前端封装
│   │   └── router/             #   路由配置
│   └── package.json
│
├── data/                       # 运行时数据
│   ├── questions/              #   预置面试题（130+ 道）
│   └── interviews/             #   面试记录存档
│
└── tests/                      # 测试
```

### 开发模式

```bash
# 终端 1：启动前端开发服务器（热更新）
cd frontend
npm run dev

# 终端 2：启动 Python 后端
python run.py
```

开发模式下，QWebEngineView 会加载 `http://localhost:5173`（Vite 默认端口），支持前端热更新。

### 运行测试

```bash
python -m pytest tests/ -v
```

### 打包发布

```bash
# 确保前端已构建
cd frontend && npm run build && cd ..

# PyInstaller 打包
pyinstaller --clean interview-assistant.spec

# 产物在 dist/AI面试助手/ 目录下
```

## 预置面试题

项目内置 130+ 道面试题，覆盖以下方向：

| 分类 | 数量 | 示例 |
|------|------|------|
| AI / LLM | 35 | Transformer 架构、RAG 原理、Fine-tuning 方法 |
| Python | 35 | GIL 机制、装饰器、异步编程 |
| Algorithm | 18 | 动态规划、图算法、复杂度分析 |
| Database | 18 | 索引原理、事务隔离、SQL 优化 |
| Network | 12 | TCP/UDP、HTTP/HTTPS、DNS 解析 |
| Operating System | 12 | 进程/线程、内存管理、文件系统 |

## 开源许可

[MIT License](LICENSE)
