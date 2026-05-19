#!/usr/bin/env bash
set -euo pipefail

echo "============================================"
echo "7963 Platform - Enterprise Installation Script"
echo "============================================"

DISTRO=$(cat /etc/os-release | grep -oP '(?<=^ID=).+' | tr -d '"')
OS_VERSION=$(cat /etc/os-release | grep -oP '(?<=^VERSION_ID=).+' | tr -d '"')

echo "Detected: $DISTRO $OS_VERSION"

install_system_deps() {
    echo ">>> Installing system dependencies..."
    if [[ "$DISTRO" == "ubuntu" ]] || [[ "$DISTRO" == "debian" ]]; then
        sudo apt-get update -qq
        sudo apt-get install -y -qq \
            build-essential \
            python3-dev \
            python3-pip \
            python3-venv \
            curl \
            wget \
            git \
            htop \
            iotop \
            sysstat \
            linux-tools-common \
            linux-tools-generic \
            pkg-config \
            libssl-dev \
            libffi-dev \
            libpq-dev \
            libsnappy-dev \
            zlib1g-dev \
            libbz2-dev \
            liblz4-dev \
            libzstd-dev \
            libsystemd-dev
    elif [[ "$DISTRO" == "centos" ]] || [[ "$DISTRO" == "rhel" ]] || [[ "$DISTRO" == "fedora" ]]; then
        sudo yum install -y \
            gcc \
            gcc-c++ \
            make \
            python3-devel \
            python3-pip \
            curl \
            wget \
            git \
            htop \
            sysstat \
            openssl-devel \
            libffi-devel \
            postgresql-devel \
            snappy-devel \
            zlib-devel \
            bzip2-devel \
            lz4-devel \
            libzstd-devel \
            systemd-devel
            sudo yum groupinstall -y "Development Tools"
    fi
}

install_python_packages() {
    echo ">>> Creating Python virtual environment..."
    python3 -m venv venv
    source venv/bin/activate

    echo ">>> Upgrading pip..."
    pip install --upgrade pip setuptools wheel

    echo ">>> Installing core packages..."
    pip install --no-cache-dir \
        fastapi==0.104.1 \
        uvicorn[standard]==0.24.0 \
        sqlalchemy==2.0.23 \
        asyncpg==0.29.0 \
        redis==5.0.1 \
        elasticsearch[async]==8.11.0 \
        aioredis==2.0.1 \
        aiofiles==23.2.1 \
        aiohttp==3.9.1 \
        orjson==3.9.10 \
        msgpack==1.0.7 \
        pandas==2.1.4 \
        numpy==1.26.2 \
        pyarrow==14.0.1 \
        lz4==4.3.2 \
        zstandard==0.22.0

    echo ">>> Installing performance packages..."
    pip install --no-cache-dir \
        gunicorn==21.2.0 \
        httptools==0.6.1 \
        uvloop==0.19.0

    echo ">>> Installing worker packages..."
    pip install --no-cache-dir \
        celery==5.3.4 \
        flower==2.0.0

    echo ">>> Installing AI packages..."
    pip install --no-cache-dir \
        sentence-transformers==2.2.2 \
        faiss-cpu==1.7.4 \
        torch==2.1.1 --index-url https://download.pytorch.org/whl/cpu

    echo ">>> Installing ML packages..."
    pip install --no-cache-dir \
        scikit-learn==1.3.2 \
        scipy==1.11.4

    echo ">>> Installing utility packages..."
    pip install --no-cache-dir \
        pydantic-settings==2.1.0 \
        python-multipart==0.0.6 \
        python-dotenv==1.0.0 \
        pyyaml==6.0.1 \
        tqdm==4.66.1 \
        colorama==0.4.6
}

setup_docker() {
    echo ">>> Setting up Docker..."
    if ! command -v docker &> /dev/null; then
        curl -fsSL https://get.docker.com -o get-docker.sh
        sudo sh get-docker.sh
        sudo usermod -aG docker $USER
        rm get-docker.sh
    fi

    if ! command -v docker-compose &> /dev/null; then
        sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
        sudo chmod +x /usr/local/bin/docker-compose
    fi
}

setup_redis() {
    echo ">>> Setting up Redis..."
    if command -v docker &> /dev/null; then
        docker run -d \
            --name redis-7963 \
            --restart always \
            -p 6379:6379 \
            -v redis-data:/data \
            redis:7-alpine \
            redis-server \
                --save 60 1000 \
                --appendonly yes \
                --appendfsync everysec \
                --requirepass "" \
                --maxmemory 4gb \
                --maxmemory-policy allkeys-lru \
                --io-threads 4 \
                --io-threads-do-reads yes
    else
        sudo apt-get install -y redis-server
        sudo systemctl enable redis-server
        sudo systemctl start redis-server
    fi
}

