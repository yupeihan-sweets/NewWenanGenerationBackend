"""
模板相关 API 路由
包括：分类、列表、搜索、详情、收藏
使用全文搜索
"""
from fastapi import APIRouter, HTTPException, status, Query
from app.models.schemas import (
    TemplatesListResponse,
    TemplateDetailResponse,
    FavoriteTemplateRequest,
    FavoriteTemplateResponse
)
from app.dependencies import get_current_user_id, get_current_user_optional
from app.database import db
from loguru import logger

router = APIRouter(prefix="/api/templates", tags=["模板"])


@router.get("", response_model=TemplatesListResponse)
async def get_templates(
    category: str = Query(None, description="分类名称，传 '全部' 或不传则返回所有模板"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100)
):
    """获取模板列表，支持按分类筛选（列表，不包含详细内容）"""
    try:
        offset = (page - 1) * limit
        
        # 列表查询优化：不查询 TEXT 字段
        if category and category != "全部":
            templates = await db.fetch("""
                SELECT 
                    id,
                    title,
                    icon,
                    category
                FROM templates
                WHERE category = $1
                ORDER BY sort_order ASC, created_at DESC
                LIMIT $2 OFFSET $3
            """, category, limit, offset)
        else:
            templates = await db.fetch("""
                SELECT 
                    id,
                    title,
                    icon,
                    category
                FROM templates
                ORDER BY sort_order ASC, created_at DESC
                LIMIT $1 OFFSET $2
            """, limit, offset)
        
        templates_list = [
            {
                "id": str(row["id"]),
                "title": row["title"],
                "icon": row["icon"],
                "category": row["category"]
            }
            for row in templates
        ]
        
        return TemplatesListResponse(data={"templates": templates_list})
    except Exception as e:
        logger.error(f"获取模板列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取模板列表失败"
        )


@router.get("/search", response_model=TemplatesListResponse)
async def search_templates(
    keyword: str = Query(..., description="搜索关键词"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100)
):
    """搜索模板（使用全文搜索）"""
    try:
        offset = (page - 1) * limit
        
        # 使用 PostgreSQL 全文搜索
        templates = await db.fetch("""
            SELECT 
                id,
                title,
                icon,
                category
            FROM templates
            WHERE search_vector @@ plainto_tsquery('simple', $1)
            ORDER BY ts_rank(search_vector, plainto_tsquery('simple', $1)) DESC
            LIMIT $2 OFFSET $3
        """, keyword, limit, offset)
        
        templates_list = [
            {
                "id": str(row["id"]),
                "title": row["title"],
                "icon": row["icon"],
                "category": row["category"]
            }
            for row in templates
        ]
        
        return TemplatesListResponse(data={"templates": templates_list})
    except Exception as e:
        logger.error(f"搜索模板失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="搜索模板失败"
        )


@router.get("/{template_id}", response_model=TemplateDetailResponse)
async def get_template_detail(
    template_id: str,
    user_id: str = get_current_user_optional
):
    """获取单个模板的详细信息"""
    try:
        # 详情查询：查询所有字段
        template = await db.fetchrow("""
            SELECT 
                id,
                title,
                icon,
                category,
                description,
                introduction,
                features,
                generator_path,
                emoji
            FROM templates
            WHERE id = $1
        """, template_id)
        
        if not template:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="模板不存在"
            )
        
        template_data = {
            "id": str(template["id"]),
            "title": template["title"],
            "icon": template["icon"],
            "category": template["category"],
            "description": template["description"],
            "introduction": template["introduction"],
            "features": template["features"] or [],
            "generatorPath": template["generator_path"],
            "emoji": template["emoji"]
        }
        
        return TemplateDetailResponse(data=template_data)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取模板详情失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取模板详情失败"
        )


@router.post("/{template_id}/favorite", response_model=FavoriteTemplateResponse)
async def favorite_template(
    template_id: str,
    request: FavoriteTemplateRequest,
    user_id: str = get_current_user_id
):
    """收藏/取消收藏模板"""
    try:
        # 检查模板是否存在
        template = await db.fetchrow("""
            SELECT id FROM templates WHERE id = $1
        """, template_id)
        
        if not template:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="模板不存在"
            )
        
        # 这里简化实现，实际应该有一个模板收藏表
        # 目前只返回成功状态
        is_favorited = request.action == "add"
        
        return FavoriteTemplateResponse(
            data={"isFavorited": is_favorited},
            message="操作成功" if is_favorited else "已取消收藏"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"收藏模板失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="收藏模板失败"
        )

