"""
生成器 API 路由
包括：朋友圈、短视频、小红书生成器
包含选项配置和生成接口
"""
from fastapi import APIRouter, HTTPException, status
from app.models.schemas import (
    GenerateMomentsRequest,
    GenerateVideoRequest,
    GenerateXiaohongshuRequest,
    GenerateResponse
)
from app.dependencies import get_current_user_id
from app.database import db
from uuid import uuid4
from datetime import datetime
import json
from loguru import logger

router = APIRouter(prefix="/api/generate", tags=["生成器"])


def generate_content_mock(template: str, params: dict) -> list:
    """
    模拟生成内容（实际应该调用 AI 模型）
    返回生成结果列表
    """
    # 这里只是模拟，实际应该调用 AI 模型生成内容
    results = [
        {"id": 1, "content": f"这是根据 {template} 模板生成的示例内容 1。参数：{json.dumps(params, ensure_ascii=False)}"},
        {"id": 2, "content": f"这是根据 {template} 模板生成的示例内容 2。参数：{json.dumps(params, ensure_ascii=False)}"}
    ]
    return results


@router.post("/moments", response_model=GenerateResponse)
async def generate_moments(
    request: GenerateMomentsRequest,
    user_id: str = get_current_user_id
):
    """根据输入生成朋友圈文案"""
    try:
        # 生成内容（这里使用模拟，实际应该调用 AI 模型）
        results = generate_content_mock("moments", {
            "topic": request.topic,
            "mood": request.mood
        })
        
        # 创建记录
        record_id = uuid4()
        title = f"朋友圈：{request.topic[:20]}..." if len(request.topic) > 20 else f"朋友圈：{request.topic}"
        
        await db.execute("""
            INSERT INTO records (
                id, user_id, title, type, content,
                input_params, generate_results
            ) VALUES ($1, $2, $3, $4, $5, $6, $7)
        """, 
            record_id,
            user_id,
            title,
            "朋友圈",
            results[0]["content"] if results else "",
            json.dumps({
                "topic": request.topic,
                "mood": request.mood
            }, ensure_ascii=False),
            json.dumps(results, ensure_ascii=False)
        )
        
        return GenerateResponse(
            data={
                "results": results,
                "recordId": str(record_id)
            }
        )
    except Exception as e:
        logger.error(f"生成朋友圈文案失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="生成朋友圈文案失败"
        )


@router.post("/video", response_model=GenerateResponse)
async def generate_video(
    request: GenerateVideoRequest,
    user_id: str = get_current_user_id
):
    """根据输入生成短视频脚本"""
    try:
        # 生成内容（这里使用模拟，实际应该调用 AI 模型）
        results = generate_content_mock("video", {
            "topic": request.topic,
            "duration": request.duration,
            "style": request.style
        })
        
        # 创建记录
        record_id = uuid4()
        title = f"短视频：{request.topic[:20]}..." if len(request.topic) > 20 else f"短视频：{request.topic}"
        
        await db.execute("""
            INSERT INTO records (
                id, user_id, title, type, content,
                input_params, generate_results
            ) VALUES ($1, $2, $3, $4, $5, $6, $7)
        """, 
            record_id,
            user_id,
            title,
            "短视频",
            results[0]["content"] if results else "",
            json.dumps({
                "topic": request.topic,
                "duration": request.duration,
                "style": request.style
            }, ensure_ascii=False),
            json.dumps(results, ensure_ascii=False)
        )
        
        return GenerateResponse(
            data={
                "results": results,
                "recordId": str(record_id)
            }
        )
    except Exception as e:
        logger.error(f"生成短视频脚本失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="生成短视频脚本失败"
        )


@router.post("/xiaohongshu", response_model=GenerateResponse)
async def generate_xiaohongshu(
    request: GenerateXiaohongshuRequest,
    user_id: str = get_current_user_id
):
    """根据输入生成小红书笔记"""
    try:
        # 生成内容（这里使用模拟，实际应该调用 AI 模型）
        results = generate_content_mock("xiaohongshu", {
            "product": request.product,
            "keywords": request.keywords,
            "audience": request.audience
        })
        
        # 创建记录
        record_id = uuid4()
        title = f"小红书：{request.product[:20]}..." if len(request.product) > 20 else f"小红书：{request.product}"
        
        await db.execute("""
            INSERT INTO records (
                id, user_id, title, type, content,
                input_params, generate_results
            ) VALUES ($1, $2, $3, $4, $5, $6, $7)
        """, 
            record_id,
            user_id,
            title,
            "小红书",
            results[0]["content"] if results else "",
            json.dumps({
                "product": request.product,
                "keywords": request.keywords,
                "audience": request.audience
            }, ensure_ascii=False),
            json.dumps(results, ensure_ascii=False)
        )
        
        return GenerateResponse(
            data={
                "results": results,
                "recordId": str(record_id)
            }
        )
    except Exception as e:
        logger.error(f"生成小红书笔记失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="生成小红书笔记失败"
        )

