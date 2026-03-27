"""
数据库 API 路由
处理数据库相关操作
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from backend.services.qa_service import qa_service
from backend.middleware.auth import get_current_user


router = APIRouter(prefix="/api/db", tags=["数据库"])


class SchemaRequest(BaseModel):
    """Schema 请求模型"""
    db_type: str = "sqlite"
    db_config: Optional[Dict[str, Any]] = None


class TablesRequest(BaseModel):
    """表列表请求模型"""
    db_type: str = "sqlite"
    db_config: Optional[Dict[str, Any]] = None


class ConnectionRequest(BaseModel):
    """连接测试请求模型"""
    db_type: str = "sqlite"
    db_config: Optional[Dict[str, Any]] = None


@router.post("/schema")
async def get_schema(
    request: SchemaRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    获取数据库 schema
    
    Args:
        request: Schema 请求
        current_user: 当前用户信息
    
    Returns:
        Schema 字符串
    """
    try:
        schema = qa_service.get_schema(
            db_type=request.db_type,
            db_config=request.db_config
        )
        return {"schema": schema}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"获取 schema 失败: {str(e)}"
        )


@router.post("/tables")
async def get_tables(
    request: TablesRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    获取所有表名
    
    Args:
        request: 表列表请求
        current_user: 当前用户信息
    
    Returns:
        表名列表
    """
    try:
        tables = qa_service.get_tables(
            db_type=request.db_type,
            db_config=request.db_config
        )
        return {"tables": tables}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"获取表列表失败: {str(e)}"
        )


@router.post("/connect")
async def test_connection(
    request: ConnectionRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    测试数据库连接
    
    Args:
        request: 连接测试请求
        current_user: 当前用户信息
    
    Returns:
        连接测试结果
    """
    try:
        success = qa_service.test_connection(
            db_type=request.db_type,
            db_config=request.db_config
        )
        return {
            "success": success,
            "message": "连接成功" if success else "连接失败"
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"连接失败: {str(e)}"
        }