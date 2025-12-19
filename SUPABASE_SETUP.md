# Supabase 数据库连接配置指南

## 如何获取数据库连接字符串

### 方法一：通过 Settings -> Database（推荐）

1. **登录 Supabase Dashboard**
   - 访问 https://supabase.com/dashboard
   - 选择你的项目

2. **进入数据库设置**
   - 在左侧导航栏，点击 **Settings**（设置）
   - 点击 **Database**（数据库）选项卡

3. **找到连接字符串**
   - 在 "Connection string" 部分
   - 选择 **URI** 格式（不是 Session mode 或 Transaction mode）
   - 你会看到类似这样的连接字符串：
     ```
     postgresql://postgres:[YOUR-PASSWORD]@db.xxxxx.supabase.co:5432/postgres
     ```

4. **复制连接字符串**
   - 点击连接字符串旁边的复制按钮
   - 将 `[YOUR-PASSWORD]` 替换为你的实际数据库密码

### 方法二：通过 Project Settings

1. **进入项目设置**
   - 点击左侧导航栏的 **Settings**（齿轮图标）
   - 选择 **Project Settings**

2. **查看数据库信息**
   - 在 "Database" 部分
   - 找到 "Connection string" 或 "Connection pooling"

### 方法三：通过 Database 页面

1. **进入数据库页面**
   - 点击左侧导航栏的 **Database**
   - 在页面顶部或侧边栏找到连接信息

## 连接字符串格式

Supabase 的数据库连接字符串格式：

```
postgresql://postgres:[PASSWORD]@db.[PROJECT-REF].supabase.co:5432/postgres
```

### 各部分说明：

- `postgresql://` - 协议
- `postgres` - 用户名（通常是 postgres）
- `[PASSWORD]` - **你的数据库密码**（需要替换）
- `db.[PROJECT-REF].supabase.co` - 数据库主机地址
- `5432` - 端口号（PostgreSQL 默认端口）
- `postgres` - 数据库名（通常是 postgres）

## 配置到 .env 文件

将获取到的连接字符串配置到 `.env` 文件中：

```bash
# 数据库配置
DATABASE_URL=postgresql://postgres:your-actual-password@db.xxxxx.supabase.co:5432/postgres
```

**重要提示：**
- 将 `your-actual-password` 替换为你的实际数据库密码
- 将 `xxxxx` 替换为你的项目引用 ID
- 不要将 `.env` 文件提交到 Git（已在 .gitignore 中）

## 如何重置数据库密码

如果忘记数据库密码：

1. 进入 **Settings** -> **Database**
2. 在 "Database password" 部分
3. 点击 **Reset database password** 按钮
4. 设置新密码后，更新 `.env` 文件中的 `DATABASE_URL`

## 其他需要的 Supabase 配置

除了数据库连接字符串，你还需要以下配置：

### 1. Supabase URL
- 位置：**Settings** -> **API**
- 字段：**Project URL**
- 格式：`https://xxxxx.supabase.co`

### 2. Supabase Anon Key
- 位置：**Settings** -> **API**
- 字段：**anon public** key
- 用于客户端访问

### 3. Supabase Service Role Key
- 位置：**Settings** -> **API**
- 字段：**service_role** key
- 用于服务端访问（有完整权限）

### 4. Supabase JWT Secret
- 位置：**Settings** -> **API**
- 字段：**JWT Secret**
- 用于验证 JWT token

## 完整的 .env 配置示例

```bash
# Supabase 配置
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
SUPABASE_SERVICE_ROLE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
SUPABASE_JWT_SECRET=your-jwt-secret-here

# 数据库配置（从 Settings -> Database -> Connection string -> URI 获取）
DATABASE_URL=postgresql://postgres:your-password@db.xxxxx.supabase.co:5432/postgres
```

## 验证连接

配置完成后，启动应用，你应该看到：

```
🔒 检测到 Supabase 连接，启用 SSL
✅ 数据库连接池创建成功
```

如果连接失败，请检查：
1. 数据库密码是否正确
2. 项目引用 ID 是否正确
3. 网络连接是否正常
4. Supabase 项目是否正常运行

