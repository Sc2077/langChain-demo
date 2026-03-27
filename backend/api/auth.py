"""
认证 API 路由
处理用户登录和认证状态查询
"""

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from typing import Optional

from backend.services.auth_service import auth_service
from backend.middleware.auth import get_current_user


router = APIRouter(prefix="/api/auth", tags=["认证"])


class LoginRequest(BaseModel):
    """登录请求模型"""
    username: str
    password: str


class LoginResponse(BaseModel):
    """登录响应模型"""
    access_token: str
    token_type: str = "bearer"
    username: str
    role: str


class StatusResponse(BaseModel):
    """状态响应模型"""
    logged_in: bool
    username: Optional[str] = None
    role: Optional[str] = None


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """
    用户登录
    
    Args:
        request: 登录请求
    
    Returns:
        登录响应，包含 access_token
    
    Raises:
        HTTPException: 如果登录失败
    """
    result = auth_service.login(request.username, request.password)
    
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return result


@router.get("/status", response_model=StatusResponse)
async def get_status(current_user: dict = Depends(get_current_user)):
    """
    获取登录状态
    
    Args:
        current_user: 当前用户信息
    
    Returns:
        登录状态
    """
    return StatusResponse(
        logged_in=True,
        username=current_user["username"],
        role=current_user["role"]
    )


@router.post("/logout")
async def logout(current_user: dict = Depends(get_current_user)):
    """
    用户登出
    
    Args:
        current_user: 当前用户信息
    
    Returns:
        成功消息
    """
    # 实际上客户端应该删除 token
    # 这里只是确认登出
    return {"message": "登出成功"}