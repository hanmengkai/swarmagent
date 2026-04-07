# SwarmAgent Dockerfile
# 多阶段构建，优化镜像大小

# ── 构建阶段 ─────────────────────────────────────────────────────────
FROM python:3.11-slim as builder

WORKDIR /app

# 安装构建依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 安装 Python 依赖
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# ── 运行阶段 ─────────────────────────────────────────────────────────
FROM python:3.11-slim

WORKDIR /app

# 安装运行时依赖（Playwright 浏览器）
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    gnupg \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && rm -rf /var/lib/apt/lists/*

# 复制构建阶段的依赖
COPY --from=builder /root/.local /root/.local

# 复制应用代码
COPY . .

# 环境变量
ENV PATH=/root/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    MODEL_PROVIDER=dashscope \
    WORKSPACE_ROOT=/app/workspace

# 创建工作目录
RUN mkdir -p /app/workspace /app/sessions

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["python", "main.py"]
