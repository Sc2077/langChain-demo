# LangChain Demo - 智能代理项目

## 项目概述

这是一个基于 LangChain 和 LangGraph 的智能代理演示项目，实现了 RAG（检索增强生成）架构，支持从网页加载文档、构建向量数据库、创建检索工具，并通过代理进行多轮对话。

## 技术栈

### 核心框架
- **LangChain**: 1.2.13 - LLM 应用开发框架
- **LangGraph**: 1.1.3 - 用于构建有状态、多步骤的应用
- **LangChain Core**: 1.2.22 - LangChain 核心组件

### 向量数据库
- **ChromaDB**: 1.5.5 - 向量存储和检索

### 语言模型
- **DeepSeek Chat**: 通过 OpenAI API 兼容接口访问
  - Base URL: `https://api.deepseek.com/v1`
  - Temperature: 0（确定性输出）

### 嵌入模型
- **Ollama all-minilm**: 本地嵌入模型
  - Base URL: `http://localhost:11434`
  - 模型: `all-minilm`

### 文档处理
- **BeautifulSoup4**: 4.14.3 - HTML 解析
- **LangChain Text Splitters**: 1.1.1 - 文档分割
  - 使用 `TokenTextSplitter` 进行 token 级别分割
  - chunk_size: 200 tokens
  - chunk_overlap: 20 tokens

### 其他依赖
- **langchain_openai**: 1.1.12 - OpenAI 兼容接口
- **langchain_ollama**: 1.0.1 - Ollama 集成
- **langchain_chroma**: 1.1.0 - ChromaDB 集成
- **langchain_community**: 0.4.1 - 社区工具集成

## 项目架构

```
┌─────────────┐
│   用户输入   │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────┐
│      Agent Executor (LangGraph)      │
│  - 记忆管理 (MemorySaver)            │
│  - 工具调度                          │
│  - 多轮对话支持                      │
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│         LLM (DeepSeek Chat)          │
│  - 理解用户意图                      │
│  - 生成响应                          │
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│      检索工具 (Retriever Tool)       │
│  - 查询向量数据库                    │
│  - 返回相关文档片段                  │
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│       Chroma 向量数据库              │
│  - 存储文档嵌入向量                  │
│  - 语义相似度搜索                    │
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│      文档处理流程                    │
│  1. WebBaseLoader 加载网页          │
│  2. BeautifulSoup 解析 HTML         │
│  3. TokenTextSplitter 分割文档      │
│  4. OllamaEmbeddings 生成嵌入       │
└─────────────────────────────────────┘
```

## 快速开始

### 环境准备

1. **Python 环境**
   - Python 3.12.10
   - 虚拟环境已配置在 `./venv`

2. **安装依赖**
   ```powershell
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **启动 Ollama 服务**
   ```powershell
   # 确保已安装并运行 Ollama
   ollama serve
   # 下载嵌入模型
   ollama pull all-minilm
   ```

### 运行项目

```powershell
# 激活虚拟环境
venv\Scripts\activate

