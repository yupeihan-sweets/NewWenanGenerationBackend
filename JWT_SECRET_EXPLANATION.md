# SUPABASE_JWT_SECRET 使用说明

## 作用

`SUPABASE_JWT_SECRET` **不是**只在调试时使用，而是在**生产环境**中**必须**使用的配置。

## 为什么需要 JWT_SECRET？

### 认证流程

1. **前端登录**：
   - 用户在前端通过 Supabase Auth 登录
   - Supabase 返回 JWT access token（使用 JWT_SECRET 签名）

2. **前端请求后端**：
   - 前端携带 token 访问后端 API
   - 请求头：`Authorization: Bearer {token}`

3. **后端验证 token**：
   - 后端使用 `SUPABASE_JWT_SECRET` 验证 token 是否有效
   - 验证 token 是否来自 Supabase（签名验证）
   - 验证 token 是否过期
   - 提取用户 ID（从 token 的 `sub` 字段）

4. **处理请求**：
   - 如果验证通过，继续处理业务逻辑
   - 如果验证失败，返回 401 未授权错误

## 代码中的使用

### 在 `app/auth.py` 中：

```python
def verify_token(self, token: str) -> Optional[dict]:
    """验证 JWT token"""
    payload = jwt.decode(
        token,
        self.jwt_secret,  # 使用 SUPABASE_JWT_SECRET 验证签名
        algorithms=["HS256"],
        options={
            "verify_signature": True,  # 验证签名
            "verify_exp": True,        # 验证过期时间
            "verify_iat": True,        # 验证签发时间
        }
    )
    return payload
```

### 在 `app/dependencies.py` 中：

```python
async def get_current_user_id(credentials: HTTPAuthorizationCredentials):
    """获取当前用户 ID"""
    token = credentials.credentials
    
    # 使用 JWT_SECRET 验证 token
    user_id = supabase_auth.get_user_id(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="无效的认证令牌")
    
    return user_id
```

## 使用场景

### ✅ 必须使用的场景

1. **所有需要认证的 API 路由**
   - 用户信息、记录、收藏等需要用户身份的路由
   - 使用 `get_current_user_id` 依赖的路由

2. **生产环境**
   - 生产环境中必须配置，否则无法验证用户身份

3. **开发环境**
   - 开发环境中也需要配置，用于测试认证功能

### ❌ 不需要使用的场景

1. **公开的 API 路由**
   - 不需要认证的接口（如健康检查、公开配置等）
   - 使用 `get_current_user_optional` 或不需要认证的路由

## 安全说明

### ⚠️ 重要安全提示

1. **不要泄露 JWT_SECRET**
   - 不要提交到 Git（已在 .gitignore 中）
   - 不要在前端代码中使用
   - 只在后端服务器上使用

2. **JWT_SECRET 的作用**
   - 用于**验证** token 是否来自 Supabase
   - 用于**验证** token 是否被篡改
   - **不能**用于生成新的 token（只有 Supabase 可以生成）

3. **与 Service Role Key 的区别**
   - `SUPABASE_JWT_SECRET`：用于验证用户 token
   - `SUPABASE_SERVICE_ROLE_KEY`：用于服务端直接操作 Supabase（绕过 RLS）

## 配置位置

在 Supabase Dashboard 中获取：

1. **Settings** → **API**
2. 找到 **JWT Secret** 字段
3. 复制到 `.env` 文件：

```bash
SUPABASE_JWT_SECRET=your-jwt-secret-here
```

## 总结

| 场景 | 是否需要 JWT_SECRET | 说明 |
|------|---------------------|------|
| 开发环境 | ✅ 需要 | 用于测试认证功能 |
| 生产环境 | ✅ 必须 | 用于验证用户身份 |
| 公开 API | ❌ 不需要 | 不需要认证的接口 |
| 需要认证的 API | ✅ 必须 | 所有需要用户身份的路由 |

**结论**：`SUPABASE_JWT_SECRET` 在生产环境中是**必须**配置的，用于验证前端传来的 JWT token 是否有效。

