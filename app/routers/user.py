"""
用户相关 API 路由
包括：用户信息、统计数据、菜单配置
使用 Redis 缓存
"""
from fastapi import APIRouter, HTTPException, status
from app.models.schemas import UserProfileResponse, UserStatsResponse, MenuResponse
from app.dependencies import get_current_user_id
from app.database import db
from app.redis_client import redis_client
from app.utils.time_utils import format_relative_time
from loguru import logger

router = APIRouter(prefix="/api/user", tags=["用户"])


@router.get("/profile", response_model=UserProfileResponse)
async def get_user_profile(user_id: str = get_current_user_id):
    """获取当前登录用户的基本信息"""
    try:
        cache_key = f"user:{user_id}"
        
        # 先查 Redis 缓存
        cached = await redis_client.hgetall(cache_key)
        if cached and len(cached) > 0:
            return UserProfileResponse(
                data={
                    "id": user_id,
                    "nickname": cached.get("nickname", ""),
                    "avatar": cached.get("avatar") or None,
                    "avatarEmoji": cached.get("avatar_emoji") or None
                }
            )
        
        # 查数据库
        user = await db.fetchrow("""
            SELECT id, nickname, avatar, avatar_emoji
            FROM users
            WHERE id = $1
        """, user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        user_data = {
            "id": str(user["id"]),
            "nickname": user["nickname"],
            "avatar": user["avatar"],
            "avatarEmoji": user["avatar_emoji"]
        }
        
        # 写入 Redis（TTL = 1小时）
        await redis_client.hset(cache_key, {
            "nickname": user["nickname"],
            "avatar": user["avatar"] or "",
            "avatar_emoji": user["avatar_emoji"] or ""
        })
        await redis_client.expire(cache_key, 3600)
        
        return UserProfileResponse(data=user_data)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取用户信息失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取用户信息失败"
        )


@router.get("/stats", response_model=UserStatsResponse)
async def get_user_stats(user_id: str = get_current_user_id):
    """获取用户的统计数据"""
    try:
        cache_key = f"user:{user_id}"
        
        # 先查 Redis 缓存
        cached = await redis_client.hgetall(cache_key)
        if cached and "generate_count" in cached and "favorite_count" in cached:
            return UserStatsResponse(
                data={
                    "generateCount": int(cached.get("generate_count", 0)),
                    "favoriteCount": int(cached.get("favorite_count", 0)),
                    "plan": cached.get("plan", "FREE")
                }
            )
        
        # 查数据库
        user = await db.fetchrow("""
            SELECT generate_count, favorite_count, plan
            FROM users
            WHERE id = $1
        """, user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        stats_data = {
            "generateCount": user["generate_count"],
            "favoriteCount": user["favorite_count"],
            "plan": user["plan"]
        }
        
        # 写入 Redis（TTL = 1小时）
        await redis_client.hset(cache_key, {
            "generate_count": str(user["generate_count"]),
            "favorite_count": str(user["favorite_count"]),
            "plan": user["plan"]
        })
        await redis_client.expire(cache_key, 3600)
        
        return UserStatsResponse(data=stats_data)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取用户统计失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取用户统计失败"
        )


@router.get("/menu", response_model=MenuResponse)
async def get_user_menu():
    """获取个人中心菜单项配置（复用配置路由的逻辑）"""
    try:
        # 先查 Redis 缓存
        cached = await redis_client.get_json("config:menu")
        if cached:
            return MenuResponse(data={"menuItems": cached})
        
        # 查数据库
        menu_items = await db.fetch("""
            SELECT 
                icon,
                label,
                value,
                route,
                sort_order
            FROM menu_configs
            ORDER BY sort_order ASC
        """)
        
        menu_list = [
            {
                "icon": row["icon"],
                "label": row["label"],
                "value": row["value"],
                "route": row["route"]
            }
            for row in menu_items
        ]
        
        # 写入 Redis（TTL = 24小时）
        await redis_client.set_json("config:menu", menu_list, ex=86400)
        
        return MenuResponse(data={"menuItems": menu_list})
    except Exception as e:
        logger.error(f"获取菜单配置失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取菜单配置失败"
        )

