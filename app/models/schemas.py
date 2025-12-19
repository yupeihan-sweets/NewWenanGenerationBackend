"""
Pydantic 数据模型
定义 API 请求和响应的数据结构
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID


# ==================== 通用响应模型 ====================

class BaseResponse(BaseModel):
    """基础响应模型"""
    success: bool = True
    message: Optional[str] = None


class ErrorResponse(BaseResponse):
    """错误响应模型"""
    success: bool = False
    message: str


# ==================== 用户相关模型 ====================

class UserProfile(BaseModel):
    """用户信息"""
    id: str
    nickname: str
    avatar: Optional[str] = None
    avatarEmoji: Optional[str] = None


class UserStats(BaseModel):
    """用户统计数据"""
    generateCount: int
    favoriteCount: int
    plan: str


class UserProfileResponse(BaseResponse):
    """用户信息响应"""
    data: UserProfile


class UserStatsResponse(BaseResponse):
    """用户统计响应"""
    data: UserStats


# ==================== 记录相关模型 ====================

class RecordListItem(BaseModel):
    """记录列表项（不包含内容）"""
    id: str
    title: str
    date: str  # 相对时间，如 "2分钟前"
    type: str  # '朋友圈' | '小红书' | '短视频' | '其他'


class RecordDetail(RecordListItem):
    """记录详情（包含完整内容）"""
    content: str
    inputParams: Optional[Dict[str, Any]] = None
    generateResults: Optional[List[Dict[str, Any]]] = None


class RecordsListResponse(BaseResponse):
    """记录列表响应"""
    data: Dict[str, List[RecordListItem]] = Field(default_factory=lambda: {"records": []})


class RecordDetailResponse(BaseResponse):
    """记录详情响应"""
    data: RecordDetail


# ==================== 收藏相关模型 ====================

class FavoriteListItem(BaseModel):
    """收藏列表项（不包含文本内容）"""
    id: str
    date: str  # 相对时间
    color: Optional[str] = None
    borderColor: Optional[str] = None


class FavoriteDetail(FavoriteListItem):
    """收藏详情（包含文本内容）"""
    text: str


class FavoritesListResponse(BaseResponse):
    """收藏列表响应"""
    data: Dict[str, List[FavoriteListItem]] = Field(default_factory=lambda: {"favorites": []})


class FavoriteDetailResponse(BaseResponse):
    """收藏详情响应"""
    data: FavoriteDetail


class CreateFavoriteRequest(BaseModel):
    """创建收藏请求"""
    content: str
    recordId: Optional[str] = None


class CreateFavoriteResponse(BaseResponse):
    """创建收藏响应"""
    data: Dict[str, Any] = Field(default_factory=lambda: {"id": None, "success": True})


# ==================== 模板相关模型 ====================

class TemplateListItem(BaseModel):
    """模板列表项"""
    id: str
    title: str
    icon: Optional[str] = None
    category: str


class TemplateDetail(TemplateListItem):
    """模板详情"""
    description: Optional[str] = None
    introduction: Optional[str] = None
    features: Optional[List[str]] = None
    generatorPath: Optional[str] = None
    emoji: Optional[str] = None


class TemplatesListResponse(BaseResponse):
    """模板列表响应"""
    data: Dict[str, List[TemplateListItem]] = Field(default_factory=lambda: {"templates": []})


class TemplateDetailResponse(BaseResponse):
    """模板详情响应"""
    data: TemplateDetail


class CategoriesResponse(BaseResponse):
    """分类列表响应"""
    data: Dict[str, List[str]] = Field(default_factory=lambda: {"categories": []})


class FavoriteTemplateRequest(BaseModel):
    """收藏/取消收藏模板请求"""
    action: str  # 'add' | 'remove'


class FavoriteTemplateResponse(BaseResponse):
    """收藏模板响应"""
    data: Dict[str, bool] = Field(default_factory=lambda: {"isFavorited": False})


# ==================== 场景相关模型 ====================

class ScenarioItem(BaseModel):
    """场景项"""
    title: str
    icon: Optional[str] = None
    desc: Optional[str] = None
    generatorPath: Optional[str] = None


class ScenariosResponse(BaseResponse):
    """场景列表响应"""
    data: Dict[str, List[ScenarioItem]] = Field(default_factory=lambda: {"scenarios": []})


# ==================== 配置相关模型 ====================

class QuickAction(BaseModel):
    """快速操作项"""
    title: str
    desc: str
    icon: str
    path: str
    color: str
    iconColor: str


class QuickActionsResponse(BaseResponse):
    """快速操作响应"""
    data: Dict[str, List[QuickAction]] = Field(default_factory=lambda: {"actions": []})


class BannerConfig(BaseModel):
    """Banner 配置"""
    badge: str
    title: str
    subtitle: str
    templateId: int


class BannerResponse(BaseResponse):
    """Banner 响应"""
    data: BannerConfig


class MenuItem(BaseModel):
    """菜单项"""
    icon: str
    label: str
    value: str
    route: Optional[str] = None


class MenuResponse(BaseResponse):
    """菜单响应"""
    data: Dict[str, List[MenuItem]] = Field(default_factory=lambda: {"menuItems": []})


class SystemConfigResponse(BaseResponse):
    """系统配置响应"""
    data: Dict[str, Any] = Field(default_factory=dict)


# ==================== 选项配置模型 ====================

class MoodOption(BaseModel):
    """心情选项"""
    label: str
    value: str


class MoodsResponse(BaseResponse):
    """心情选项响应"""
    data: Dict[str, List[MoodOption]] = Field(default_factory=lambda: {"moods": []})


class OptionsResponse(BaseResponse):
    """选项响应（通用）"""
    data: Dict[str, List[str]] = Field(default_factory=dict)


# ==================== 生成器相关模型 ====================

class GenerateMomentsRequest(BaseModel):
    """生成朋友圈文案请求"""
    topic: str
    mood: str


class GenerateVideoRequest(BaseModel):
    """生成短视频脚本请求"""
    topic: str
    duration: int
    style: str


class GenerateXiaohongshuRequest(BaseModel):
    """生成小红书笔记请求"""
    product: str
    keywords: str
    audience: str


class GenerateResult(BaseModel):
    """生成结果项"""
    id: int
    content: str


class GenerateResponse(BaseResponse):
    """生成响应"""
    data: Dict[str, Any] = Field(default_factory=lambda: {"results": [], "recordId": None})


class RegenerateRequest(BaseModel):
    """重新生成请求"""
    resultIndex: Optional[int] = None


# ==================== 结果页相关模型 ====================

class ResultResponse(BaseResponse):
    """结果响应"""
    data: Dict[str, Any] = Field(default_factory=lambda: {"content": "", "recordId": "", "resultIndex": 0})

