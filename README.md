# LangChain Demo - 智能代理项目

基于 LangChain 和 LangGraph 的智能代理演示项目，实现了 RAG（检索增强生成）架构和 SQL 数据问答系统。

## 功能特性

- **RAG 代理系统**：从网页加载文档，构建向量数据库，支持语义检索和多轮对话
- **SQL 数据问答**：自然语言查询数据库，自动生成 SQL 并执行
- **后端 API 服务**：FastAPI 提供 RESTful API
- **前端界面**：响应式 Web 界面
- **Docker 支持**：一键部署

## 技术栈

- **LangChain** 1.2.13 - LLM 应用开发框架
- **LangGraph** 1.1.3 - 有状态多步骤应用
- **ChromaDB** 1.5.5 - 向量数据库
- **DeepSeek Chat** - 大语言模型
- **FastAPI** - 后端 API 框架
- **SQLite** - 关系型数据库

## 快速开始

### 环境准备

1. Python 3.12.10
2. Ollama（本地嵌入模型）
3. DeepSeek API 密钥

### 安装依赖

```bash
# 激活虚拟环境
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 配置环境变量

复制 `.env.example` 为 `.env` 并配置：

```env
DEEPSEEK_API_KEY=your-deepseek-api-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat
```

### 启动 Ollama

```bash
ollama serve
ollama pull all-minilm
```

### 运行项目

#### 方式一：直接运行

```bash
python backend/main.py
```

#### 方式二：使用启动脚本

```bash
start.bat
```

#### 方式三：使用 Docker

```bash
docker-compose up
```

访问 http://localhost:8000

## 项目结构

```
langChain-demo/
├── backend/           # 后端 API 服务
│   ├── api/          # API 路由
│   ├── services/     # 业务逻辑
│   ├── database/     # 数据库连接
│   └── middleware/   # 中间件
├── frontend/         # 前端界面
│   ├── css/          # 样式文件
│   └── js/           # JavaScript
├── data/            # 数据文件
├── docker/          # Docker 配置
├── sql_qa_system.py # SQL 问答系统
├── test-1.py        # RAG 演示脚本
└── test_sql_qa.py   # SQL 测试脚本
```

## API 文档

启动服务后访问：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 使用示例

### RAG 代理查询

```python
from test-1 import *

# 代理会自动检索相关文档并回答
response = agent_executor.invoke(
    {"messages": [("user", "这篇文章讲了什么？")]}
)
```

### SQL 数据查询

```python
from sql_qa_system import SQLQASystem

system = SQLQASystem()

# 自然语言查询
result = system.query("统计有多少个艺术家")
print(result["answer"])
```

## 常见问题

### Ollama 连接失败

确保 Ollama 服务正在运行：

```bash
ollama serve
ollama list
```

### DeepSeek API 调用失败

检查 API 密钥和网络连接。

### 数据库连接失败

确保数据库文件存在于 `data/Chinook.db`。

## 许可证

本项目仅供学习和演示使用。

## 贡献

欢迎提交 Issue 和 Pull Request！