# NewWenanGenerationBackend

文案生成应用后端 API（FastAPI + Supabase + Redis）

## 项目简介

这是一个基于 FastAPI 的文案生成应用后端，提供完整的 RESTful API 服务。支持朋友圈、小红书、短视频等多种场景的内容生成。

### 技术栈

- **框架**: FastAPI 0.125.0
- **数据库**: PostgreSQL (Supabase)
- **缓存**: Redis (Upstash)
- **认证**: Supabase Auth (JWT)
- **异步**: asyncpg, aioredis

## 快速开始

### 1. 安装依赖

```bash
# 激活虚拟环境
source venv/bin/activate  # macOS/Linux
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填写你的 Supabase 配置：

```bash
# Supabase 配置
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
SUPABASE_JWT_SECRET=your-jwt-secret

# 数据库配置
DATABASE_URL=postgresql://postgres:your-password@db.xxxxx.supabase.co:5432/postgres

# Redis 配置（可选，如果未配置会降级到数据库查询）
REDIS_HOST=localhost
REDIS_PORT=6379
```

详细配置说明请查看：
- `SUPABASE_SETUP.md` - Supabase 配置指南
- `JWT_SECRET_EXPLANATION.md` - JWT Secret 说明

### 3. 测试连接

#### 方式一：使用测试脚本（推荐）

```bash
python test_connection.py
```

这会测试：
- ✅ 配置加载
- ✅ 数据库连接
- ✅ Redis 连接（可选）
- ✅ JWT 配置

#### 方式二：启动应用并访问健康检查

```bash
# 启动应用
python -m app.main
# 或
uvicorn app.main:app --reload

# 访问健康检查
curl http://localhost:8000/health
```

### 4. 运行应用

```bash
# 开发模式（自动重载）
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 生产模式
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 测试端点

应用启动后，可以访问以下测试端点：

- `GET /` - 根路径，返回应用信息
- `GET /health` - 健康检查（数据库、Redis 状态）
- `GET /test/database` - 测试数据库连接
- `GET /test/redis` - 测试 Redis 连接
- `GET /test/config` - 查看配置信息
- `GET /test/auth` - 测试 JWT 配置

## 项目结构

```
NewWenanGenerationBackend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 主应用
│   ├── config.py            # 配置管理
│   ├── database.py          # 数据库连接
│   ├── redis_client.py      # Redis 客户端
│   ├── auth.py              # JWT 验证
│   ├── dependencies.py      # 依赖注入
│   ├── startup.py           # 启动时初始化
│   ├── models/              # Pydantic 模型
│   └── utils/               # 工具函数
├── requirements.txt
├── .env                     # 环境变量（不提交到 Git）
├── .env.example             # 环境变量模板
└── test_connection.py       # 连接测试脚本
```

## 开发指南

### 环境要求

- Python 3.8+
- PostgreSQL (通过 Supabase)
- Redis (可选，用于缓存)

### 开发流程

1. **配置环境变量**：复制 `.env.example` 为 `.env` 并填写配置
2. **测试连接**：运行 `python test_connection.py` 验证配置
3. **启动应用**：运行 `uvicorn app.main:app --reload`
4. **访问 API**：打开 http://localhost:8000/docs 查看 API 文档

## 常见问题

### 数据库连接失败

1. 检查 `DATABASE_URL` 是否正确
2. 检查数据库密码是否正确
3. 检查网络连接是否正常
4. 确认 Supabase 项目是否正常运行

### Redis 连接失败

Redis 是可选的，如果连接失败，应用会自动降级到数据库查询，不影响基本功能。

### JWT 验证失败

1. 检查 `SUPABASE_JWT_SECRET` 是否正确
2. 检查前端传递的 token 是否有效
3. 检查 token 是否过期

## API 文档

启动应用后，访问以下地址查看完整的 API 文档：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## API 路由列表

### 配置类 API（无需认证）

- `GET /api/quick-actions` - 快速操作配置
- `GET /api/home/banner` - Banner 配置
- `GET /api/scenarios` - 场景列表
- `GET /api/templates/categories` - 分类列表
- `GET /api/user/menu` - 菜单配置
- `GET /api/config` - 系统配置

### 选项配置 API（无需认证）

- `GET /api/generate/moments/moods` - 心情选项
- `GET /api/generate/video/styles` - 风格选项
- `GET /api/generate/video/durations` - 时长选项
- `GET /api/generate/xiaohongshu/audiences` - 人群选项

### 用户相关 API（需要认证）

- `GET /api/user/profile` - 用户信息
- `GET /api/user/stats` - 用户统计

### 记录相关 API（需要认证）

- `GET /api/records` - 记录列表
- `GET /api/records/recent` - 最近记录
- `GET /api/records/{id}` - 记录详情
- `DELETE /api/records/{id}` - 删除记录

### 收藏相关 API（需要认证）

- `GET /api/favorites` - 收藏列表
- `GET /api/favorites/{id}` - 收藏详情
- `POST /api/favorites` - 创建收藏
- `DELETE /api/favorites/{id}` - 删除收藏

### 模板相关 API

- `GET /api/templates` - 模板列表（无需认证）
- `GET /api/templates/search` - 搜索模板（无需认证）
- `GET /api/templates/{id}` - 模板详情（无需认证）
- `POST /api/templates/{id}/favorite` - 收藏模板（需要认证）

### 生成器 API（需要认证）

