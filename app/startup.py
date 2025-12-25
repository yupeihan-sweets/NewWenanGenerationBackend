"""
启动时初始化模块
在应用启动时批量加载配置数据到 Redis
"""
from app.database import db
from app.redis_client import redis_client
from loguru import logger


async def load_configs_to_redis():
    """批量加载配置数据到 Redis"""
    if not redis_client.is_connected():
        logger.warning("⚠️ Redis 未连接，跳过配置数据加载")
        return
    
    # 检查数据库是否连接
    try:
        await db.fetchval("SELECT 1")
    except Exception:
        logger.warning("⚠️ 数据库未连接，跳过配置数据加载")
        return
    
    logger.info("🔄 开始加载配置数据到 Redis...")
    
    # 配置类数据列表
    configs = [
        'quick_actions',
        'home_banner',
        'scenarios',
        'categories',
        'menu',
        'system'
    ]
    
    # 选项类数据列表
    options = [
        'moments_moods',
        'video_styles',
        'video_durations',
        'xiaohongshu_audiences'
    ]
    
    loaded_count = 0
    failed_count = 0
    
    # 加载配置数据
    for key in configs:
        try:
            config = await db.fetchrow(
                "SELECT value FROM configs WHERE key = $1",
                key
            )
            
            if config:
                # 存储到 Redis，TTL = 24小时 (86400秒)
                success = await redis_client.set_json(
                    f"config:{key}",
                    config['value'],
                    ex=86400
                )
                if success:
                    loaded_count += 1
                    logger.debug(f"✅ 已加载配置: config:{key}")
                else:
                    failed_count += 1
                    logger.warning(f"⚠️ 配置加载失败: config:{key}")
            else:
                logger.debug(f"ℹ️ 配置不存在: {key}")
        except Exception as e:
            failed_count += 1
            logger.error(f"❌ 加载配置失败 ({key}): {e}")
    
    # 加载选项数据
    for option_type in options:
        try:
            option = await db.fetchrow(
                "SELECT value FROM option_configs WHERE type = $1",
                option_type
            )
            
            if option:
                # 存储到 Redis，TTL = 24小时
                success = await redis_client.set_json(
                    f"options:{option_type}",
                    option['value'],
                    ex=86400
                )
                if success:
                    loaded_count += 1
                    logger.debug(f"✅ 已加载选项: options:{option_type}")
                else:
                    failed_count += 1
                    logger.warning(f"⚠️ 选项加载失败: options:{option_type}")
            else:
                logger.debug(f"ℹ️ 选项不存在: {option_type}")
        except Exception as e:
            failed_count += 1
            logger.error(f"❌ 加载选项失败 ({option_type}): {e}")
    
    # 加载场景列表
    try:
        scenarios = await db.fetch(
            """
            SELECT id, title, icon, description, generator_path, sort_order
            FROM scenarios
            ORDER BY sort_order ASC
            """
        )
        
        if scenarios:
            scenarios_list = [
                {
                    "title": row.get("title"),
                    "icon": row.get("icon"),
                    "desc": row.get("description"),  # 使用原始字段名
                    "generatorPath": row.get("generator_path")  # 使用原始字段名
                }
                for row in scenarios
            ]
            
            success = await redis_client.set_json(
                "config:scenarios",
                scenarios_list,
                ex=86400
            )
            if success:
                loaded_count += 1
                logger.debug(f"✅ 已加载场景列表: config:scenarios")
            else:
                failed_count += 1
                logger.warning(f"⚠️ 场景列表加载失败")
    except Exception as e:
        failed_count += 1
        logger.error(f"❌ 加载场景列表失败: {e}")
    
    # 加载分类列表
    try:
        categories = await db.fetch(
            """
            SELECT name
            FROM categories
            ORDER BY sort_order ASC
            """
        )
        
        if categories:
            categories_list = [row["name"] for row in categories]
            
            success = await redis_client.set_json(
                "config:categories",
                categories_list,
                ex=86400
            )
            if success:
                loaded_count += 1
                logger.debug(f"✅ 已加载分类列表: config:categories")
            else:
                failed_count += 1
                logger.warning(f"⚠️ 分类列表加载失败")
    except Exception as e:
        failed_count += 1
        logger.error(f"❌ 加载分类列表失败: {e}")
    
    # 加载菜单配置
    try:
        menu_items = await db.fetch(
            """
            SELECT icon, label, value, route, sort_order
            FROM menu_configs
            ORDER BY sort_order ASC
            """
        )
        
        if menu_items:
            menu_list = [
                {
                    "icon": row["icon"],
                    "label": row["label"],
                    "value": row["value"],
                    "route": row["route"]
                }
                for row in menu_items
            ]
            
            success = await redis_client.set_json(
                "config:menu",
                menu_list,
                ex=86400
            )
            if success:
                loaded_count += 1
                logger.debug(f"✅ 已加载菜单配置: config:menu")
            else:
                failed_count += 1
                logger.warning(f"⚠️ 菜单配置加载失败")
    except Exception as e:
        failed_count += 1
        logger.error(f"❌ 加载菜单配置失败: {e}")
    
    logger.info(f"✅ 配置数据加载完成: 成功 {loaded_count} 个，失败 {failed_count} 个")

