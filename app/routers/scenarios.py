"""
场景 API 路由
场景列表（使用 Redis 缓存）
"""
from fastapi import APIRouter, HTTPException, status
from app.models.schemas import ScenariosResponse
from app.database import db
from app.redis_client import redis_client
from loguru import logger

router = APIRouter(prefix="/api", tags=["场景"])


@router.get("/scenarios", response_model=ScenariosResponse)
async def get_scenarios():
    """获取所有可用的创作场景"""
    try:
        # 先查 Redis 缓存
        cached = await redis_client.get_json("config:scenarios")
        if cached:
            return ScenariosResponse(data={"scenarios": cached})
        
        # 查数据库
        scenarios = await db.fetch("""
            SELECT 
                title,
                icon,
                description as desc,
                generator_path as generatorPath
            FROM scenarios
            ORDER BY sort_order ASC
        """)
        
        scenarios_list = [
            {
                "title": row["title"],
                "icon": row["icon"],
                "desc": row["desc"],
                "generatorPath": row["generatorpath"]
            }
            for row in scenarios
        ]
        
        # 写入 Redis（TTL = 24小时）
        await redis_client.set_json("config:scenarios", scenarios_list, ex=86400)
        
        return ScenariosResponse(data={"scenarios": scenarios_list})
    except Exception as e:
        logger.error(f"获取场景列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取场景列表失败"
        )

