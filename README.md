# 智能聊天客服系统（RAG）

基于 **RAG（检索增强生成）** 技术构建的智能聊天客服系统，支持自定义知识库上传与多会话对话管理，使用阿里云通义千问大模型提供问答能力。

---

## 功能特性

- 💬 **多会话管理**：支持新建、切换、重命名、删除多个对话会话
- 📚 **知识库更新**：通过 Web 界面上传 `.txt` 文件，自动向量化入库
- 🔍 **RAG 检索问答**：结合本地向量库检索与大模型推理，回答更准确
- 🧠 **历史对话记忆**：每个会话拥有独立的持久化历史记录
- 🗂️ **MD5 去重**：上传知识库文件时自动检测重复，避免重复入库

---

## 技术栈

| 组件                                                  | 说明                              |
| ----------------------------------------------------- | --------------------------------- |
| [Streamlit](https://streamlit.io/)                    | Web 前端框架                      |
| [LangChain](https://www.langchain.com/)               | RAG 流程编排                      |
| [ChromaDB](https://www.trychroma.com/)                | 本地向量数据库                    |
| [通义千问 (Qwen)](https://tongyi.aliyun.com/)         | 大语言模型（`qwen3-max`）         |
| [DashScope Embeddings](https://dashscope.aliyun.com/) | 文本向量化（`text-embedding-v4`） |

---

## 项目结构

```
.
├── app_qa.py              # 聊天客服主页面（Streamlit）
├── app_file_upload.py     # 知识库上传页面（Streamlit）
├── rag.py                 # RAG 核心服务（检索 + LLM 链）
├── knowledge_base.py      # 知识库更新服务（含 MD5 去重）
├── vector_stores.py       # ChromaDB 向量检索服务
├── file_history_store.py  # 基于文件的对话历史存储
├── config_data.py         # 全局配置文件
├── chroma_db/             # ChromaDB 向量库持久化目录
├── history/               # 对话历史记录存储目录
└── md5/                   # 已入库文件 MD5 记录
```

---

## 快速开始

### 1. 安装依赖

```bash
pip install streamlit langchain langchain-community langchain-chroma \
            dashscope langchain-text-splitters
```

### 2. 配置 API Key

本项目使用阿里云 DashScope API，运行前需设置环境变量：

```bash
export DASHSCOPE_API_KEY="your_api_key_here"
```

### 3. 修改配置（可选）

在 `config_data.py` 中可调整以下参数：

| 配置项              | 默认值              | 说明                   |
| ------------------- | ------------------- | ---------------------- |
| `model_name`        | `qwen3-max`         | 使用的语言模型         |
| `embedding_model`   | `text-embedding-v4` | 向量嵌入模型           |
| `chunk_size`        | `1000`              | 文本分块最大长度       |
| `chunk_overlap`     | `100`               | 文本分块重叠长度       |
| `search_kwargs_k`   | `2`                 | 检索返回的最相似文档数 |
| `persist_directory` | `./chroma_db`       | 向量库持久化路径       |
| `history_file_path` | `./history`         | 对话历史存储路径       |

### 4. 启动应用

**方式一：启动聊天客服页面**

```bash
streamlit run app_qa.py
```

**方式二：启动知识库上传页面**

```bash
streamlit run app_file_upload.py
```

也可以通过 Streamlit 多页面功能将两个页面整合到同一应用中一起启动。

---

## 使用流程

### 知识库管理

1. 打开知识库上传页面（`app_file_upload.py`）
2. 上传 `.txt` 格式的知识文档
3. 系统自动进行 MD5 去重校验，若文件已存在则跳过入库
4. 文档将被自动分块并向量化存入 ChromaDB

### 聊天问答

1. 打开聊天客服页面（`app_qa.py`）
2. 在左侧侧边栏输入用户名/ID 进行身份确认
3. 点击「**➕ 开启新对话**」创建新的会话，或从下拉列表中选择历史会话
4. 在输入框中输入问题，AI 将基于知识库内容和历史对话记录进行回答
5. 可对会话进行重命名或删除操作

---

## 核心模块说明

### `rag.py` — RAG 服务

- 从向量库检索与用户问题最相关的文档片段
- 将检索结果与历史对话记录一起注入提示词
- 调用通义千问模型生成最终回答，支持流式输出

### `knowledge_base.py` — 知识库服务

- 对上传的文本文件进行 MD5 校验以防止重复入库
- 使用 `RecursiveCharacterTextSplitter` 对长文本进行智能分块
- 将文本块向量化后存入 ChromaDB，并记录来源文件名及入库时间

### `file_history_store.py` — 历史记录服务

- 每个会话的对话历史以 JSON 文件形式持久化存储在本地
- 支持跨会话、跨重启的长期记忆保持