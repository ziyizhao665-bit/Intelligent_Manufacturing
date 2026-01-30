# 智能制造知识问答（GraphRAG）



## 功能概览

- **GraphRAG 索引构建**：从 TXT/CSV 文档中抽取实体、关系与社区报告，生成可检索的知识图谱
- **本地搜索**：围绕具体实体做细粒度检索，适合“某实体/概念的具体问题”
- **全局搜索**：基于社区摘要做主题级检索，适合“整体概况、趋势、对比”类问题
- **混合搜索**：一次请求同时返回本地 + 全局结果
- **OpenAI 兼容 API**：`/v1/chat/completions`、`/v1/models`，便于接入现有前端或 Agent
- **知识图谱可视化**：支持 Neo4j 与 3D 图（Plotly）展示

---

## 项目结构

```
Intelligent_Manufacturing_Answering_Test/
├── ragtest/                    # GraphRAG 工作目录（索引与配置均在此）
│   ├── input/                  # 原始文档（.txt）
│   ├── inputs/artifacts/       # 索引产物（parquet、lancedb 等）
│   ├── cache/                  # 构建缓存
│   ├── prompts/                # 实体抽取、社区报告等提示词
│   ├── .env                    # API 与路径配置（需自行配置）
│   ├── settings.yaml           # GraphRAG 管道与模型配置
│   └── utils/                  # 服务与工具脚本
│       ├── main.py             # FastAPI 问答服务入口
│       ├── apiTest.py          # 接口测试脚本
│       ├── neo4jTest.py        # 将索引导入 Neo4j 并可视化
│       ├── Knowledge_Graph.py  # 3D 知识图谱可视化
│       ├── ChatKBQA.py         # 知识库问答辅助逻辑
│       └── spider.py           # 网页爬取并转 Markdown（可选）
├── text/                       # 示例/备用文档（如 ABB.txt）
├── other/temp/                 # 示例 .env、settings.yaml
├── requirements.txt
├── install_with_mirror.bat     # 使用清华镜像安装依赖
└── README.md
```

---

## 环境要求

- **Python**：3.10+（建议使用 Anaconda 或 venv）
- **GraphRAG**：0.3.0（见 `requirements.txt`）
- **大模型与 Embedding**：支持 OpenAI 接口的任意后端（见下方「支持的模型」）

---

## 安装与依赖

```bash
# 进入项目目录
cd Intelligent_Manufacturing_Answering_Test

# 创建并激活虚拟环境（推荐）
conda create -n graphrag python=3.10 -y
conda activate graphrag

# 安装依赖（国内可选用镜像）
pip install -r requirements.txt

# 或使用项目提供的镜像脚本（Windows）
install_with_mirror.bat
```

主要依赖包括：`graphrag==0.3.0`、`fastapi`、`uvicorn`、`pandas`、`tiktoken`、`python-dotenv` 等，详见 `requirements.txt`。

---

## 配置说明

### 1. 目录与初始化

在 `ragtest` 下确保存在以下目录（若不存在请创建）：

```bash
cd ragtest
mkdir -p input inputs cache
```

将待构建知识库的 **TXT 文档** 放入 `ragtest/input/`。

### 2. 环境变量 `.env`

在 `ragtest/` 下放置 `.env`，可参考 `other/temp/.env`。必选变量示例：

```ini
# 大模型 API（构建索引 + 问答）
GRAPHRAG_API_BASE=https://your-api-endpoint/v1
GRAPHRAG_CHAT_API_KEY=your-chat-api-key
GRAPHRAG_CHAT_MODEL=your-chat-model

# Embedding 模型（索引与检索）
GRAPHRAG_EMBEDDING_API_KEY=your-embedding-api-key
GRAPHRAG_EMBEDDING_MODEL=your-embedding-model

# 路径（相对于 ragtest/）
GRAPHRAG_INPUT_DIR=input
GRAPHRAG_CACHE_DIR=cache
GRAPHRAG_STORAGE_DIR=inputs/artifacts
GRAPHRAG_REPORTING_DIR=inputs/reports

# 提示词文件
GRAPHRAG_ENTITY_EXTRACTION_PROMPT_FILE=prompts/entity_extraction.txt
GRAPHRAG_SUMMARIZE_DESCRIPTIONS_PROMPT_FILE=prompts/summarize_descriptions.txt
GRAPHRAG_CLAIM_EXTRACTION_PROMPT_FILE=prompts/claim_extraction.txt
GRAPHRAG_COMMUNITY_REPORT_PROMPT_FILE=prompts/community_report.txt
```

### 3. 配置文件 `settings.yaml`

在 `ragtest/` 下放置 `settings.yaml`，可拷贝 `other/temp/settings.yaml` 再按需修改。重点可调整：

- `llm` / `embeddings`：模型名、`api_base`、`temperature`、`top_p`、`batch_size` 等
- `chunks.size`、`chunks.overlap`：文本切块大小与重叠
- `entity_extraction.entity_types`：实体类型（如 organization, person, geo, event）

若使用**智谱、讯飞**等厂商，需按其文档调整 `temperature`、`top_p`、`batch_max_tokens` 等，详见原 README 中「注意2」「注意3」。

### 4. 支持的模型示例

| 类型     | 说明 |
|----------|------|
| **OpenAI** | 直接配置 `api.openai.com` 或代理地址 |
| **One-API** | 将 `GRAPHRAG_API_BASE` 指向 One-API 地址（如 `http://IP:3000/v1`） |
| **通义 / 智谱 / 文心 / 星火等** | 通过 One-API 或兼容 OpenAI 的网关 |
| **Ollama 本地** | `GRAPHRAG_API_BASE=http://localhost:11434/v1`，Chat 与 Embedding 使用对应模型名 |

