"""
SQL 数据问答系统
基于 LangChain 和 Chinook 音乐商店数据库的智能 SQL 查询系统
"""

import os
from typing import List, Optional
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
from plotly.graph_objects import Figure

from langchain_openai import ChatOpenAI
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit, create_sql_agent
from langchain_classic.agents.agent import AgentExecutor
from langgraph.checkpoint.memory import MemorySaver

# ========== 配置部分 ==========
class Config:
    """系统配置"""
    # DeepSeek API 配置（复用 test-1.py 的配置）
    DEEPSEEK_API_KEY = "sk-1fa135c530674ec79d16dae5de75fdb5"
    DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
    DEEPSEEK_MODEL = "deepseek-chat"
    
    # 数据库路径
    DB_PATH = r"F:\CODE\langChain-demo\data\Chinook.db"
    DB_URI = f"sqlite:///{DB_PATH}"
    
    # 图表输出路径
    CHART_OUTPUT_DIR = r"F:\CODE\langChain-demo\charts"
    
    # User-Agent
    USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

# ========== 数据库连接 ==========
def create_database_connection(db_uri: str) -> SQLDatabase:
    """
    创建数据库连接
    
    Args:
        db_uri: 数据库 URI
        
    Returns:
        SQLDatabase 实例
    """
    try:
        db = SQLDatabase.from_uri(db_uri)
        print(f"✓ 成功连接到数据库: {db_uri}")
        print(f"  包含 {len(db.get_usable_table_names())} 个表")
        return db
    except Exception as e:
        print(f"✗ 数据库连接失败: {e}")
        raise

# ========== LLM 初始化 ==========
def create_llm() -> ChatOpenAI:
    """
    初始化 LLM
    
    Returns:
        ChatOpenAI 实例
    """
    llm = ChatOpenAI(
        model=Config.DEEPSEEK_MODEL,
        temperature=0,  # 使用 0 确保 SQL 生成的确定性
        openai_api_key=Config.DEEPSEEK_API_KEY,
        base_url=Config.DEEPSEEK_BASE_URL
    )
    print(f"✓ LLM 初始化成功: {Config.DEEPSEEK_MODEL}")
    return llm

# ========== SQL 代理创建 ==========
def create_sql_agent_executor(
    db: SQLDatabase,
    llm: ChatOpenAI,
    verbose: bool = True
) -> AgentExecutor:
    """
    创建 SQL 代理执行器
    
    Args:
        db: SQLDatabase 实例
        llm: LLM 实例
        verbose: 是否显示详细输出
        
    Returns:
        AgentExecutor 实例
    """
    # 创建工具包
    toolkit = SQLDatabaseToolkit(db=db, llm=llm)
    
    # 创建记忆
    memory = MemorySaver()
    
    # 创建代理
    agent_executor = create_sql_agent(
        llm=llm,
        toolkit=toolkit,
        agent_type="openai-tools",
        verbose=verbose,
        handle_parsing_errors=True,
        memory=memory
    )
    
    print(f"✓ SQL 代理创建成功")
    print(f"  可用工具: {[tool.name for tool in toolkit.get_tools()]}")
    
    return agent_executor

# ========== 数据可视化 ==========
class DataVisualizer:
    """数据可视化工具类"""
    
    def __init__(self, output_dir: str = Config.CHART_OUTPUT_DIR):
        os.makedirs(output_dir, exist_ok=True)
        self.output_dir = output_dir
    
    def plot_bar_chart(
        self,
        data: pd.DataFrame,
        x_col: str,
        y_col: str,
        title: str,
        x_label: str = None,
        y_label: str = None,
        use_plotly: bool = True
    ) -> str:
        """
        绘制柱状图
        
        Args:
            data: 数据 DataFrame
            x_col: x 轴列名
            y_col: y 轴列名
            title: 图表标题
            x_label: x 轴标签
            y_label: y 轴标签
            use_plotly: 是否使用 Plotly（交互式），否则用 Matplotlib
            
        Returns:
            保存的图表文件路径
        """
        x_label = x_label or x_col
        y_label = y_label or y_col
        
        # 清理标题中的非法字符
        safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()
        
        if use_plotly:
            # 使用 Plotly 创建交互式图表
            fig = px.bar(
                data,
                x=x_col,
                y=y_col,
                title=title,
                labels={x_col: x_label, y_col: y_label}
            )
            # 保存为 HTML
            file_path = os.path.join(self.output_dir, f"{safe_title}.html")
            fig.write_html(file_path)
            print(f"✓ 图表已保存: {file_path}")
            return file_path
        else:
            # 使用 Matplotlib
            plt.figure(figsize=(10, 6))
            plt.bar(data[x_col], data[y_col])
            plt.title(title)
            plt.xlabel(x_label)
            plt.ylabel(y_label)
            plt.xticks(rotation=45)
            plt.tight_layout()
            file_path = os.path.join(self.output_dir, f"{safe_title}.png")
            plt.savefig(file_path)
            plt.close()
            print(f"✓ 图表已保存: {file_path}")
            return file_path
    
    def plot_line_chart(
        self,
        data: pd.DataFrame,
        x_col: str,
        y_col: str,
        title: str,
        x_label: str = None,
        y_label: str = None
    ) -> str:
        """绘制折线图"""
        x_label = x_label or x_col
        y_label = y_label or y_col
        
        # 清理标题中的非法字符
        safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()
        
        fig = px.line(
            data,
            x=x_col,
            y=y_col,
            title=title,
            labels={x_col: x_label, y_col: y_label}
        )
        file_path = os.path.join(self.output_dir, f"{safe_title}.html")
        fig.write_html(file_path)
        print(f"✓ 图表已保存: {file_path}")
        return file_path
    
    def plot_pie_chart(
        self,
        data: pd.DataFrame,
        names_col: str,
        values_col: str,
        title: str
    ) -> str:
        """绘制饼图"""
        # 清理标题中的非法字符
        safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()
        
        fig = px.pie(
            data,
            names=names_col,
            values=values_col,
            title=title
        )
        file_path = os.path.join(self.output_dir, f"{safe_title}.html")
        fig.write_html(file_path)
        print(f"✓ 图表已保存: {file_path}")
        return file_path

