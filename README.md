<div align="center">

<img src="frontend/logo.svg" width="120" alt="NexusMind">

# NexusMind

**基于 LangGraph 的 Multi-Agent GraphRAG 智能知识库平台**

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Vue 3](https://img.shields.io/badge/Vue-3.x-4FC08D?style=flat&logo=vuedotjs&logoColor=white)](https://vuejs.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2+-1C3C3C?style=flat&logo=langchain&logoColor=white)](https://langchain-ai.github.io/langgraph/)
[![Milvus](https://img.shields.io/badge/Milvus-2.5-00A1E0?style=flat&logo=milvus&logoColor=white)](https://milvus.io/)
[![Neo4j](https://img.shields.io/badge/Neo4j-5.26-4581C3?style=flat&logo=neo4j&logoColor=white)](https://neo4j.com/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat&logo=docker&logoColor=white)](https://www.docker.com/)
[![DeepSeek](https://img.shields.io/badge/LLM-DeepSeek-4A90D9?style=flat)](https://platform.deepseek.com/)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat)](LICENSE)

</div>

---

## 📖 项目简介

NexusMind 是一个面向企业的 **Multi-Agent GraphRAG 智能知识库平台**，采用 LangGraph 构建的 Supervisor-Worker 多智能体架构，深度集成知识图谱（Neo4j）、混合检索（Dense + Sparse + Graph）和 MCP 工具调用协议，实现复杂知识问答、多智能体协同推理和自主工作流执行。

**核心亮点：**

- **6 类 AI Agent 协同工作**：Supervisor 智能路由，支持并行调度与动态分发
- **GraphRAG 知识图谱增强**：实体关系自动抽取 → Leiden 社区聚类 → 双模图检索（Local + Global）
- **三通道 RRF 融合检索**：Dense Embedding + BM25 + Graph Retrieval，自适应权重动态调整
- **自纠错闭环**：Planner → Critique → Replan，LLM 自动检测并修复幻觉（最多 2 轮重试）
- **Human-in-the-Loop**：低置信度场景触发人工审核，MySQL Checkpointer 支持断点恢复
- **多租户安全架构**：JWT 认证 + MySQL/Milvus/Neo4j 三层数据隔离 + SQL 四层执行防御

---

## 🏗️ 系统架构

```
┌──────────────────────────────────────────────────────────┐
│                   Vue 3 SPA (CDN)                         │
│   对话界面 · 知识库管理 · 深度研究 · 推理追踪可视化          │
└───────────────────────┬──────────────────────────────────┘
                        │ SSE / HTTP / JWT
┌───────────────────────▼──────────────────────────────────┐
│              FastAPI (Uvicorn, Python 3.12+)              │
├──────────────────────────────────────────────────────────┤
│          LangGraph Supervisor-Worker 多智能体编排           │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────┐ │
│  │ Supervisor  │  │   Planner    │  │   Critique /    │ │
│  │ (意图路由)    │  │ (DAG 拆解)   │  │   Replan (自纠)  │ │
│  └──────┬──────┘  └──────────────┘  └─────────────────┘ │
│         │                                                  │
│  ┌──────┼──────────────────────────────────────────┐     │
│  │      ▼          ▼          ▼         ▼         ▼      │
│  │ RAG Spec   Local Graph  Global    Web      Direct    │
│  │ (文档检索)   Search      Graph    Search    Answer    │
│  │            (邻居扩展)    Search   (Tavily)  (闲聊)     │
│  └──────────────────────────────────────────────────┘     │
├──────────────────────────────────────────────────────────┤
│              检索增强层                                     │
│  Dense + Sparse + Graph RRF · Rerank · Auto-Merge         │
│  Query Rewrite (Step-Back / HyDE / Complex)               │
├──────────────────────────────────────────────────────────┤
│              存储 & 服务层                                   │
│  Milvus (向量库) · Neo4j (图库) · MySQL (关系库)            │
│  Redis (缓存/锁/队列) · MinIO (对象存储)                    │
└──────────────────────────────────────────────────────────┘
```

---

## 🛠️ 技术栈

| 类别 | 技术 | 说明 |
|------|------|------|
| **后端框架** | FastAPI + Uvicorn | 异步高性能 API，SSE 流式响应 |
| **AI 编排** | LangChain + LangGraph | StateGraph 多智能体工作流 |
| **大语言模型** | DeepSeek API (OpenAI 兼容) | Supervisor + 6 Worker Agent |
| **向量数据库** | Milvus 2.5 | HNSW 索引，1536 维稠密 + BM25 稀疏 |
| **图数据库** | Neo4j 5.26 | 知识图谱存储，Cypher 多跳查询 |
| **关系数据库** | MySQL 8.0 / MariaDB | 会话、消息、分块、检查点持久化 |
| **缓存队列** | Redis 7.2 | 语义缓存、HITL 锁、arq 任务队列 |
| **前端** | Vue 3 (CDN) + ECharts | 实时 SSE 渲染，Agent 追踪面板 |
| **可观测性** | OpenTelemetry · Prometheus · structlog | 全链路追踪 + 指标监控 |
| **容器化** | Docker Compose | 12 服务全栈编排 |
| **安全认证** | JWT (PyJWT + passlib) | 多租户 RBAC，三层数据隔离 |

---

## 🚀 快速开始

### 前置要求

- Python 3.12+
- Docker Desktop
- DeepSeek API Key（或其他 OpenAI 兼容 API）

### 1. 启动基础设施

```bash
docker compose up -d
```

启动 Milvus + Neo4j + MySQL + Redis 四个核心服务。

### 2. 安装依赖

```bash
pip install -r requirements-minimal.txt
```

### 3. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入 ARK_API_KEY（DeepSeek Key）
```

### 4. 启动应用

```bash
set PYTHONPATH=.
python start.py
```

浏览器打开 `http://127.0.0.1:8000/`，注册账号后即可使用。

---

## 📂 项目结构

```
nexusmind/
├── backend/
│   ├── agent/           # 6 类 Agent 实现 + Supervisor 编排
│   │   ├── orchestrator.py    # LangGraph 主图（Supervisor + Worker）
│   │   ├── brain.py           # SSE 流式推送、对话存储、HITL
│   │   ├── model_router.py    # 动态模型路由（turbo/plus/max 分级）
│   │   ├── data_analyst.py    # Text-to-SQL + MCP 多数据源
│   │   └── web_searcher.py    # Tavily 联网搜索 + RAG 降级
│   ├── rag/
│   │   ├── pipeline.py        # RAG 工作流（检索→评分→重写→扩展检索）
│   │   ├── utils.py           # 混合检索、RRF 融合、Rerank、Auto-Merge
│   │   └── graph_retriever.py # 图检索：Local Search + Global Search
│   ├── storage/               # MySQL/Neo4j/Redis/Milvus 客户端封装
│   ├── documents/             # 文档解析、分块、实体抽取
│   ├── auth/                  # JWT 认证、多租户 RBAC
│   ├── billing/               # Token 计量、限流、审计
│   ├── memory/                # 用户记忆图谱（v19）
│   ├── research/              # 深度研究引擎（v20/v21）
│   ├── observability/         # OpenTelemetry + Prometheus + structlog
│   └── ha/                    # 熔断降级、指数退避、负载监控
├── frontend/
│   ├── index.html             # Vue 3 SPA 主页面
│   ├── script.js              # 应用逻辑（SSE、API、状态管理）
│   ├── style.css              # 专业蓝白主题样式
│   └── logo.svg               # 神经网络节点 SVG Logo
├── docker-compose.yml         # Docker 全栈服务编排
├── pyproject.toml             # Python 项目配置
└── tests/                     # 70+ 单元测试
```

---

## ⚙️ 核心机制

### Supervisor-Worker 多智能体协作

Supervisor 节点使用 LLM 结构化输出分析用户意图，输出 `{"routes": ["agent_name"], "reason": "选择原因"}`。支持通过 LangGraph `Send` API 并行调度多个 Worker，由 Synthesize 节点合并结果。v8 引入 Critique 事实核查节点，检测到幻觉时触发 Replan 补充查询（最多 2 次重试）。

### GraphRAG 知识图谱

1. **实体抽取**：L2 分块（600 字符）通过 LLM 抽取三元组，11 种实体类型 + 12 种关系谓词 + 70+ 条本体约束规则
2. **图存储**：Neo4j MERGE（name + tenant_id 复合键），关系边携带 source_chunks 溯源
3. **社区发现**：Leiden/Louvain 聚类 → LLM 生成社区摘要 → 向量化存入 Milvus
4. **双模检索**：Local Search（向量→实体→n-hop 扩展）用于多跳推理，Global Search（社区摘要匹配）用于宏观概述

### 自适应图检索

Query Profiler 进行 6 类查询分类（factoid/entity_relation/multi_hop/global_summary/temporal/comparison），RetrievalPlanner 根据类型输出检索策略，GraphUtilityEstimator 用 5 维启发式特征预判图检索价值——低价值直接跳过 Neo4j 节省延迟。

---

## 📊 功能矩阵

| 功能 | 状态 | 说明 |
|------|------|------|
| 多智能体对话 | ✅ | DeepSeek 驱动，6 类 Agent 并行协作 |
| 知识库上传与检索 | ✅ | PDF/Word/Excel/MD 文档摄入 + RAG |
| 知识图谱构建 | ✅ | Neo4j + 实体抽取 + 关系推理 |
| 深度研究 | ✅ | 假设驱动多轮调查 + 证据图谱 + 报告生成 |
| 联网搜索 | ⚠️ | 需配置 Tavily API Key |
| HITL 人机协同 | ✅ | 低置信度自动触发，支持中断恢复 |
| 多租户隔离 | ✅ | JWT + MySQL/Milvus/Neo4j 三层隔离 |
| 可观测性 | ✅ | Prometheus + OpenTelemetry + structlog |

---

## 📝 License

MIT License

---

<div align="center">

**Built with LangGraph · Milvus · Neo4j · FastAPI · Vue 3 · DeepSeek**

</div>