---

## 构建 GraphRAG 索引

以下命令均在 **`ragtest/`** 目录下执行。

### 1. 初始化

```bash
python -m graphrag.index --init --root ./
```

### 2. 提示词优化（可选，中文语料推荐）

```bash
python -m graphrag.prompt_tune --config ./settings.yaml --root ./ --no-entity-types --language Chinese --output ./prompts
```

### 3. 运行索引管道

```bash
python -m graphrag.index --root ./
```

完成后，产物会出现在 `ragtest/inputs/artifacts/`（如 parquet 表、LanceDB 等）。

---

## 启动问答服务

### 1. 修改 `main.py` 中的路径

打开 `ragtest/utils/main.py`，将 **`INPUT_DIR`** 改为本机索引产物目录，例如：

```python
INPUT_DIR = r"你的路径/ragtest/inputs/artifacts"
```

确保该目录下存在索引生成的文件（如 `create_final_entities`、`create_final_community_reports` 等）。

### 2. 启动 FastAPI 服务

```bash
cd ragtest/utils
python main.py
```

默认监听 **8012** 端口（可在 `main.py` 中修改 `PORT`）。

### 3. API 说明

| 接口 | 方法 | 说明 |
|------|------|------|
| `/v1/chat/completions` | POST | 与 OpenAI 格式兼容的对话补全；通过 `model` 选择检索模式 |
| `/v1/models` | GET | 返回可用模型列表 |

**请求体中的 `model` 取值：**

- `graphrag-local-search:latest`：仅本地搜索
- `graphrag-global-search:latest`：仅全局搜索
- `full-model:latest`：先本地再全局，返回综合结果

支持 `stream: true` 流式输出。

---

## 测试问答接口

在项目根或 `ragtest/utils` 下运行测试脚本（需先启动 `main.py`）：

```bash
python ragtest/utils/apiTest.py
```

在 `apiTest.py` 中可修改 `url`、`messages[].content` 以及使用的 `model`（local/global/full）进行不同场景测试。

---

## 知识图谱可视化

### Neo4j

1. 安装依赖：`pip install pandas neo4j`
2. 在 `ragtest/utils/neo4jTest.py` 中配置：
   - `GRAPHRAG_FOLDER`：指向本机 `ragtest/inputs/artifacts`
   - `NEO4J_URI`、`NEO4J_USERNAME`、`NEO4J_PASSWORD`
3. 运行：`python neo4jTest.py`，将实体与关系导入 Neo4j，再在 Neo4j 中查询与可视化。

### 3D 图（Plotly）

在 `Knowledge_Graph.py` 中设置 `directory` 为 `ragtest/inputs/artifacts`，运行后生成基于 Plotly 的 3D 知识图谱。

---

## GraphRAG 概念简述

- **索引（Indexing）**：从文档中抽取实体、关系、声明，做社区划分并生成社区报告，再生成向量索引。
- **本地搜索**：根据问题找到相关实体与文本块，在“实体+原文”的上下文中回答，适合具体事实类问题。
- **全局搜索**：利用社区报告做主题级摘要与映射/规约，适合“整体上有什么主题、趋势如何”类问题。

更多概念与参数可参考：[GraphRAG 官方文档](https://microsoft.github.io/graphrag/query/overview/)。

---

## 相关链接

- **GraphRAG 源码**：https://github.com/microsoft/graphrag  
- **本仓库**：https://github.com/NanGePlus/GraphragTest  / https://gitee.com/NanGePlus/GraphragTest  
- **One-API**：https://github.com/songquanpeng/one-api  

---

## 视频教程（可选）

| 内容 | B 站 | YouTube |
|------|------|---------|
| 开发环境搭建（Anaconda + PyCharm） | [BV1q9HxeEEtT](https://www.bilibili.com/video/BV1q9HxeEEtT/) | [myVgyitFzrA](https://youtu.be/myVgyitFzrA) |
| GraphRAG + 通义千问 构建与检索 | [BV1yzHxeZEG5](https://www.bilibili.com/video/BV1yzHxeZEG5/) | [w9CRDbafhPI](https://youtu.be/w9CRDbafhPI) |
| 知识图谱 Neo4j 可视化 | [BV1prHxe4E9J](https://www.bilibili.com/video/BV1prHxe4E9J/) | [IqE-FP3YLj4](https://youtu.be/IqE-FP3YLj4) |
| GraphRAG 0.3.0 对比评测（GPT-4o-mini / Qwen-plus） | [BV1maHxeYEB1](https://www.bilibili.com/video/BV1maHxeYEB1/) | [iXfsJrXCEwA](https://youtu.be/iXfsJrXCEwA) |
| GraphRAG + 智谱 / 讯飞星火 / Ollama | 见原 README 或上述 B 站链接 | - |

---

## 注意事项

1. **索引与问答路径一致**：`main.py` 中的 `INPUT_DIR` 必须指向已成功构建的 `inputs/artifacts`，否则服务会报错或无法加载索引。
2. **大模型与 Embedding 限制**：不同厂商对 `temperature`、`top_p`、`batch_size`、`max_tokens` 有限制，需在 `settings.yaml` 和 `.env` 中按文档调整。
3. **GraphRAG 版本**：当前项目按 **0.3.0** 编写；若升级到 0.4.0+，API 与索引结构可能有变化，请参考官方更新说明。
4. **Neo4j / 3D 可视化**：仅依赖索引产物路径与对应依赖包，与问答服务是否启动无关。

---

## 许可证与致谢

本仓库基于微软 GraphRAG 与社区实践整理，供学习与二次开发使用。使用第三方大模型与 Neo4j 等请遵守各自服务条款。
