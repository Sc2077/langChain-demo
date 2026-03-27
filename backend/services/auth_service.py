"""
认证服务
处理用户登录、Token 生成和验证
"""

from datetime import datetime, timedelta
from typing import Optional, Dict
from jose import JWTError, jwt
from passlib.context import CryptContext


class AuthService:
    """认证服务"""
    
    def __init__(self):
        # 简化密码处理（生产环境应使用 bcrypt）
        # JWT 配置
        self.SECRET_KEY = "sql-qa-system-secret-key-2024"
        self.ALGORITHM = "HS256"
        self.ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24小时
        
        # 用户存储（生产环境应使用数据库）
        self.users: Dict[str, Dict[str, str]] = {
            "admin": {
                "username": "admin",
                "password": "admin123",
                "role": "admin"
            },
            "user": {
                "username": "user",
                "password": "user123",
                "role": "user"
            }
        }
    
    def get_password_hash(self, password: str) -> str:
        """生成密码哈希"""
        return self.pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """验证密码"""
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """
        验证用户
        
        Args:
            username: 用户名
            password: 密码
        
        Returns:
            用户信息字典，如果验证失败则返回 None
        """
        user = self.users.get(username)
        if not user:
            return None
        
        # 简化密码验证（生产环境应使用哈希比较）
        if user["password"] != password:
            return None
        
        return {
            "username": user["username"],
            "role": user["role"]
        }
    
    def create_access_token(self, data: Dict, expires_delta: Optional[timedelta] = None) -> str:
        """
        创建访问令牌
        
        Args:
            data: 要编码的数据
            expires_delta: 过期时间增量
        
        Returns:
            JWT Token
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({
            "exp": expire,
            "iat": datetime.utcnow()
        })
        
        encoded_jwt = jwt.encode(to_encode, self.SECRET_KEY, algorithm=self.ALGORITHM)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[Dict]:
        """
        验证令牌
        
        Args:
            token: JWT Token
        
        Returns:
            解码后的数据，如果验证失败则返回 None
        """
        try:
            payload = jwt.decode(token, self.SECRET_KEY, algorithms=[self.ALGORITHM])
            username: str = payload.get("sub")
            role: str = payload.get("role")
            
            if username is None:
                return None
            
            return {
                "username": username,
                "role": role
            }
        except JWTError:
            return None
    
    def login(self, username: str, password: str) -> Optional[Dict]:
        """
        用户登录
        
        Args:
            username: 用户名
            password: 密码
        
        Returns:
            包含 access_token 和用户信息的字典，如果登录失败则返回 None
        """
        user = self.authenticate_user(username, password)
        if not user:
            return None
        
        access_token = self.create_access_token(
            data={
                "sub": user["username"],
                "role": user["role"]
            }
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "username": user["username"],
            "role": user["role"]
        }
    
    def get_current_user(self, token: str) -> Optional[Dict]:
        """
        获取当前用户
        
        Args:
            token: JWT Token
        
        Returns:
            用户信息字典，如果验证失败则返回 None
        """
        return self.verify_token(token)


# 全局认证服务实例
auth_service = AuthService()