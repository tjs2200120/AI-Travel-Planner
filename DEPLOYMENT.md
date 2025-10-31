# 部署指南

本文档提供将 AI 旅行规划师部署到生产环境的详细步骤。

## 部署架构

```
┌─────────────┐
│   Nginx     │ ← 反向代理 & 静态文件服务
└──────┬──────┘
       │
       ├─────────┐
       │         │
┌──────▼──────┐ ┌▼──────────┐
│   Frontend  │ │  Backend  │
│  (Vue SPA)  │ │ (FastAPI) │
└─────────────┘ └─────┬─────┘
                      │
                ┌─────▼──────┐
                │   MySQL    │
                └────────────┘
```

## 部署方式

### 方式一：使用 Docker Compose（推荐）

#### 1. 准备服务器

- Ubuntu 20.04+ / CentOS 8+ 或其他 Linux 发行版
- 至少 2GB RAM
- 20GB 硬盘空间
- 安装 Docker 和 Docker Compose

#### 2. 安装 Docker

```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# 安装 Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

#### 3. 克隆项目

```bash
git clone <your-repo-url>
cd AI-Travel-Planner
```

#### 4. 配置环境变量

```bash
cd backend
cp .env.example .env
```

编辑 `.env` 文件：

```env
# 生产环境配置
DATABASE_URL=mysql+pymysql://travel_user:YOUR_SECURE_PASSWORD@mysql:3306/travel_planner

# 生成强密钥
SECRET_KEY=YOUR_SECURE_SECRET_KEY_HERE

# 通义千问 API
DASHSCOPE_API_KEY=your-api-key

# CORS (添加您的域名)
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# 生产环境
DEBUG=False
```

#### 5. 修改 docker-compose.yml

```yaml
version: '3.8'

services:
  mysql:
    image: mysql:8.0
    container_name: travel_planner_db
    restart: always
    environment:
      MYSQL_ROOT_PASSWORD: YOUR_SECURE_ROOT_PASSWORD
      MYSQL_DATABASE: travel_planner
      MYSQL_USER: travel_user
      MYSQL_PASSWORD: YOUR_SECURE_PASSWORD
    volumes:
      - mysql_data:/var/lib/mysql
    networks:
      - travel_network

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: travel_planner_backend
    restart: always
    environment:
      - DATABASE_URL=mysql+pymysql://travel_user:YOUR_SECURE_PASSWORD@mysql:3306/travel_planner
      - SECRET_KEY=${SECRET_KEY}
      - DASHSCOPE_API_KEY=${DASHSCOPE_API_KEY}
    depends_on:
      - mysql
    networks:
      - travel_network

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.prod
    container_name: travel_planner_frontend
    restart: always
    depends_on:
      - backend
    networks:
      - travel_network

  nginx:
    image: nginx:alpine
    container_name: travel_planner_nginx
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl  # SSL 证书
    depends_on:
      - frontend
      - backend
    networks:
      - travel_network

volumes:
  mysql_data:

networks:
  travel_network:
    driver: bridge
```

#### 6. 创建生产环境 Dockerfile

创建 `frontend/Dockerfile.prod`:

```dockerfile
FROM node:18-alpine as build

WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

#### 7. 配置 Nginx

创建 `nginx.conf`:

```nginx
events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    upstream backend {
        server backend:8000;
    }

    server {
        listen 80;
        server_name yourdomain.com www.yourdomain.com;

        # 重定向到 HTTPS（如果有 SSL）
        # return 301 https://$server_name$request_uri;

        # 前端
        location / {
            proxy_pass http://frontend:80;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }

        # API
        location /api {
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # API 文档
        location /docs {
            proxy_pass http://backend;
        }

        location /redoc {
            proxy_pass http://backend;
        }
    }

    # HTTPS 配置（可选）
    # server {
    #     listen 443 ssl http2;
    #     server_name yourdomain.com www.yourdomain.com;
    #
    #     ssl_certificate /etc/nginx/ssl/cert.pem;
    #     ssl_certificate_key /etc/nginx/ssl/key.pem;
    #
    #     # 其他配置同上...
    # }
}
```

