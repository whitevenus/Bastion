# ---------- 构建阶段（stage 1）----------
    FROM registry.cn-hangzhou.aliyuncs.com/bds/nodejs:22-alpine AS builder

    # 设置工作目录
    WORKDIR /app
    
    # 仅复制 package* 先安装依赖，利用 Docker layer cache
    COPY package*.json pnpm-lock.yaml* yarn.lock* ./
    
    # 推荐使用 pnpm / yarn 如果你习惯；此处用 npm
    RUN npm ci --prefer-offline --no-audit --progress=false
    
    # 复制其余源代码并构建
    COPY . .
    # Vue 3 默认 build 输出到 dist/
    RUN npm run build
    
    # ---------- 运行阶段（stage 2）----------
    FROM registry.cn-hangzhou.aliyuncs.com/bds/nginx:1.25-alpine
    
    # 删除默认站点并拷贝自己生成的静态资源
    RUN rm -rf /usr/share/nginx/html/*
    COPY --from=builder /app/dist /usr/share/nginx/html
    
    # 可选：自定义 Nginx 配置（gzip、缓存、SPA history 模式等）
    # COPY nginx.conf /etc/nginx/nginx.conf
    
    # 容器启动时直接运行 Nginx
    EXPOSE 80
    CMD ["nginx", "-g", "daemon off;"]
    