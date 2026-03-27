"""
查询 API 路由
处理自然语言查询
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, Dict, Any

from backend.services.qa_service import qa_service
from backend.middleware.auth import get_current_user


router = APIRouter(prefix="/api/query", tags=["查询"])


class NaturalQueryRequest(BaseModel):
    """自然语言查询请求模型"""
    question: str
    thread_id: Optional[str] = "default"
    db_type: str = "sqlite"
    db_config: Optional[Dict[str, Any]] = None
    visualize: bool = False


class QueryResponse(BaseModel):
    """查询响应模型"""
    answer: str
    sql: Optional[str] = None
    result: Optional[list] = None
    chart_url: Optional[str] = None
    success: bool


@router.post("/natural", response_model=QueryResponse)
async def natural_query(
    request: NaturalQueryRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    执行自然语言查询
    
    Args:
        request: 自然语言查询请求
        current_user: 当前用户信息
    
    Returns:
        查询结果
    """
    try:
        result = await qa_service.query(
            question=request.question,
            thread_id=request.thread_id,
            db_type=request.db_type,
            db_config=request.db_config,
            visualize=request.visualize
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"查询失败: {str(e)}"
        )


@router.get("/history")
async def get_history(
    limit: int = 50,
    current_user: dict = Depends(get_current_user)
):
    """
    获取查询历史（预留接口）
    
    Args:
        limit: 返回数量限制
        current_user: 当前用户信息
    
    Returns:
        查询历史列表
    """
    # TODO: 实现查询历史功能
    return {"history": []}