# ========== 主系统类 ==========
class SQLQASystem:
    """SQL 问答系统主类"""
    
    def __init__(self):
        """初始化系统"""
        print("=" * 60)
        print("初始化 SQL 问答系统")
        print("=" * 60)
        
        # 设置 User-Agent
        os.environ["USER_AGENT"] = Config.USER_AGENT
        
        # 初始化组件
        self.db = create_database_connection(Config.DB_URI)
        self.llm = create_llm()
        self.agent_executor = create_sql_agent_executor(self.db, self.llm)
        self.visualizer = DataVisualizer()
        
        print("=" * 60)
        print("系统初始化完成！")
        print("=" * 60)
    
    def query(
        self,
        question: str,
        thread_id: str = "1",
        visualize: bool = False
    ) -> dict:
        """
        执行查询
        
        Args:
            question: 自然语言问题
            thread_id: 会话 ID（用于多轮对话）
            visualize: 是否生成可视化图表
            
        Returns:
            包含答案、SQL 和结果的字典
        """
        print(f"\n{'=' * 60}")
        print(f"用户问题: {question}")
        print(f"{'=' * 60}\n")
        
        config = {"configurable": {"thread_id": thread_id}}
        
        try:
            # 执行代理查询
            result = self.agent_executor.invoke(
                {"input": question},
                config=config
            )
            
            answer = result["output"]
            
            # 提取 SQL 和结果（如果存在）
            sql_query = None
            query_result = None
            
            # 尝试从输出中提取结果
            # 方法 1: 尝试解析输出中的结果
            import re
            
            # 尝试查找表格或列表格式的结果
            # 这里我们简化处理，如果需要精确提取结果，可以使用更复杂的解析逻辑
            
            print(f"\n✓ 回答: {answer}")
            
            # 如果需要可视化，尝试手动执行 SQL
            if visualize:
                # 尝试从回答中提取 SQL 或手动生成
                # 这里我们使用一个简化的方法
                pass
            
            return {
                "answer": answer,
                "sql": sql_query,
                "result": query_result,
                "success": True
            }
            
        except Exception as e:
            print(f"✗ 查询失败: {e}")
            return {
                "answer": f"查询失败: {e}",
                "sql": None,
                "result": None,
                "success": False
            }
    
    def _auto_visualize(self, result: List[tuple], question: str):
        """
        自动选择合适的可视化方式
        
        Args:
            result: 查询结果
            question: 用户问题
        """
        if not result or len(result) == 0:
            return
        
        # 转换为 DataFrame
        columns = [f"col_{i}" for i in range(len(result[0]))]
        df = pd.DataFrame(result, columns=columns)
        
        # 根据数据类型自动选择图表
        if len(df) > 1 and len(df.columns) >= 2:
            # 尝试绘制柱状图
            try:
                title = question[:30] + "..." if len(question) > 30 else question
                self.visualizer.plot_bar_chart(
                    df,
                    x_col=columns[0],
                    y_col=columns[1],
                    title=title
                )
            except Exception as e:
                print(f"  可视化失败: {e}")
    
    def get_schema(self) -> str:
        """获取数据库 schema"""
        return self.db.get_table_info()
    
    def list_tables(self) -> List[str]:
        """列出所有表"""
        return self.db.get_usable_table_names()
    
    def interactive_mode(self):
        """交互式问答模式"""
        print("\n" + "=" * 60)
        print("进入交互式问答模式（输入 'quit' 退出）")
        print("=" * 60)
        
        thread_id = "1"
        
        while True:
            try:
                question = input("\n您的问题: ").strip()
                
                if question.lower() in ['quit', 'exit', 'q']:
                    print("退出交互模式")
                    break
                
                if not question:
                    continue
                
                self.query(question, thread_id=thread_id)
                
            except KeyboardInterrupt:
                print("\n退出交互模式")
                break
            except Exception as e:
                print(f"错误: {e}")

# ========== 主程序 ==========
if __name__ == "__main__":
    # 创建系统
    system = SQLQASystem()
    
    # 显示数据库信息
    print("\n数据库表:")
    for table in system.list_tables():
        print(f"  - {table}")
    
    # 示例查询
    print("\n" + "=" * 60)
    print("示例查询")
    print("=" * 60)
    
    examples = [
        "列出所有艺术家",
        "列出销售额最高的前5位艺术家",
        "统计每个流派的歌曲数量",
        "列出所有客户及其支持员工",
        "查询总销售额"
    ]
    
    for i, question in enumerate(examples, 1):
        print(f"\n示例 {i}: {question}")
        system.query(question, thread_id=f"example_{i}")
    
    # 进入交互模式
    system.interactive_mode()