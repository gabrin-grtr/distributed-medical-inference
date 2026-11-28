# ==============================================================================
# AI Cubes — Distributed Inference Cluster Container
# Multi-Language Runtime: Python 3, C++17 (OpenMP), Go 1.22, Rust 2021, Java 17
# Integrated Middleware: RabbitMQ Message Broker
# ==============================================================================

FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV PORT=8080
ENV RABBITMQ_HOST=127.0.0.1
ENV RABBITMQ_PORT=5672

WORKDIR /app

# 1. Install system toolchains for all 5 languages and RabbitMQ
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    python3-dev \
    build-essential \
    g++ \
    libgomp1 \
    golang-go \
    openjdk-17-jdk-headless \
    cargo \
    rustc \
    rabbitmq-server \
    sqlite3 \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# 2. Install Python runtime dependencies
COPY requirements.txt /app/
RUN pip3 install --no-cache-dir -r requirements.txt

# 3. Copy project source code (filtered via .dockerignore)
COPY . /app/

# 4. Pre-compile all native AI worker cubes during build
RUN echo "[-] Pre-compiling C++17 OpenMP AI Cube..." && \
    cd /app/pc3_distributed_system/workers/worker_ia_cube_cpp && \
    g++ -O3 -fopenmp cpp_worker_cube.cpp -o cpp_worker_cube && \
    chmod +x cpp_worker_cube

RUN echo "[-] Pre-compiling Go 1.22 Goroutines AI Cube..." && \
    cd /app/pc3_distributed_system/workers/worker_ia_cube_go && \
    go build -o go_worker_cube go_worker_cube.go && \
    chmod +x go_worker_cube

RUN echo "[-] Pre-compiling Java Virtual Threads AI Cube..." && \
    cd /app/pc3_distributed_system/workers/worker_ia_cube_java && \
    javac -d . JavaWorkerCube.java

RUN echo "[-] Pre-compiling Rust 2021 Threaded AI Cube..." && \
    cd /app/pc3_distributed_system/workers/worker_ia_cube_rust && \
    rm -f Cargo.lock && \
    cargo build --release

# 5. Make entrypoint and scripts executable
RUN chmod +x /app/docker-entrypoint.sh /app/pc3_distributed_system/scripts/*.sh /app/deploy_cluster.sh

EXPOSE 8080 9000

ENTRYPOINT ["/app/docker-entrypoint.sh"]
