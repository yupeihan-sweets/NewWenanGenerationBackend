"""
配置类 API 路由
包括：快速操作、Banner、场景、分类、菜单、系统配置
使用 Redis 缓存
"""
from fastapi import APIRouter, HTTPException, status
from app.models.schemas import (
    QuickActionsResponse,
    BannerResponse,
    ScenariosResponse,
    CategoriesResponse,
    MenuResponse,
    SystemConfigResponse
)
from app.database import db
from app.redis_client import redis_client
from loguru import logger

router = APIRouter(prefix="/api", tags=["配置"])


@router.get("/quick-actions", response_model=QuickActionsResponse)
async def get_quick_actions():
    """获取快速操作按钮配置"""
    try:
        # 先查 Redis 缓存
        cached = await redis_client.get_json("config:quick_actions")
        if cached:
            return QuickActionsResponse(data={"actions": cached})
        
        # 查数据库
        config = await db.fetchrow(
            "SELECT value FROM configs WHERE key = $1",
            "quick_actions"
        )
        
        if not config:
            # 返回空数组
            return QuickActionsResponse(data={"actions": []})
        
        actions = config["value"]
        
        # 写入 Redis（TTL = 24小时）
        await redis_client.set_json("config:quick_actions", actions, ex=86400)
        
        return QuickActionsResponse(data={"actions": actions})
    except Exception as e:
        logger.error(f"获取快速操作配置失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取快速操作配置失败"
        )


@router.get("/home/banner", response_model=BannerResponse)
async def get_banner():
    """获取首页 Banner 配置"""
    try:
        # 先查 Redis 缓存
        cached = await redis_client.get_json("config:home_banner")
        if cached:
            return BannerResponse(data=cached)
        
        # 查数据库
        config = await db.fetchrow(
            "SELECT value FROM configs WHERE key = $1",
            "home_banner"
        )
        
        if not config:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Banner 配置不存在"
            )
        
        banner = config["value"]
        
        # 写入 Redis（TTL = 24小时）
        await redis_client.set_json("config:home_banner", banner, ex=86400)
        
        return BannerResponse(data=banner)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取 Banner 配置失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取 Banner 配置失败"
        )


@router.get("/scenarios", response_model=ScenariosResponse)
async def get_scenarios():
    """获取场景列表"""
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


@router.get("/templates/categories", response_model=CategoriesResponse)
async def get_categories():
    """获取模板分类列表"""
    try:
        # 先查 Redis 缓存
        cached = await redis_client.get_json("config:categories")
        if cached:
            return CategoriesResponse(data={"categories": cached})
        
        # 查数据库
        categories = await db.fetch("""
            SELECT name
            FROM categories
            ORDER BY sort_order ASC
        """)
        
        categories_list = [row["name"] for row in categories]
        
        # 写入 Redis（TTL = 24小时）
        await redis_client.set_json("config:categories", categories_list, ex=86400)
        
        return CategoriesResponse(data={"categories": categories_list})
    except Exception as e:
        logger.error(f"获取分类列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取分类列表失败"
        )


@router.get("/user/menu", response_model=MenuResponse)
async def get_menu():
    """获取个人中心菜单配置"""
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


@router.get("/config", response_model=SystemConfigResponse)
async def get_system_config():
    """获取应用全局配置"""
    try:
        # 先查 Redis 缓存
        cached = await redis_client.get_json("config:system")
        if cached:
            return SystemConfigResponse(data=cached)
        
        # 查数据库
        configs = await db.fetch("""
            SELECT key, value
            FROM system_configs
        """)
        
        config_dict = {row["key"]: row["value"] for row in configs}
        
        # 写入 Redis（TTL = 24小时）
        await redis_client.set_json("config:system", config_dict, ex=86400)
        
        return SystemConfigResponse(data=config_dict)
    except Exception as e:
        logger.error(f"获取系统配置失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取系统配置失败"
        )