#### 8. 启动服务

```bash
# 构建并启动
docker-compose up -d --build

# 查看日志
docker-compose logs -f

# 检查状态
docker-compose ps
```

#### 9. 设置 SSL（可选但推荐）

使用 Let's Encrypt 免费 SSL 证书：

```bash
# 安装 certbot
sudo apt-get install certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# 自动续期
sudo certbot renew --dry-run
```

### 方式二：传统部署

#### 1. 后端部署

```bash
# 安装 Python 依赖
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env

# 使用 Gunicorn 运行
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

#### 2. 前端部署

```bash
cd frontend
npm install
npm run build

# 构建产物在 dist 目录
# 将 dist 目录内容部署到 Nginx
```

#### 3. 配置 Nginx

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    root /var/www/travel-planner/frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### 4. 设置系统服务

创建 `/etc/systemd/system/travel-planner.service`:

```ini
[Unit]
Description=AI Travel Planner Backend
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/travel-planner/backend
Environment="PATH=/var/www/travel-planner/backend/venv/bin"
ExecStart=/var/www/travel-planner/backend/venv/bin/gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl start travel-planner
sudo systemctl enable travel-planner
```

## 数据库备份

### 自动备份脚本

创建 `backup.sh`:

```bash
#!/bin/bash

BACKUP_DIR="/var/backups/travel-planner"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/backup_$DATE.sql"

mkdir -p $BACKUP_DIR

# 备份数据库
docker exec travel_planner_db mysqldump -u root -p$MYSQL_ROOT_PASSWORD travel_planner > $BACKUP_FILE

# 压缩
gzip $BACKUP_FILE

# 删除 7 天前的备份
find $BACKUP_DIR -name "backup_*.sql.gz" -mtime +7 -delete

echo "Backup completed: $BACKUP_FILE.gz"
```

### 设置定时任务

```bash
# 编辑 crontab
crontab -e

# 每天凌晨 2 点备份
0 2 * * * /path/to/backup.sh
```

## 监控和日志

### 查看日志

```bash
# Docker 日志
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f mysql

# 系统服务日志
journalctl -u travel-planner -f
```

### 性能监控

使用工具如：
- Prometheus + Grafana
- New Relic
- DataDog

## 安全建议

1. **使用强密码**
   - 数据库密码
   - JWT Secret Key

2. **启用 HTTPS**
   - 使用 Let's Encrypt 免费证书
   - 配置 SSL/TLS

3. **配置防火墙**
   ```bash
   sudo ufw allow 80/tcp
   sudo ufw allow 443/tcp
   sudo ufw enable
   ```

4. **定期更新**
   - 更新系统包
   - 更新 Docker 镜像
   - 更新依赖包

5. **限制 API 访问**
   - 配置 Rate Limiting
   - 使用 API Key 验证

## 性能优化

1. **启用缓存**
   - 使用 Redis 缓存频繁查询
   - 启用浏览器缓存

2. **数据库优化**
   - 添加索引
   - 配置连接池
   - 定期清理旧数据

3. **CDN**
   - 使用 CDN 加速静态资源
   - 图片压缩和优化

4. **负载均衡**
   - 多实例部署
   - 使用 Nginx 负载均衡

## 故障排查

### 服务无法启动

```bash
# 检查端口占用
sudo netstat -tlnp | grep :8000

# 检查 Docker 容器状态
docker ps -a

# 查看详细错误
docker logs travel_planner_backend
```

### 数据库连接失败

```bash
# 进入数据库容器
docker exec -it travel_planner_db mysql -u root -p

# 测试连接
mysql -h localhost -u travel_user -p travel_planner
```

## 回滚

```bash
# 停止当前版本
docker-compose down

# 切换到旧版本
git checkout <previous-tag>

# 重新启动
docker-compose up -d
```

## 扩展阅读

- [FastAPI 部署文档](https://fastapi.tiangolo.com/deployment/)
- [Vue.js 生产部署](https://vuejs.org/guide/best-practices/production-deployment.html)
- [Docker 最佳实践](https://docs.docker.com/develop/dev-best-practices/)
