# 📚 小说人物模拟系统

**基于 RAG 的小说角色智能提取与沉浸式对话模拟平台**

上传一部小说，AI 自动提取人物关系、性格背景与关键场景，然后与小说角色展开沉浸式对话——以他们的口吻，基于他们的记忆。

---

## ✨ 核心功能

- **📖 智能解析** — 上传 `.txt` 小说，自动识别编码（UTF-8 / GBK / GB18030 / Big5），通过 LightRAG 构建知识图谱
- **👤 人物提取** — AI 自动识别角色姓名、性格、背景、重大事件
- **🔗 关系网络** — 可视化交互式关系图谱（vis.js），一目了然角色间的恩怨情仇
- **🎬 场景识别** — 自动提取小说中的高光场景，含地点、人物、原文引用
- **💬 角色扮演对话** — 选定角色与场景后，AI 以角色口吻进行沉浸式对话，最多 20 轮上下文记忆

---

## 🖼️ 界面预览

```
┌─────────────────────────────────────────────────────────┐
│  📚 小说人物模拟系统           [上传小说] [开始模拟]      │
├──────────────────────┬──────────────────────────────────┤
│                      │                                  │
│   关系图谱可视化       │   角色卡片列表                    │
│   (vis.js 网络图)     │   · 性格 / 背景 / 事件            │
│                      │   · 关系展开                      │
│                      │                                  │
├──────────────────────┴──────────────────────────────────┤
│  💬 角色对话面板                                         │
│  [选择角色] [选择场景]                                    │
│  ┌─────────────────────────────────────────────────┐    │
│  │ 角色：叶凡  场景：荒古禁地                         │    │
│  │                                                  │    │
│  │ 你：你为什么要去荒古禁地？                          │    │
│  │ 叶凡：此地凶险万分，但......                       │    │
│  └─────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

---

## 🛠️ 技术栈

| 层级 | 技术 |
|------|------|
| **后端** | Python · FastAPI · Uvicorn |
| **RAG 引擎** | LightRAG（知识图谱 + 向量检索） |
| **LLM** | OpenAI 兼容 API（默认 mimo-v2.5-pro） |
| **Embedding** | SiliconFlow BGE-M3 (1024 维) |
| **前端** | 原生 HTML / CSS / JavaScript |
| **图谱可视化** | vis.js |
| **容器化** | Docker Compose (Neo4j 5，可选) |

---

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone <your-repo-url>
cd jianghu
```

### 2. 安装依赖

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. 配置环境变量

复制示例配置并填入你的 API Key：

```bash
cp .env.example .env
```

编辑 `.env` 文件，配置 LLM 和 Embedding 的 API 地址与密钥。

### 4. 启动服务

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

### 5. 打开浏览器

访问 `http://localhost:8000`，上传小说即可开始体验。

---

## 📁 项目结构

```
jianghu/
├── backend/
│   ├── config.py          # 配置管理（环境变量）
│   ├── models.py          # Pydantic 数据模型
│   ├── main.py            # FastAPI 路由与静态文件服务
│   ├── extraction.py      # LightRAG 小说处理与角色/关系/场景提取
│   └── chat.py            # 对话逻辑与角色扮演 prompt 构建
├── frontend/
│   ├── index.html         # 单页应用
│   ├── css/style.css      # 样式
│   ├── js/
│   │   ├── app.js         # 主逻辑（上传、弹窗、启动模拟）
│   │   ├── graph.js       # 关系图谱渲染
│   │   ├── character.js   # 角色卡片渲染
│   │   └── chat.js        # 对话面板
│   └── vendor/            # vis.js 第三方库
├── data/                  # 示例数据与 RAG 存储
├── docker-compose.yml     # Neo4j 容器（可选）
├── requirements.txt       # Python 依赖
├── .env.example           # 环境变量模板
└── README.md
```

---

## ⚙️ 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `LLM_API_KEY` | LLM API 密钥 | — |
| `LLM_BASE_URL` | LLM API 地址 | — |
| `LLM_MODEL` | 模型名称 | `mimo-v2.5-pro` |
| `EMBEDDING_API_KEY` | Embedding API 密钥 | — |
| `EMBEDDING_BASE_URL` | Embedding API 地址 | `https://api.siliconflow.cn/v1` |
| `EMBEDDING_MODEL` | Embedding 模型 | `BAAI/bge-m3` |
| `HOST` | 服务监听地址 | `0.0.0.0` |
| `PORT` | 服务端口 | `8000` |

---

## 📌 使用流程

```
上传小说 → AI 解析知识图谱 → 自动提取角色/关系/场景
                                         ↓
                              可视化关系图谱 + 角色列表
                                         ↓
                              选择角色 + 选择场景
                                         ↓
                              沉浸式角色扮演对话 💬
```

1. 点击 **上传小说**，选择 `.txt` 格式的小说文件
2. 等待 AI 完成解析（约数分钟，取决于小说长度）
3. 在关系图谱中浏览角色关系，点击节点查看详情
4. 点击 **开始模拟**，选择一个角色和一个场景
5. 开始与角色对话，体验沉浸式小说互动

---

## 📄 License

MIT
