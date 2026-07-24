# -----------------------------------------------------------------------------
# Base Image
# -----------------------------------------------------------------------------
FROM nvidia/cuda:12.3.2-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app \
    UV_LINK_MODE=copy

WORKDIR /app

# -----------------------------------------------------------------------------
# Install Python 3.12
# -----------------------------------------------------------------------------
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        software-properties-common \
        curl \
        ca-certificates \
        libglib2.0-0 \
        libgl1 \
        libxcb1 && \
    add-apt-repository ppa:deadsnakes/ppa && \
    apt-get update && \
    apt-get install -y --no-install-recommends \
        python3.12 \
        python3.12-venv \
        python3.12-dev && \
    update-alternatives \
        --install /usr/bin/python3 python3 /usr/bin/python3.12 1 && \
    python3 -m ensurepip --upgrade && \
    python3 -m pip install --no-cache-dir --upgrade pip uv && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# -----------------------------------------------------------------------------
# Install dependencies first (better Docker cache)
# -----------------------------------------------------------------------------
COPY pyproject.toml uv.lock ./

RUN uv sync \
    --frozen \
    --no-dev && \
    rm -rf /root/.cache

# -----------------------------------------------------------------------------
# Copy application
# -----------------------------------------------------------------------------
COPY . .

EXPOSE 8080

CMD ["uv","run","uvicorn","src.main:app","--host","0.0.0.0","--port","8080","--reload"]