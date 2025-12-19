"""
记录相关 API 路由
包括：列表、详情、最近记录、删除
列表查询优化：不加载 TEXT/JSONB 字段
"""
from fastapi import APIRouter, HTTPException, status, Query
from app.models.schemas import RecordsListResponse, RecordDetailResponse
from app.dependencies import get_current_user_id
from app.database import db
from app.utils.time_utils import format_relative_time
from loguru import logger

router = APIRouter(prefix="/api/records", tags=["记录"])


@router.get("", response_model=RecordsListResponse)
async def get_records(
    user_id: str = get_current_user_id,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100)
):
    """获取用户的所有创作记录（列表，不包含内容）"""
    try:
        offset = (page - 1) * limit
        
        # 列表查询优化：只查询元数据字段，不查 TEXT/JSONB
        records = await db.fetch("""
            SELECT 
                id,
                title,
                type,
                created_at
            FROM records
            WHERE user_id = $1
            ORDER BY created_at DESC
            LIMIT $2 OFFSET $3
        """, user_id, limit, offset)
        
        records_list = [
            {
                "id": str(row["id"]),
                "title": row["title"],
                "date": format_relative_time(row["created_at"]),
                "type": row["type"]
            }
            for row in records
        ]
        
        return RecordsListResponse(data={"records": records_list})
    except Exception as e:
        logger.error(f"获取记录列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取记录列表失败"
        )


@router.get("/recent", response_model=RecordsListResponse)
async def get_recent_records(
    user_id: str = get_current_user_id,
    limit: int = Query(1, ge=1, le=10)
):
    """获取最近的一条创作记录"""
    try:
        # 列表查询优化：只查询元数据字段
        records = await db.fetch("""
            SELECT 
                id,
                title,
                type,
                created_at
            FROM records
            WHERE user_id = $1
            ORDER BY created_at DESC
            LIMIT $2
        """, user_id, limit)
        
        records_list = [
            {
                "id": str(row["id"]),
                "title": row["title"],
                "date": format_relative_time(row["created_at"]),
                "type": row["type"]
            }
            for row in records
        ]
        
        return RecordsListResponse(data={"records": records_list})
    except Exception as e:
        logger.error(f"获取最近记录失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取最近记录失败"
        )


@router.get("/{record_id}", response_model=RecordDetailResponse)
async def get_record_detail(
    record_id: str,
    user_id: str = get_current_user_id
):
    """获取单个创作记录的详细信息"""
    try:
        # 详情查询：查询所有字段，包括 TEXT/JSONB
        record = await db.fetchrow("""
            SELECT 
                id,
                title,
                type,
                content,
                input_params,
                generate_results,
                created_at
            FROM records
            WHERE id = $1 AND user_id = $2
        """, record_id, user_id)
        
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="记录不存在"
            )
        
        record_data = {
            "id": str(record["id"]),
            "title": record["title"],
            "content": record["content"] or "",
            "date": format_relative_time(record["created_at"]),
            "type": record["type"],
            "inputParams": record["input_params"],
            "generateResults": record["generate_results"]
        }
        
        return RecordDetailResponse(data=record_data)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取记录详情失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取记录详情失败"
        )


@router.delete("/{record_id}")
async def delete_record(
    record_id: str,
    user_id: str = get_current_user_id
):
    """删除创作记录"""
    try:
        # 检查记录是否存在且属于当前用户
        record = await db.fetchrow("""
            SELECT id FROM records
            WHERE id = $1 AND user_id = $2
        """, record_id, user_id)
        
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="记录不存在"
            )
        
        # 删除记录（触发器会自动更新用户统计）
        await db.execute("""
            DELETE FROM records
            WHERE id = $1 AND user_id = $2
        """, record_id, user_id)
        
        return {"success": True, "message": "记录已删除"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除记录失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="删除记录失败"
        )

