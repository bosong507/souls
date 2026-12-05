# ============================================================
# 虚拟全息系统 · 生产镜像
# 用法：
#   docker build -t virtual-holo .
#   docker run -p 8000:8000 -e SEED_ON_START=1 virtual-holo
# ============================================================
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8000 \
    SEED_ON_START=1 \
    FLASK_DEBUG=False

WORKDIR /app

# 先装依赖，利用 Docker 层缓存
COPY house/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# 再拷代码（*.db / .env 由 .dockerignore 排除，首次启动自动建库）
COPY house/ ./

EXPOSE 8000

# --preload：在 master 进程里先执行一次 init_db，避免多 worker 并发建表
CMD ["sh", "-c", "gunicorn -b 0.0.0.0:${PORT} --preload -w 2 --threads 4 --timeout 120 wsgi:app"]
