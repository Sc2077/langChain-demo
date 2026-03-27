"""
认证中间件
用于验证 JWT Token
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional

from backend.services.auth_service import auth_service


security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:
    """
    获取当前用户（依赖注入）
    
    Args:
        credentials: HTTP 认证凭据
    
    Returns:
        用户信息字典
    
    Raises:
        HTTPException: 如果 Token 无效
    """
    token = credentials.credentials
    user = auth_service.get_current_user(token)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭据",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


async def get_current_username(
    current_user: dict = Depends(get_current_user)
) -> str:
    """
    获取当前用户名（依赖注入）
    
    Args:
        current_user: 当前用户信息
    
    Returns:
        用户名
    """
    return current_user["username"]


async def optional_auth(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        HTTPBearer(auto_error=False)
    )
) -> Optional[dict]:
    """
    可选认证（允许匿名访问）
    
    Args:
        credentials: HTTP 认证凭据（可选）
    
    Returns:
        用户信息字典，如果未提供 Token 则返回 None
    """
    if credentials is None:
        return None
    
    token = credentials.credentials
    return auth_service.get_current_user(token)