# 运行演示脚本
python test-1.py
```

## 配置说明

### API 密钥配置

在 `test-1.py` 中配置 DeepSeek API：

```python
llm = ChatOpenAI(
    model="deepseek-chat",
    temperature=0,
    openai_api_key="your-api-key-here",
    base_url="https://api.deepseek.com/v1"
)
```

**安全提示**: 建议使用环境变量存储 API 密钥：
```python
import os
api_key = os.getenv("DEEPSEEK_API_KEY")
```

### 文档分割配置

当前使用 `TokenTextSplitter` 进行分割：

```python
text_splitter = TokenTextSplitter(
    chunk_size=200,      # 每个 chunk 的 token 数
    chunk_overlap=20     # chunk 之间的重叠 token 数
)
```

**注意**: `chunk_size=200` 适配 `all-minilm` 模型的 512 token 限制。

### User-Agent 配置

项目设置了自定义 User-Agent 以避免被网站拒绝：

```python
os.environ["USER_AGENT"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
```

## 功能特性

### 1. 智能检索

- 从指定 URL 加载网页内容
- 解析 HTML 并提取正文内容
- 将文档分割为小片段
- 生成嵌入向量并存储到 ChromaDB

### 2. 代理执行器

- 使用 `create_agent` 创建智能代理
- 支持多轮对话（通过 `thread_id` 保留记忆）
- 自动决定何时使用检索工具

### 3. 多轮对话支持

```python
# 第一轮对话
config = {"configurable": {"thread_id": "1"}}
response = agent_executor.invoke(
    {"messages": [("user", "这篇文章讲了什么？")]},
    config=config
)

# 第二轮对话（会记住之前的上下文）
response2 = agent_executor.invoke(
    {"messages": [("user", "具体讲了哪几个方面？")]},
    config=config
)
```

## 代码结构

### 主要文件

- **test-1.py**: 主程序文件，包含完整的代理实现

### 代码模块说明

```python
# 导入核心依赖
import bs4
import os
from langchain_core.tools import create_retriever_tool
from langchain_chroma import Chroma
from langchain_community.document_loaders import WebBaseLoader
from langchain_openai import ChatOpenAI
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import TokenTextSplitter
from langgraph.checkpoint.memory import MemorySaver
from langchain.agents import create_agent

# 1. 初始化记忆
memory = MemorySaver()

# 2. 配置 LLM
llm = ChatOpenAI(model="deepseek-chat", ...)

# 3. 配置嵌入模型
embeddings = OllamaEmbeddings(model="all-minilm", ...)

# 4. 加载和解析文档
loader = WebBaseLoader(web_paths=(url,), bs_kwargs=...)
docs = loader.load()

# 5. 分割文档
text_splitter = TokenTextSplitter(chunk_size=200, chunk_overlap=20)
splits = text_splitter.split_documents(docs)

# 6. 构建向量数据库
vectorstore = Chroma.from_documents(documents=splits, embedding=embeddings)
retriever = vectorstore.as_retriever()

# 7. 创建检索工具
tool = create_retriever_tool(
    retriever,
    "blog_post_retriever",
    "Searches and returns excerpts from the Autonomous Agents blog post."
)

# 8. 创建代理
agent_executor = create_agent(llm, tools=[tool], checkpointer=memory)

# 9. 执行查询
response = agent_executor.invoke({"messages": [("user", query)]}, config=config)
```

## 调试与验证

### 验证文档加载

```python
if not docs or not docs[0].page_content:
    print("Document content is empty. Check loader or URL.")
    exit(1)
```

### 验证文档分割

```python
if len(splits) == 0:
    print("No splits generated. Check splitter configuration.")
    exit(1)
```

### 验证 Token 数量

```python
# 取消注释以查看每个 chunk 的 token 数
for i, doc in enumerate(splits):
    tokens = text_splitter._tokenizer.encode(doc.page_content)
    print(f"Chunk {i}: {len(tokens)} tokens")
```

## 常见问题

### 1. Ollama 连接失败

**问题**: 无法连接到 `http://localhost:11434`

**解决方案**:
```powershell
# 确保 Ollama 正在运行
ollama serve

# 验证模型已下载
ollama list
```

### 2. DeepSeek API 调用失败

**问题**: API 密钥无效或网络连接问题

**解决方案**:
- 检查 API 密钥是否正确
- 验证网络连接
- 确认 API 端点可访问

### 3. 文档分割结果为空

**问题**: `len(splits) == 0`

**解决方案**:
- 检查网页是否可访问
- 验证 BeautifulSoup 选择器是否正确
- 调整 `chunk_size` 和 `chunk_overlap` 参数

### 4. 向量检索效果不佳

**问题**: 检索结果不相关

**解决方案**:
- 增大 `chunk_size`（如改为 300-400）
- 调整 `chunk_overlap`（如改为 50）
- 尝试其他嵌入模型（如 `nomic-embed-text`）

## 扩展建议

### 1. 支持多文档

```python
web_paths = (
    "https://lilianweng.github.io/posts/2023-06-23-agent/",
    "https://lilianweng.github.io/posts/2023-09-07-prompt-engineering/",
)
loader = WebBaseLoader(web_paths=web_paths, bs_kwargs=...)
```

### 2. 添加更多工具

```python
from langchain_core.tools import tool

@tool
def calculator(expression: str) -> str:
    """计算数学表达式"""
    try:
        result = eval(expression)
        return f"结果: {result}"
    except:
        return "计算错误"

tools = [tool, calculator]
```

### 3. 使用更强的嵌入模型

```python
embeddings = OllamaEmbeddings(
    model="nomic-embed-text",  # 更强大的嵌入模型
    base_url="http://localhost:11434"
)
```

### 4. 添加流式输出

```python
async for chunk in agent_executor.astream({"messages": [("user", query)]}, config=config):
    print(chunk, end="", flush=True)
```

## 参考资料

- [LangChain 官方文档](https://python.langchain.com/)
- [LangGraph 文档](https://langchain-ai.github.io/langgraph/)
- [ChromaDB 文档](https://docs.trychroma.com/)
- [DeepSeek API 文档](https://platform.deepseek.com/api-docs/)
- [Ollama 文档](https://ollama.com/docs)

## 许可证

本项目仅供学习和演示使用。

## 贡献

欢迎提交 Issue 和 Pull Request！

---

# SQL 数据问答系统

## 系统概述

基于 LangChain 的 SQL 数据问答系统，支持自然语言查询数据库，自动生成 SQL，执行查询，并用自然语言解释结果。

## 技术栈

### 数据库
- **SQLite**: Chinook 音乐商店数据库
  - 包含 11 个核心业务表
  - 涵盖艺术家、专辑、音轨、客户、订单等数据

### 核心组件
- **LangChain SQL Agent**: 自动生成和执行 SQL
- **SQLDatabaseToolkit**: 提供 SQL 相关工具
- **MemorySaver**: 支持多轮对话

### 数据处理
- **SQLAlchemy**: 2.0.35 - 数据库 ORM
- **pandas**: 2.2.3 - 数据处理和分析
- **matplotlib**: 3.9.2 - 数据可视化
- **plotly**: 5.24.1 - 交互式可视化

### 其他依赖
- **langchain-experimental**: 0.4.1 - 实验性功能

## 数据库架构

### Chinook 数据库表结构

```
┌──────────────┐
│   Artists    │ (艺术家表)
├──────────────┤
│ ArtistId (PK)│
│ Name         │
└──────────────┘
       ↓ 1:N
┌──────────────┐
│    Albums    │ (专辑表)
├──────────────┤
│ AlbumId (PK) │
│ Title        │
│ ArtistId (FK)│
└──────────────┘
       ↓ 1:N
┌──────────────┐
│    Tracks    │ (音轨表)
├──────────────┤
│ TrackId (PK) │
│ Name         │
│ AlbumId (FK) │
│ MediaTypeId  │
│ GenreId      │
│ Composer     │
│ Milliseconds │
│ Bytes        │
│ UnitPrice    │
└──────────────┘
       ↓       ↓
┌──────────────┐  ┌──────────────┐
│Invoice_Items │ │   Genres     │
├──────────────┤  ├──────────────┤
│InvoiceLineId │  │ GenreId (PK) │
│InvoiceId (FK)│  │ Name         │
│TrackId (FK)  │  └──────────────┘
│UnitPrice     │
│Quantity      │
└──────────────┘
       ↓
┌──────────────┐
│   Invoices   │ (发票表)
├──────────────┤
│ InvoiceId(PK)│
│ CustomerId   │
│ InvoiceDate  │
│ BillingAddress│
│ BillingCity  │
│ BillingState │
│ BillingCountry│
│ BillingPostalCode│
│ Total        │
└──────────────┘
       ↓ N:1
┌──────────────┐
│  Customers   │ (客户表)
├──────────────┤
│ CustomerId(PK)│
│ FirstName    │
│ LastName     │
│ Company      │
│ Address      │
│ City         │
│ State        │
│ Country      │
│ PostalCode   │
│ Phone        │
│ Fax          │
│ Email        │
│ SupportRepId │
└──────────────┘
```

## 快速开始

### 环境准备

1. **安装依赖**
   ```powershell
   venv\Scripts\activate
   pip install sqlalchemy==2.0.35
   pip install pandas==2.2.3
   pip install matplotlib==3.9.2
   pip install plotly==5.24.1
   pip install langchain-experimental==0.4.1
   ```

2. **数据库已配置**
   - 数据库文件：`data/Chinook.db`
   - 已下载并准备好

### 运行系统

```powershell
# 激活虚拟环境
venv\Scripts\activate

# 运行 SQL 问答系统
python sql_qa_system.py
```

### 运行测试

```powershell
# 运行测试脚本
python test_sql_qa.py
```

## 功能特性

### 1. 自然语言转 SQL

系统会自动将用户的问题转换为 SQL 查询：

```python
system = SQLQASystem()

# 用户问题
question = "统计有多少个艺术家"

# 系统自动生成 SQL
# SELECT COUNT(*) as artist_count FROM Artist
```

### 2. SQL 查询执行

自动执行生成的 SQL 并返回结果：

```python
result = system.query("列出所有艺术家")
# 返回包含答案和结果的字典
```

### 3. 结果自然语言解释

LLM 会自动将查询结果转换为自然语言解释：

```
根据查询结果，数据库中共有 275 位艺术家。
```

### 4. 数据可视化

支持将查询结果可视化：

```python
# 生成柱状图
result = system.query("统计每个流派的歌曲数量", visualize=True)
# 图表自动保存到 charts/ 目录
```

### 5. 多轮对话支持

通过 `thread_id` 保持对话上下文：

```python
# 第一轮
result1 = system.query("列出所有艺术家", thread_id="session_1")

# 第二轮（会记住上下文）
result2 = system.query("他们中有多少个？", thread_id="session_1")
```

## 代码结构

### 主要文件

- **sql_qa_system.py**: SQL 问答系统主文件
- **test_sql_qa.py**: 测试脚本
- **data/Chinook.db**: SQLite 数据库文件
- **charts/**: 生成的图表输出目录

### 核心类

```python
class Config:
    """系统配置"""
    DEEPSEEK_API_KEY = "..."
    DB_PATH = r"F:\CODE\langChain-demo\data\Chinook.db"
    CHART_OUTPUT_DIR = r"F:\CODE\langChain-demo\charts"

class DataVisualizer:
    """数据可视化工具类"""
    - plot_bar_chart()      # 柱状图
    - plot_line_chart()     # 折线图
    - plot_pie_chart()      # 饼图

class SQLQASystem:
    """SQL 问答系统主类"""
    - query()               # 执行查询
    - get_schema()          # 获取数据库 schema
    - list_tables()         # 列出所有表
    - interactive_mode()    # 交互式问答模式
```

## 示例查询

### 基本查询

```python
system = SQLQASystem()

# 列出所有艺术家
system.query("列出所有艺术家")

# 统计数量
system.query("统计有多少个艺术家")
```

### 聚合查询

```python
# 统计每个流派的歌曲数量
system.query("统计每个流派的歌曲数量")

# 找出销售额最高的前5位艺术家
system.query("列出销售额最高的前5位艺术家")
```

### 连接查询

```python
# 列出客户及其支持员工
system.query("列出所有客户及其支持员工")

# 查询某个客户的订单历史
system.query("查询客户 'Luís Gonçalves' 的订单历史")
```

### 复杂查询

```python
# 统计每个月的订单数量
system.query("统计每个月的订单数量")

# 分析不同国家的客户分布
system.query("分析不同国家的客户分布")
```

## 配置说明

### API 配置

在 `sql_qa_system.py` 中配置 DeepSeek API：

```python
class Config:
    DEEPSEEK_API_KEY = "sk-1fa135c530674ec79d16dae5de75fdb5"
    DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
    DEEPSEEK_MODEL = "deepseek-chat"
```

### 数据库配置

```python
class Config:
    DB_PATH = r"F:\CODE\langChain-demo\data\Chinook.db"
    DB_URI = f"sqlite:///{DB_PATH}"
```

### 可视化配置

```python
class Config:
    CHART_OUTPUT_DIR = r"F:\CODE\langChain-demo\charts"
```

## 调试与验证

### 验证数据库连接

```python
from langchain_community.utilities import SQLDatabase

db = SQLDatabase.from_uri("sqlite:///F:\\CODE\\langChain-demo\\data\\Chinook.db")
print("数据库表:", db.get_usable_table_names())
```

### 验证 SQL 代理

```python
from sql_qa_system import SQLQASystem

system = SQLQASystem()
result = system.query("统计有多少个艺术家")

if result.get("success"):
    print("查询成功:", result["answer"])
else:
    print("查询失败:", result["answer"])
```

### 查看数据库 Schema

```python
system = SQLQASystem()
print(system.get_schema())
```

## 常见问题

### 1. 数据库连接失败

**问题**: 无法连接到数据库

**解决方案**:
```powershell
# 验证数据库文件存在
dir F:\CODE\langChain-demo\data\Chinook.db

# 检查文件权限
# 确保文件没有被其他程序锁定
```

### 2. SQL 生成错误

**问题**: 生成的 SQL 不正确

**解决方案**:
- 检查数据库 schema 是否正确加载
- 使用更明确的问题描述
- 增加 verbose=True 查看详细执行过程

### 3. 查询结果为空

**问题**: 查询返回空结果

**解决方案**:
- 检查数据库中是否有数据
- 验证表名和字段名（注意大小写）
- 检查查询条件是否合理

### 4. 可视化失败

**问题**: 图表生成失败

**解决方案**:
- 检查 charts 目录是否有写权限
- 确保查询结果包含数值数据
- 验证数据格式是否正确

### 5. 多轮对话上下文丢失

**问题**: 无法记住之前的对话

**解决方案**:
- 确保使用相同的 `thread_id`
- 检查 MemorySaver 是否正确初始化
- 验证代理配置中是否包含 memory 参数

## 扩展建议

### 1. 支持其他数据库

```python
# MySQL
db = SQLDatabase.from_uri("mysql+pymysql://user:password@localhost/dbname")

# PostgreSQL
db = SQLDatabase.from_uri("postgresql://user:password@localhost/dbname")
```

### 2. 添加自定义工具

```python
from langchain_core.tools import tool

@tool
def get_total_sales():
    """获取总销售额"""
    # 自定义业务逻辑
    return "总销售额: $100,000"

# 在创建代理时添加自定义工具
agent_executor = create_sql_agent(
    llm=llm,
    toolkit=toolkit,
    extra_tools=[get_total_sales]
)
```

### 3. 导出查询结果

```python
import pandas as pd

# 导出为 CSV
df = pd.DataFrame(result["result"])
df.to_csv("output.csv", index=False)

# 导出为 Excel
df.to_excel("output.xlsx", index=False)
```

### 4. 添加查询历史记录

```python
class QueryHistory:
    def __init__(self):
        self.history = []
    
    def add(self, question, result):
        self.history.append({
            "question": question,
            "answer": result["answer"],
            "timestamp": pd.Timestamp.now()
        })
```

## 性能优化

### 1. 缓存查询结果

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_query(question: str):
    return system.query(question)
```

### 2. 批量查询

```python
questions = [
    "统计有多少个艺术家",
    "统计有多少个客户",
    "统计有多少个音轨"
]

for q in questions:
    system.query(q)
```

### 3. 异步查询

```python
async def async_query(question: str):
    return await system.agent_executor.ainvoke(
        {"input": question},
        config={"configurable": {"thread_id": "async"}}
    )
```

## 参考资料

- [LangChain SQL 文档](https://python.langchain.com/docs/use_cases/sql/)
- [Chinook 数据库](https://github.com/lerocha/chinook-database)
- [SQLAlchemy 文档](https://docs.sqlalchemy.org/)
- [Pandas 文档](https://pandas.pydata.org/docs/)
- [Plotly 文档](https://plotly.com/python/)

## 总结

SQL 数据问答系统是一个功能完整的数据库查询工具，支持：

- ✓ 自然语言转 SQL
- ✓ 自动 SQL 生成和执行
- ✓ 结果自然语言解释
- ✓ 数据可视化
- ✓ 多轮对话支持
- ✓ 交互式问答模式

该系统与现有的 RAG 代理系统形成互补，共同构成一个完整的智能问答平台。