setup_elasticsearch() {
    echo ">>> Setting up Elasticsearch..."
    docker run -d \
        --name es-7963 \
        --restart always \
        -p 9200:9200 \
        -p 9300:9300 \
        -e "discovery.type=single-node" \
        -e "ES_JAVA_OPTS=-Xms4g -Xmx4g" \
        -e "xpack.security.enabled=false" \
        -e "bootstrap.memory_lock=true" \
        -e "cluster.name=7963-cluster" \
        --ulimit memlock=-1:-1 \
        --ulimit nofile=65536:65536 \
        -v es-data:/usr/share/elasticsearch/data \
        docker.elastic.co/elasticsearch/elasticsearch:8.11.0
}

setup_postgresql() {
    echo ">>> Setting up PostgreSQL..."
    if command -v docker &> /dev/null; then
        docker run -d \
            --name pg-7963 \
            --restart always \
            -p 5432:5432 \
            -e POSTGRES_DB=seven963 \
            -e POSTGRES_USER=postgres \
            -e POSTGRES_PASSWORD=postgres \
            -v pg-data:/var/lib/postgresql/data \
            postgres:16-alpine \
            -c shared_buffers=2GB \
            -c effective_cache_size=6GB \
            -c maintenance_work_mem=512MB \
            -c checkpoint_completion_target=0.9 \
            -c wal_buffers=64MB \
            -c default_statistics_target=500 \
            -c random_page_cost=1.1 \
            -c effective_io_concurrency=200 \
            -c work_mem=64MB \
            -c min_wal_size=2GB \
            -c max_wal_size=8GB \
            -c max_connections=200
    else
        sudo apt-get install -y postgresql postgresql-contrib
        sudo systemctl enable postgresql
        sudo systemctl start postgresql
    fi
}

setup_rabbitmq() {
    echo ">>> Setting up RabbitMQ..."
    docker run -d \
        --name rmq-7963 \
        --restart always \
        -p 5672:5672 \
        -p 15672:15672 \
        -e RABBITMQ_DEFAULT_USER=guest \
        -e RABBITMQ_DEFAULT_PASS=guest \
        rabbitmq:3-management-alpine
}

tune_system() {
    echo ">>> Tuning system for performance..."
    # Increase file limits
    echo "* soft nofile 65536" | sudo tee -a /etc/security/limits.conf
    echo "* hard nofile 65536" | sudo tee -a /etc/security/limits.conf

    # TCP tuning
    echo "net.core.somaxconn = 65536" | sudo tee -a /etc/sysctl.conf
    echo "net.ipv4.tcp_max_syn_backlog = 65536" | sudo tee -a /etc/sysctl.conf
    echo "net.core.netdev_max_backlog = 65536" | sudo tee -a /etc/sysctl.conf
    echo "net.ipv4.tcp_slow_start_after_idle = 0" | sudo tee -a /etc/sysctl.conf
    echo "net.ipv4.tcp_fastopen = 3" | sudo tee -a /etc/sysctl.conf
    echo "net.ipv4.tcp_rmem = 4096 87380 16777216" | sudo tee -a /etc/sysctl.conf
    echo "net.ipv4.tcp_wmem = 4096 65536 16777216" | sudo tee -a /etc/sysctl.conf
    echo "net.ipv4.tcp_mtu_probing = 1" | sudo tee -a /etc/sysctl.conf

    # Virtual memory
    echo "vm.swappiness = 10" | sudo tee -a /etc/sysctl.conf
    echo "vm.dirty_ratio = 40" | sudo tee -a /etc/sysctl.conf
    echo "vm.dirty_background_ratio = 10" | sudo tee -a /etc/sysctl.conf
    echo "vm.max_map_count = 262144" | sudo tee -a /etc/sysctl.conf

    sudo sysctl -p

    # Disable THP for Elasticsearch
    echo never | sudo tee /sys/kernel/mm/transparent_hugepage/enabled
    echo "echo never > /sys/kernel/mm/transparent_hugepage/enabled" | sudo tee -a /etc/rc.local
}

echo "============================================"
echo "Starting Installation..."
echo "============================================"

install_system_deps
install_python_packages
setup_docker
setup_redis
setup_elasticsearch
setup_postgresql
setup_rabbitmq
tune_system

echo ""
echo "============================================"
echo "Installation Complete!"
echo "============================================"
echo ""
echo "Start the platform:"
echo "  source venv/bin/activate"
echo "  python -m app.main"
echo ""
echo "Or with gunicorn:"
echo "  gunicorn app.main:app \\
    --worker-class uvicorn.workers.UvicornWorker \\
    --bind 0.0.0.0:8000 \\
    --workers \$(nproc) \\
    --keep-alive 30 \\
    --max-requests 10000 \\
    --max-requests-jitter 1000 \\
    --timeout 120"
echo ""
echo "Start workers:"
echo "  celery -A app.workers.celery_app worker -l info -Q default,high_priority,bulk_import,indexing,cache_warm,ai_tasks,telemetry"
echo ""
echo "Start flower:"
echo "  celery -A app.workers.celery_app flower --port=5555"
