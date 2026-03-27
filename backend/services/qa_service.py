"""
问答服务
处理自然语言查询和 SQL 生成
"""

from typing import Dict, Any, Optional
import os

from langchain_openai import ChatOpenAI
from langchain_community.agent_toolkits import create_sql_agent
from langchain_classic.agents.agent import AgentExecutor

from backend.database.connection import db_manager


class QAService:
    """问答服务"""
    
    def __init__(self):
        self._llm = None
        self._config = {
            "deepseek_api_key": "sk-1fa135c530674ec79d16dae5de75fdb5",
            "deepseek_base_url": "https://api.deepseek.com/v1",
            "deepseek_model": "deepseek-chat"
        }
        
        # 设置 User-Agent
        os.environ["USER_AGENT"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    
    def _get_llm(self) -> ChatOpenAI:
        """获取 LLM 实例"""
        if self._llm is None:
            self._llm = ChatOpenAI(
                model=self._config["deepseek_model"],
                temperature=0,
                openai_api_key=self._config["deepseek_api_key"],
                base_url=self._config["deepseek_base_url"]
            )
        return self._llm
    
    async def query(
        self,
        question: str,
        thread_id: str = "default",
        db_type: str = "sqlite",
        db_config: Optional[Dict] = None,
        visualize: bool = False
    ) -> Dict[str, Any]:
        """
        执行自然语言查询
        
        Args:
            question: 用户问题
            thread_id: 会话 ID
            db_type: 数据库类型
            db_config: 数据库配置
            visualize: 是否生成可视化图表
        
        Returns:
            包含答案、SQL、结果等的字典
        """
        try:
            # 获取数据库连接
            db = db_manager.get_connection(
                db_type=db_type,
                **(db_config or {})
            )
            
            # 获取 LLM
            llm = self._get_llm()
            
            # 创建 SQL 代理
            agent_executor = create_sql_agent(
                llm=llm,
                db=db,
                agent_type="openai-tools",
                verbose=False,
                handle_parsing_errors=True,
                top_k=10,
                max_iterations=15
            )
            
            # 执行查询
            result = agent_executor.invoke(
                {"input": question},
                config={"configurable": {"thread_id": thread_id}}
            )
            
            # 提取结果
            answer = result["output"]
            sql_query = None
            query_result = None
            chart_url = None
            
            # 尝试从输出中提取 SQL 和结果
            # 这里使用简化的处理方式
            
            return {
                "answer": answer,
                "sql": sql_query,
                "result": query_result,
                "chart_url": chart_url,
                "success": True
            }
            
        except Exception as e:
            return {
                "answer": f"查询失败: {str(e)}",
                "sql": None,
                "result": None,
                "chart_url": None,
                "success": False
            }
    
    def get_schema(self, db_type: str = "sqlite", db_config: Optional[Dict] = None) -> str:
        """
        获取数据库 schema
        
        Args:
            db_type: 数据库类型
            db_config: 数据库配置
        
        Returns:
            Schema 字符串
        """
        return db_manager.get_schema(
            db_type=db_type,
            **(db_config or {})
        )
    
    def get_tables(self, db_type: str = "sqlite", db_config: Optional[Dict] = None) -> list:
        """
        获取所有表名
        
        Args:
            db_type: 数据库类型
            db_config: 数据库配置
        
        Returns:
            表名列表
        """
        return db_manager.get_tables(
            db_type=db_type,
            **(db_config or {})
        )
    
    def test_connection(self, db_type: str = "sqlite", db_config: Optional[Dict] = None) -> bool:
        """
        测试数据库连接
        
        Args:
            db_type: 数据库类型
            db_config: 数据库配置
        
        Returns:
            连接是否成功
        """
        return db_manager.test_connection(
            db_type=db_type,
            **(db_config or {})
        )


# 全局问答服务实例
qa_service = QAService()