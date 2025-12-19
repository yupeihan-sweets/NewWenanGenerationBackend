"""
认证 API 路由
包括：登录、退出
集成 Supabase Auth
"""
from fastapi import APIRouter, HTTPException, status
from app.models.schemas import BaseResponse
from app.dependencies import get_current_user_id
from loguru import logger

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/logout", response_model=BaseResponse)
async def logout(user_id: str = get_current_user_id):
    """用户退出登录"""
    try:
        # 清除 Redis 中的用户缓存
        from app.redis_client import redis_client
        cache_key = f"user:{user_id}"
        await redis_client.delete(cache_key)
        
        return BaseResponse(
            success=True,
            message="退出登录成功"
        )
    except Exception as e:
        logger.error(f"退出登录失败: {e}")
        # 即使清除缓存失败，也返回成功（因为 JWT 在客户端）
        return BaseResponse(
            success=True,
            message="退出登录成功"
        )


# 注意：登录功能由 Supabase Auth 在前端处理
# 后端只需要验证 JWT token（通过 get_current_user_id 依赖）
# 如果需要额外的登录接口，可以在这里添加

