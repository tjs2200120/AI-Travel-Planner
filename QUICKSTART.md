# 快速开始指南

本指南将帮助您快速启动并运行 AI 旅行规划师应用。

## 前置要求

- Node.js 18+ ([下载](https://nodejs.org/))
- Python 3.10+ ([下载](https://www.python.org/))
- MySQL 8.0+ ([下载](https://dev.mysql.com/downloads/))
- 通义千问 API Key ([获取](https://dashscope.aliyun.com/))

## 方式一：使用 Docker (推荐)

### 1. 安装 Docker

- Windows/Mac: [Docker Desktop](https://www.docker.com/products/docker-desktop)
- Linux: [Docker Engine](https://docs.docker.com/engine/install/)

### 2. 配置环境变量

创建 `.env` 文件（基于 `backend/.env.example`）：

```bash
cd backend
cp .env.example .env
```

编辑 `.env` 文件，填入您的通义千问 API Key：

```env
DASHSCOPE_API_KEY=your-api-key-here
```

### 3. 启动所有服务

```bash
# 返回项目根目录
cd ..

# 启动所有服务（数据库、后端、前端）
docker-compose up -d
```

### 4. 访问应用

- 前端：http://localhost:5173
- 后端 API：http://localhost:8000
- API 文档：http://localhost:8000/docs

### 5. 停止服务

```bash
docker-compose down
```

## 方式二：手动安装

### 1. 设置数据库

#### 安装 MySQL

根据您的操作系统安装 MySQL 8.0+

#### 创建数据库

```sql
CREATE DATABASE travel_planner CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'travel_user'@'localhost' IDENTIFIED BY 'travel_pass';
GRANT ALL PRIVILEGES ON travel_planner.* TO 'travel_user'@'localhost';
FLUSH PRIVILEGES;
```

### 2. 后端设置

```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入配置信息

# 初始化数据库（自动创建表）
# 应用会在启动时自动创建表

# 启动后端服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端将在 http://localhost:8000 运行

### 3. 前端设置

打开新的终端窗口：

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端将在 http://localhost:5173 运行

### 4. 访问应用

在浏览器中打开 http://localhost:5173

## 首次使用

### 1. 注册账号

- 点击"立即注册"
- 填写邮箱、用户名和密码
- 点击"注册"按钮

### 2. 创建旅行计划

#### 使用语音输入（推荐）

1. 点击"创建新旅行"
2. 在"语音输入"标签页，点击"语音输入"按钮
3. 说出您的旅行需求，例如：
   - "我想去日本，5天，预算1万元，喜欢美食和动漫，带孩子"
   - "计划去北京旅游，3天，预算5000元，喜欢历史文化"
4. 系统会自动识别并填充表单
5. 检查并调整信息
6. 点击"AI 生成行程"

#### 使用文字输入

1. 点击"创建新旅行"
2. 在"文字输入"标签页，输入您的需求
3. 点击"解析需求"自动填充表单
4. 或直接手动填写表单
5. 点击"AI 生成行程"

### 3. 查看行程详情

- 在行程列表中点击"查看详情"
- 查看 AI 生成的详细行程安排
- 查看每日活动、景点、餐厅推荐
- 查看预算分解

### 4. 管理费用

#### 添加费用记录

1. 进入"费用管理"页面
2. 点击"添加费用"
3. 填写费用信息或使用语音输入
4. 点击"确定"

#### 查看预算分析

- 查看总预算、已支出、剩余金额
- 查看支出分类统计
- 查看预算使用率

## 常见问题

### 1. 语音识别不工作

**问题**：点击"语音输入"按钮没有反应

**解决方案**：
- 确保使用 Chrome、Edge 或其他支持 Web Speech API 的浏览器
- 检查浏览器是否授予了麦克风权限
- 确保使用 HTTPS 或 localhost（语音 API 要求）

### 2. AI 生成行程失败

**问题**：点击"AI 生成行程"后显示错误

**解决方案**：
- 检查通义千问 API Key 是否正确配置
- 检查网络连接是否正常
- 查看后端日志获取详细错误信息
- 确认 API Key 是否有足够的配额

### 3. 数据库连接失败

**问题**：后端启动时报错 "数据库连接失败"

**解决方案**：
- 确认 MySQL 服务已启动
- 检查 `.env` 中的数据库配置是否正确
- 确认数据库用户权限
- 尝试手动连接数据库测试

### 4. 前端无法连接后端

**问题**：前端显示"网络错误"

**解决方案**：
- 确认后端服务已启动（http://localhost:8000）
- 检查 CORS 配置
- 清除浏览器缓存
- 查看浏览器控制台的网络请求

## 获取帮助

如遇到其他问题，请：

1. 查看日志文件
2. 检查 API 文档：http://localhost:8000/docs
3. 提交 Issue 到项目仓库

## 下一步

- 阅读完整文档了解更多功能
- 自定义配置和主题
- 部署到生产环境

祝您旅行愉快！ ✈️
