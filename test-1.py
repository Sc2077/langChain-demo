import bs4
import os
from langchain_core.tools import create_retriever_tool
from langchain_chroma import Chroma
from langchain_community.document_loaders import WebBaseLoader
from langchain_openai import ChatOpenAI
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import TokenTextSplitter   # 改用 token 分割
from langgraph.checkpoint.memory import MemorySaver
from langchain.agents import create_agent

# 设置 User-Agent（如之前一样）
os.environ["USER_AGENT"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

memory = MemorySaver()

# DeepSeek 对话模型
llm = ChatOpenAI(
    model="deepseek-chat",
    temperature=0,
    openai_api_key="sk-1fa135c530674ec79d16dae5de75fdb5",
    base_url="https://api.deepseek.com/v1"
)

# 本地嵌入模型 all-minilm
embeddings = OllamaEmbeddings(
    model="all-minilm",
    base_url="http://localhost:11434"
)

# 加载网页（带请求头）
loader = WebBaseLoader(
    web_paths=("https://lilianweng.github.io/posts/2023-06-23-agent/",),
    bs_kwargs=dict(
        parse_only=bs4.SoupStrainer(
            class_=("post-content", "post-title", "post-header")
        )
    ),
    requests_kwargs={
        "headers": {
            "User-Agent": os.environ["USER_AGENT"]
        }
    }
)
docs = loader.load()
print(f"Loaded {len(docs)} documents")

if not docs or not docs[0].page_content:
    print("Document content is empty. Check loader or URL.")
    exit(1)

# 使用 token 分割器，适配 all-minilm 的 512 token 限制
text_splitter = TokenTextSplitter(chunk_size=200, chunk_overlap=20)
splits = text_splitter.split_documents(docs)
print(f"Number of splits: {len(splits)}")

if len(splits) == 0:
    print("No splits generated. Check splitter configuration.")
    exit(1)

# 可选：打印每个 chunk 的 token 数，验证不超过 512
# for i, doc in enumerate(splits):
#     tokens = text_splitter._tokenizer.encode(doc.page_content)
#     print(f"Chunk {i}: {len(tokens)} tokens")

# 构建向量库
vectorstore = Chroma.from_documents(documents=splits, embedding=embeddings)
retriever = vectorstore.as_retriever()

# 构建工具和代理
tool = create_retriever_tool(
    retriever,
    "blog_post_retriever",
    "Searches and returns excerpts from the Autonomous Agents blog post."
)
tools = [tool]

agent_executor = create_agent(llm, tools, checkpointer=memory)

# ... 之前的代码（加载、分割、创建 agent_executor）...

# 测试代理
config = {"configurable": {"thread_id": "1"}}
response = agent_executor.invoke(
    {"messages": [("user", "这篇文章讲了什么？")]},
    config=config
)
print(response["messages"][-1].content)

# 多轮对话示例（相同 thread_id 会保留记忆）
response2 = agent_executor.invoke(
    {"messages": [("user", "具体讲了哪几个方面？")]},
    config=config
)
print(response2["messages"][-1].content)