"""
收藏相关 API 路由
包括：列表、详情、创建、删除
列表查询优化：不加载 TEXT 字段
"""
from fastapi import APIRouter, HTTPException, status, Query
from app.models.schemas import (
    FavoritesListResponse,
    FavoriteDetailResponse,
    CreateFavoriteRequest,
    CreateFavoriteResponse
)
from app.dependencies import get_current_user_id
from app.database import db
from app.utils.time_utils import format_relative_time
from uuid import uuid4
from loguru import logger

router = APIRouter(prefix="/api/favorites", tags=["收藏"])


@router.get("", response_model=FavoritesListResponse)
async def get_favorites(
    user_id: str = get_current_user_id,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100)
):
    """获取用户的所有收藏（列表，不包含文本内容）"""
    try:
        offset = (page - 1) * limit
        
        # 列表查询优化：不查询 TEXT 字段
        favorites = await db.fetch("""
            SELECT 
                id,
                color,
                border_color,
                created_at
            FROM favorites
            WHERE user_id = $1
            ORDER BY created_at DESC
            LIMIT $2 OFFSET $3
        """, user_id, limit, offset)
        
        favorites_list = [
            {
                "id": str(row["id"]),
                "date": format_relative_time(row["created_at"]),
                "color": row["color"],
                "borderColor": row["border_color"]
            }
            for row in favorites
        ]
        
        return FavoritesListResponse(data={"favorites": favorites_list})
    except Exception as e:
        logger.error(f"获取收藏列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取收藏列表失败"
        )


@router.get("/{favorite_id}", response_model=FavoriteDetailResponse)
async def get_favorite_detail(
    favorite_id: str,
    user_id: str = get_current_user_id
):
    """获取单个收藏的详细信息"""
    try:
        # 详情查询：查询所有字段，包括 TEXT
        favorite = await db.fetchrow("""
            SELECT 
                id,
                text,
                color,
                border_color,
                created_at
            FROM favorites
            WHERE id = $1 AND user_id = $2
        """, favorite_id, user_id)
        
        if not favorite:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="收藏不存在"
            )
        
        favorite_data = {
            "id": str(favorite["id"]),
            "text": favorite["text"],
            "date": format_relative_time(favorite["created_at"]),
            "color": favorite["color"],
            "borderColor": favorite["border_color"]
        }
        
        return FavoriteDetailResponse(data=favorite_data)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取收藏详情失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取收藏详情失败"
        )


@router.post("", response_model=CreateFavoriteResponse)
async def create_favorite(
    request: CreateFavoriteRequest,
    user_id: str = get_current_user_id
):
    """将生成结果添加到收藏"""
    try:
        favorite_id = uuid4()
        
        # 生成随机颜色（简单实现）
        import random
        colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#FFA07A", "#98D8C8", "#F7DC6F"]
        color = random.choice(colors)
        
        # 插入收藏（触发器会自动更新用户统计）
        await db.execute("""
            INSERT INTO favorites (id, user_id, text, color, record_id)
            VALUES ($1, $2, $3, $4, $5)
        """, favorite_id, user_id, request.content, color, request.recordId)
        
        return CreateFavoriteResponse(
            data={"id": str(favorite_id), "success": True}
        )
    except Exception as e:
        logger.error(f"创建收藏失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建收藏失败"
        )


@router.delete("/{favorite_id}")
async def delete_favorite(
    favorite_id: str,
    user_id: str = get_current_user_id
):
    """删除收藏"""
    try:
        # 检查收藏是否存在且属于当前用户
        favorite = await db.fetchrow("""
            SELECT id FROM favorites
            WHERE id = $1 AND user_id = $2
        """, favorite_id, user_id)
        
        if not favorite:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="收藏不存在"
            )
        
        # 删除收藏（触发器会自动更新用户统计）
        await db.execute("""
            DELETE FROM favorites
            WHERE id = $1 AND user_id = $2
        """, favorite_id, user_id)
        
        return {"success": True, "message": "收藏已删除"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除收藏失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="删除收藏失败"
        )

