"""
依赖注入模块
提供 FastAPI 依赖函数，用于认证和获取当前用户
"""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.auth import supabase_auth
from app.database import db
from loguru import logger

# HTTP Bearer Token 安全方案
security = HTTPBearer()


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> str:
    """
    获取当前用户 ID 的依赖函数
    
    验证 JWT token 并返回用户 ID
    
    Args:
        credentials: HTTP Bearer Token 凭证
        
    Returns:
        用户 ID (UUID)
        
    Raises:
        HTTPException: 如果 token 无效或用户不存在
    """
    token = credentials.credentials
    
    # 验证 token 并获取用户 ID
    user_id = supabase_auth.get_user_id(token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 验证用户是否存在于数据库中
    user = await db.fetchrow(
        "SELECT id FROM users WHERE id = $1",
        user_id
    )
    
    if not user:
        logger.warning(f"用户不存在: {user_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    
    return user_id


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        HTTPBearer(auto_error=False)
    )
) -> Optional[str]:
    """
    可选的获取当前用户 ID 的依赖函数
    
    如果提供了有效的 token，返回用户 ID；否则返回 None
    用于不需要强制认证的接口
    
    Args:
        credentials: HTTP Bearer Token 凭证（可选）
        
    Returns:
        用户 ID (UUID) 或 None
    """
    if not credentials:
        return None
    
    token = credentials.credentials
    user_id = supabase_auth.get_user_id(token)
    
    if not user_id:
        return None
    
    # 验证用户是否存在
    user = await db.fetchrow(
        "SELECT id FROM users WHERE id = $1",
        user_id
    )
    
    return user_id if user else None