- `POST /api/generate/moments` - 生成朋友圈文案
- `POST /api/generate/video` - 生成短视频脚本
- `POST /api/generate/xiaohongshu` - 生成小红书笔记

### 结果页 API（需要认证）

- `GET /api/generate/results/{recordId}` - 获取生成结果
- `POST /api/generate/regenerate/{recordId}` - 重新生成

### 认证 API

- `POST /api/auth/logout` - 退出登录（需要认证）

## 认证说明

### 使用 Supabase Auth

1. 前端通过 Supabase Auth 登录获取 JWT token
2. 在请求头中添加：`Authorization: Bearer {token}`
3. 后端自动验证 token 并提取用户 ID

### 测试需要认证的 API

在 Swagger UI (`/docs`) 中：
1. 点击右上角的 "Authorize" 按钮
2. 输入：`Bearer {your-jwt-token}`
3. 然后可以测试需要认证的 API

## 性能优化

### 列表查询优化

- 记录列表：不查询 TEXT/JSONB 字段，减少 60-80% I/O
- 收藏列表：不查询 TEXT 字段，减少 70% I/O
- 模板列表：不查询 TEXT 字段，减少 60% I/O

### Redis 缓存策略

- **配置数据**：TTL 24 小时（快速操作、Banner、场景、分类、菜单等）
- **选项数据**：TTL 24 小时（心情、风格、时长、人群等）
- **用户数据**：TTL 1 小时（用户信息和统计）

### 数据库优化

- 使用 PostgreSQL JSONB 类型存储灵活数据
- 使用数组类型避免关联表查询
- 全文搜索使用 GIN 索引
- 列表查询明确指定字段，不查大字段

## 项目结构

```
NewWenanGenerationBackend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 主应用
│   ├── config.py            # 配置管理
│   ├── database.py          # 数据库连接
│   ├── redis_client.py      # Redis 客户端
│   ├── auth.py              # JWT 验证
│   ├── dependencies.py      # 依赖注入
│   ├── startup.py           # 启动时初始化
│   ├── middleware.py         # 中间件和异常处理
│   ├── routers/             # API 路由
│   │   ├── __init__.py
│   │   ├── config.py        # 配置类 API
│   │   ├── options.py        # 选项配置 API
│   │   ├── user.py          # 用户相关 API
│   │   ├── records.py       # 记录相关 API
│   │   ├── favorites.py     # 收藏相关 API
│   │   ├── templates.py     # 模板相关 API
│   │   ├── scenarios.py     # 场景 API
│   │   ├── generate.py      # 生成器 API
│   │   ├── results.py       # 结果页 API
│   │   └── auth.py          # 认证 API
│   ├── models/              # Pydantic 模型
│   │   ├── __init__.py
│   │   └── schemas.py
│   └── utils/               # 工具函数
│       ├── __init__.py
│       ├── time_utils.py    # 时间工具
│       └── data_utils.py    # 数据转换工具
├── requirements.txt
├── .env                     # 环境变量（不提交到 Git）
├── .env.example             # 环境变量模板
├── schema.sql               # 数据库表结构
├── start_server.sh          # 启动脚本
└── README.md
```

## 开发指南

### 环境要求

- Python 3.8+
- PostgreSQL (通过 Supabase)
- Redis (可选，使用 Upstash)

### 开发流程

1. **配置环境变量**：复制 `.env.example` 为 `.env` 并填写配置
2. **安装依赖**：`pip install -r requirements.txt`
3. **测试连接**：运行 `python test_connection.py` 验证配置
4. **启动应用**：运行 `./start_server.sh` 或 `uvicorn app.main:app --reload`
5. **访问 API 文档**：打开 http://localhost:8000/docs

### 代码规范

- 使用类型提示
- 遵循 PEP 8 代码风格
- 使用异步编程（async/await）
- 统一的错误处理和响应格式

## 常见问题

### 数据库连接失败

1. 检查 `DATABASE_URL` 是否正确
2. 检查数据库密码是否正确
3. 确认 Supabase 项目是否正常运行
4. 检查网络连接是否正常

### Redis 连接失败

Redis 是可选的，如果连接失败，应用会自动降级到数据库查询，不影响基本功能。

### JWT 验证失败

1. 检查 `SUPABASE_JWT_SECRET` 是否正确
2. 检查前端传递的 token 是否有效
3. 检查 token 是否过期

### 应用启动失败

1. 检查所有环境变量是否已配置
2. 检查数据库和 Redis 连接是否正常
3. 查看日志获取详细错误信息

## 相关文档

- `API_REQUIREMENTS.md` - API 需求文档
- `schema.sql` - 数据库表结构
- `SUPABASE_SETUP.md` - Supabase 配置指南
- `UPSTASH_REDIS_SETUP.md` - Upstash Redis 配置指南
- `JWT_SECRET_EXPLANATION.md` - JWT Secret 说明
- `TEST_RESULTS.md` - 测试结果

## 下一步

- [x] 阶段一：基础设施搭建 ✅
- [x] 阶段二：核心 API 实现 ✅
- [x] 阶段三：完善和优化 ✅
- [ ] 集成真实 AI 模型（生成内容）
- [ ] 添加单元测试
- [ ] 性能监控和优化

## 相关文档

- `API_REQUIREMENTS.md` - API 需求文档
- `schema.sql` - 数据库表结构
- `SUPABASE_SETUP.md` - Supabase 配置指南
- `JWT_SECRET_EXPLANATION.md` - JWT Secret 说明

