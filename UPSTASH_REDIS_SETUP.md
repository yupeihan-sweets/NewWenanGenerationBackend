# Upstash Redis 配置指南

## 配置方式

### 方式一：使用 REDIS_URL（推荐）

在 `.env` 文件中直接配置完整的 Redis URL：

```bash
REDIS_URL=redis://default:AVe8AAIncDFiNzUwNWQ0OTdlMjc0MmYzODAxZjFkYjQyNTZhN2M3YXAxMjI0NjA@wired-lion-22460.upstash.io:6379
```

**格式说明：**
- `redis://` - 协议
- `default` - 用户名（Upstash 使用 `default`）
- `AVe8AAIncDFiNzUwNWQ0OTdlMjc0MmYzODAxZjFkYjQyNTZhN2M3YXAxMjI0NjA` - Token（密码）
- `wired-lion-22460.upstash.io` - 主机地址
- `6379` - 端口

### 方式二：使用分离配置（不推荐，因为 Upstash 需要 SSL）

如果你使用分离配置，需要手动配置 SSL：

```bash
REDIS_HOST=wired-lion-22460.upstash.io
REDIS_PORT=6379
REDIS_PASSWORD=AVe8AAIncDFiNzUwNWQ0OTdlMjc0MmYzODAxZjFkYjQyNTZhN2M3YXAxMjI0NjA
REDIS_DB=0
```

**注意：** 使用分离配置时，代码会自动检测 `upstash.io` 域名并启用 SSL。

## 自动 SSL 支持

代码会自动检测 Upstash Redis（通过 `upstash.io` 域名）并启用 SSL/TLS 连接。

## 获取 Upstash Redis 连接信息

1. 登录 [Upstash Dashboard](https://console.upstash.com/)
2. 选择你的 Redis 数据库
3. 在 "Details" 页面找到：
   - **Endpoint**: `wired-lion-22460.upstash.io`
   - **Port**: `6379`
   - **Token**: 你的认证 token
4. 在 "CLI" 标签页可以看到完整的连接命令

## 验证连接

运行测试脚本验证 Redis 连接：

```bash
python test_connection.py
```

如果连接成功，你会看到：
```
✅ Redis 连接成功
✅ Redis 读写测试成功
```

## 常见问题

### 1. 连接失败：SSL 相关错误

**解决方案：** 确保使用完整的 `REDIS_URL`，代码会自动检测并启用 SSL。

### 2. 认证失败

**解决方案：** 检查 Token 是否正确，确保没有多余的空格或换行符。

### 3. 连接超时

**解决方案：** 
- 检查网络连接
- 确认 Upstash 服务是否正常运行
- 检查防火墙设置

## 安全提示

⚠️ **重要：** 
- 不要将 Token 提交到 Git
- 确保 `.env` 文件在 `.gitignore` 中
- Token 泄露后，可以在 Upstash Dashboard 中重置

