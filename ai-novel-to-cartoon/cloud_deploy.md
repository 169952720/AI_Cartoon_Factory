
# AI漫剧生成系统 - 云部署指南

## Docker部署

### 1. 本地Docker构建运行

```bash
# 构建镜像
docker build -t ai-cartoon-factory .

# 运行容器
docker run -d \
  -p 8501:8501 \
  -v $(pwd)/assets:/app/assets \
  --name ai-cartoon \
  ai-cartoon-factory
```

### 2. 使用Docker Compose

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

## 云平台部署

### AWS部署

#### 使用EC2

1. 启动EC2实例（推荐t3.large或更高配置）
2. 安装Docker和Docker Compose
3. 上传代码到EC2
4. 运行docker-compose up -d

#### 使用ECS/Fargate

1. 创建ECR仓库并推送镜像
2. 创建Task Definition
3. 创建ECS Service
4. 配置ALB负载均衡

### 阿里云部署

#### 使用ECS

1. 创建容器镜像服务（ACR）
2. 推送Docker镜像
3. 创建ECS集群和服务
4. 配置SLB负载均衡

#### 使用函数计算（FC）

对于无服务器场景，可以使用函数计算：
- API网关 + 函数计算处理请求
- OSS存储生成的视频和图片
- Redis缓存中间结果

### 腾讯云部署

#### 使用云容器服务（TKE）

1. 创建容器镜像服务（TCR）
2. 推送Docker镜像
3. 创建TKE集群
4. 部署Workload和Service

### Google Cloud Platform

#### 使用Cloud Run

```bash
# 构建并推送到GCR
gcloud builds submit --tag gcr.io/[PROJECT_ID]/ai-cartoon-factory

# 部署到Cloud Run
gcloud run deploy ai-cartoon-factory \
  --image gcr.io/[PROJECT_ID]/ai-cartoon-factory \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2
```

### Heroku部署

1. 创建Heroku app
2. 使用heroku.yml配置
3. 推送代码到Heroku

```bash
heroku create ai-cartoon-factory
git push heroku main
```

## Kubernetes部署

### 基本部署

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-cartoon-factory
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ai-cartoon-factory
  template:
    metadata:
      labels:
        app: ai-cartoon-factory
    spec:
      containers:
      - name: ai-cartoon-factory
        image: your-registry/ai-cartoon-factory:latest
        ports:
        - containerPort: 8501
        resources:
          requests:
            cpu: "1"
            memory: "2Gi"
          limits:
            cpu: "2"
            memory: "4Gi"
        volumeMounts:
        - name: assets
          mountPath: /app/assets
      volumes:
      - name: assets
        persistentVolumeClaim:
          claimName: ai-cartoon-assets
---
apiVersion: v1
kind: Service
metadata:
  name: ai-cartoon-factory
spec:
  selector:
    app: ai-cartoon-factory
  ports:
  - port: 80
    targetPort: 8501
  type: LoadBalancer
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: ai-cartoon-assets
spec:
  accessModes:
    - ReadWriteMany
  resources:
    requests:
      storage: 100Gi
```

## 配置优化

### 环境变量

创建`.env`文件：

```env
# Streamlit配置
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=0.0.0.0

# Redis配置
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0

# AI API配置
DOUBAO_API_KEY=your_doubao_api_key
JIMENG_API_KEY=your_jimeng_api_key

# 存储配置
ASSETS_DIR=/app/assets
CACHE_DIR=/app/assets/cache

# 性能配置
MAX_WORKERS=4
ENABLE_PARALLEL_PROCESSING=true
```

### 资源限制

根据实际需求调整容器资源：
- 开发环境：1 CPU, 2GB RAM
- 生产环境：2-4 CPU, 4-8GB RAM
- 大规模生成：8+ CPU, 16+GB RAM

## 监控和日志

### 日志收集

使用ELK Stack或云平台日志服务：
- AWS CloudWatch
- 阿里云日志服务
- GCP Cloud Logging

### 性能监控

- Prometheus + Grafana
- 云平台监控服务
- Streamlit内置监控

## 安全建议

1. 使用HTTPS
2. 配置身份认证
3. 限制API访问频率
4. 定期备份数据
5. 及时更新依赖包
6. 使用私有容器镜像仓库
