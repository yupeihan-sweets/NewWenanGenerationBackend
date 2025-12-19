"""
选项配置 API 路由
包括：心情、风格、时长、人群等选项
使用 Redis 缓存
"""
from fastapi import APIRouter, HTTPException, status
from app.models.schemas import MoodsResponse, OptionsResponse
from app.database import db
from app.redis_client import redis_client
from loguru import logger

router = APIRouter(prefix="/api/generate", tags=["选项配置"])


@router.get("/moments/moods", response_model=MoodsResponse)
async def get_moments_moods():
    """获取朋友圈生成器的心情选项"""
    try:
        # 先查 Redis 缓存
        cached = await redis_client.get_json("options:moments_moods")
        if cached:
            return MoodsResponse(data={"moods": cached})
        
        # 查数据库
        option = await db.fetchrow(
            "SELECT value FROM option_configs WHERE type = $1",
            "moments_moods"
        )
        
        if not option:
            # 返回空数组
            return MoodsResponse(data={"moods": []})
        
        moods = option["value"]
        
        # 写入 Redis（TTL = 24小时）
        await redis_client.set_json("options:moments_moods", moods, ex=86400)
        
        return MoodsResponse(data={"moods": moods})
    except Exception as e:
        logger.error(f"获取心情选项失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取心情选项失败"
        )


@router.get("/video/styles", response_model=OptionsResponse)
async def get_video_styles():
    """获取短视频生成器的风格选项"""
    try:
        # 先查 Redis 缓存
        cached = await redis_client.get_json("options:video_styles")
        if cached:
            return OptionsResponse(data={"styles": cached})
        
        # 查数据库
        option = await db.fetchrow(
            "SELECT value FROM option_configs WHERE type = $1",
            "video_styles"
        )
        
        if not option:
            return OptionsResponse(data={"styles": []})
        
        styles = option["value"]
        
        # 写入 Redis（TTL = 24小时）
        await redis_client.set_json("options:video_styles", styles, ex=86400)
        
        return OptionsResponse(data={"styles": styles})
    except Exception as e:
        logger.error(f"获取风格选项失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取风格选项失败"
        )


@router.get("/video/durations", response_model=OptionsResponse)
async def get_video_durations():
    """获取可选的视频时长"""
    try:
        # 先查 Redis 缓存
        cached = await redis_client.get_json("options:video_durations")
        if cached:
            return OptionsResponse(data={"durations": cached})
        
        # 查数据库
        option = await db.fetchrow(
            "SELECT value FROM option_configs WHERE type = $1",
            "video_durations"
        )
        
        if not option:
            return OptionsResponse(data={"durations": []})
        
        durations = option["value"]
        
        # 写入 Redis（TTL = 24小时）
        await redis_client.set_json("options:video_durations", durations, ex=86400)
        
        return OptionsResponse(data={"durations": durations})
    except Exception as e:
        logger.error(f"获取时长选项失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取时长选项失败"
        )


@router.get("/xiaohongshu/audiences", response_model=OptionsResponse)
async def get_xiaohongshu_audiences():
    """获取小红书生成器的目标人群选项"""
    try:
        # 先查 Redis 缓存
        cached = await redis_client.get_json("options:xiaohongshu_audiences")
        if cached:
            return OptionsResponse(data={"audiences": cached})
        
        # 查数据库
        option = await db.fetchrow(
            "SELECT value FROM option_configs WHERE type = $1",
            "xiaohongshu_audiences"
        )
        
        if not option:
            return OptionsResponse(data={"audiences": []})
        
        audiences = option["value"]
        
        # 写入 Redis（TTL = 24小时）
        await redis_client.set_json("options:xiaohongshu_audiences", audiences, ex=86400)
        
        return OptionsResponse(data={"audiences": audiences})
    except Exception as e:
        logger.error(f"获取人群选项失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取人群选项失败"
        )

