"""
结果页 API 路由
包括：获取结果、重新生成、收藏结果
"""
from fastapi import APIRouter, HTTPException, status, Query
from app.models.schemas import ResultResponse, RegenerateRequest, GenerateResponse
from app.dependencies import get_current_user_id
from app.database import db
import json
from loguru import logger

router = APIRouter(prefix="/api/generate", tags=["结果"])


@router.get("/results/{record_id}", response_model=ResultResponse)
async def get_result(
    record_id: str,
    index: int = Query(1, ge=1, le=2, description="结果索引（1或2）"),
    user_id: str = get_current_user_id
):
    """获取指定记录的生成结果"""
    try:
        # 查询记录
        record = await db.fetchrow("""
            SELECT generate_results
            FROM records
            WHERE id = $1 AND user_id = $2
        """, record_id, user_id)
        
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="记录不存在"
            )
        
        generate_results = record["generate_results"]
        if not generate_results:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="生成结果不存在"
            )
        
        # 获取指定索引的结果（索引从1开始，数组从0开始）
        result_index = index - 1
        if result_index >= len(generate_results) or result_index < 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"结果索引 {index} 不存在"
            )
        
        result = generate_results[result_index]
        
        return ResultResponse(
            data={
                "content": result.get("content", ""),
                "recordId": record_id,
                "resultIndex": index
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取生成结果失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取生成结果失败"
        )


@router.post("/regenerate/{record_id}", response_model=GenerateResponse)
async def regenerate(
    record_id: str,
    request: RegenerateRequest,
    user_id: str = get_current_user_id
):
    """基于原记录重新生成内容"""
    try:
        # 查询原记录
        record = await db.fetchrow("""
            SELECT input_params, type
            FROM records
            WHERE id = $1 AND user_id = $2
        """, record_id, user_id)
        
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="记录不存在"
            )
        
        input_params = record["input_params"] or {}
        record_type = record["type"]
        
        # 重新生成内容（这里使用模拟，实际应该调用 AI 模型）
        # 模拟生成函数
        def generate_content_mock(template: str, params: dict) -> list:
            results = [
                {"id": 1, "content": f"这是重新生成的示例内容 1。参数：{json.dumps(params, ensure_ascii=False)}"},
                {"id": 2, "content": f"这是重新生成的示例内容 2。参数：{json.dumps(params, ensure_ascii=False)}"}
            ]
            return results
        
        results = generate_content_mock(record_type, input_params)
        
        # 更新记录的生成结果
        await db.execute("""
            UPDATE records
            SET generate_results = $1, updated_at = NOW()
            WHERE id = $2 AND user_id = $3
        """, json.dumps(results, ensure_ascii=False), record_id, user_id)
        
        return GenerateResponse(
            data={
                "results": results
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"重新生成失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="重新生成失败"
        )

