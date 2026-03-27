"""
数据库连接管理器
支持 SQLite 和 MySQL 数据库
"""

from typing import Optional, Dict, Any
from langchain_community.utilities import SQLDatabase


class DatabaseManager:
    """数据库连接管理器"""
    
    def __init__(self):
        self._connections: Dict[str, SQLDatabase] = {}
        self._default_sqlite_path = "sqlite:///data/Chinook.db"
    
    def get_connection(
        self, 
        db_type: str = "sqlite",
        **kwargs
    ) -> SQLDatabase:
        """
        获取数据库连接
        
        Args:
            db_type: 数据库类型 (sqlite/mysql)
            kwargs: 连接参数
                - SQLite: db_uri (可选)
                - MySQL: host, port, user, password, database
        
        Returns:
            SQLDatabase 实例
        """
        # 生成缓存键
        cache_key = self._generate_cache_key(db_type, **kwargs)
        
        # 如果连接已存在，直接返回
        if cache_key in self._connections:
            return self._connections[cache_key]
        
        # 创建新连接
        if db_type == "sqlite":
            db_uri = kwargs.get("db_uri", self._default_sqlite_path)
        elif db_type == "mysql":
            db_uri = self._build_mysql_uri(**kwargs)
        else:
            raise ValueError(f"不支持的数据库类型: {db_type}")
        
        # 创建连接
        connection = SQLDatabase.from_uri(db_uri)
        self._connections[cache_key] = connection
        
        return connection
    
    def _generate_cache_key(self, db_type: str, **kwargs) -> str:
        """生成缓存键"""
        key_parts = [db_type]
        for k in sorted(kwargs.keys()):
            key_parts.append(f"{k}={kwargs[k]}")
        return "|".join(key_parts)
    
    def _build_mysql_uri(self, **kwargs) -> str:
        """构建 MySQL 连接 URI"""
        host = kwargs.get("host", "localhost")
        port = kwargs.get("port", 3306)
        user = kwargs.get("user", "root")
        password = kwargs.get("password", "")
        database = kwargs.get("database", "chinook")
        
        return (
            f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
            f"?charset=utf8mb4"
        )
    
    def get_tables(self, db_type: str = "sqlite", **kwargs) -> list:
        """
        获取所有表名
        
        Args:
            db_type: 数据库类型
            **kwargs: 连接参数
        
        Returns:
            表名列表
        """
        connection = self.get_connection(db_type, **kwargs)
        return connection.get_usable_table_names()
    
    def get_schema(self, db_type: str = "sqlite", **kwargs) -> str:
        """
        获取数据库 schema
        
        Args:
            db_type: 数据库类型
            **kwargs: 连接参数
        
        Returns:
            Schema 字符串
        """
        connection = self.get_connection(db_type, **kwargs)
        return connection.get_table_info()
    
    def get_table_info(self, table_name: str, db_type: str = "sqlite", **kwargs) -> str:
        """
        获取指定表的信息
        
        Args:
            table_name: 表名
            db_type: 数据库类型
            **kwargs: 连接参数
        
        Returns:
            表信息字符串
        """
        connection = self.get_connection(db_type, **kwargs)
        return connection.get_table_info(table_names=[table_name])
    
    def test_connection(self, db_type: str = "sqlite", **kwargs) -> bool:
        """
        测试数据库连接
        
        Args:
            db_type: 数据库类型
            **kwargs: 连接参数
        
        Returns:
            连接是否成功
        """
        try:
            connection = self.get_connection(db_type, **kwargs)
            # 尝试执行一个简单查询
            connection.run("SELECT 1")
            return True
        except Exception as e:
            print(f"数据库连接测试失败: {e}")
            return False
    
    def disconnect(self, db_type: str = None):
        """
        断开连接
        
        Args:
            db_type: 数据库类型，如果为 None 则断开所有连接
        """
        if db_type:
            # 断开指定类型的所有连接
            keys_to_remove = [
                key for key in self._connections.keys() 
                if key.startswith(f"{db_type}|")
            ]
            for key in keys_to_remove:
                del self._connections[key]
        else:
            # 断开所有连接
            self._connections.clear()


# 全局数据库管理器实例
db_manager = DatabaseManager()