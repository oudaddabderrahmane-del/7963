Write-Host "============================================" -ForegroundColor Cyan
Write-Host "7963 Platform - Windows Installation Script" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

function Install-Packages {
    Write-Host ">>> Installing Python packages..." -ForegroundColor Yellow

    python -m venv venv
    & .\venv\Scripts\Activate.ps1

    pip install --upgrade pip setuptools wheel

    pip install --no-cache-dir `
        fastapi==0.104.1 `
        uvicorn[standard]==0.24.0 `
        sqlalchemy==2.0.23 `
        asyncpg==0.29.0 `
        redis==5.0.1 `
        elasticsearch[async]==8.11.0 `
        aioredis==2.0.1 `
        aiofiles==23.2.1 `
        aiohttp==3.9.1 `
        orjson==3.9.10 `
        msgpack==1.0.7 `
        pandas==2.1.4 `
        numpy==1.26.2 `
        pyarrow==14.0.1 `
        lz4==4.3.2 `
        zstandard==0.22.0 `
        gunicorn==21.2.0 `
        httptools==0.6.1 `
        uvloop==0.19.0 `
        celery==5.3.4 `
        flower==2.0.0 `
        sentence-transformers==2.2.2 `
        scikit-learn==1.3.2 `
        scipy==1.11.4 `
        pydantic-settings==2.1.0 `
        python-multipart==0.0.6 `
        python-dotenv==1.0.0 `
        pyyaml==6.0.1 `
        tqdm==4.66.1 `
        colorama==0.4.6

    Write-Host ">>> Installing PyTorch (CPU)..." -ForegroundColor Yellow
    pip install --no-cache-dir torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

    Write-Host ">>> Installing FAISS (CPU)..." -ForegroundColor Yellow
    pip install --no-cache-dir faiss-cpu==1.7.4
}

function Setup-Docker {
    Write-Host ">>> Docker setup (if available)..." -ForegroundColor Yellow
    $docker = Get-Command docker -ErrorAction SilentlyContinue
    if (-not $docker) {
        Write-Host "Docker not found. Please install Docker Desktop from https://www.docker.com/products/docker-desktop/" -ForegroundColor Red
    } else {
        Write-Host "Docker found!" -ForegroundColor Green
    }
}

function Setup-Redis {
    Write-Host ">>> Setting up Redis via Docker..." -ForegroundColor Yellow
    docker run -d `
        --name redis-7963 `
        --restart always `
        -p 6379:6379 `
        -v redis-data:/data `
        redis:7-alpine `
        redis-server --save 60 1000 --appendonly yes --maxmemory 2gb --maxmemory-policy allkeys-lru
}

function Setup-Elasticsearch {
    Write-Host ">>> Setting up Elasticsearch via Docker..." -ForegroundColor Yellow
    docker run -d `
        --name es-7963 `
        --restart always `
        -p 9200:9200 `
        -p 9300:9300 `
        -e "discovery.type=single-node" `
        -e "ES_JAVA_OPTS=-Xms2g -Xmx2g" `
        -e "xpack.security.enabled=false" `
        -e "cluster.name=7963-cluster" `
        -v es-data:/usr/share/elasticsearch/data `
        docker.elastic.co/elasticsearch/elasticsearch:8.11.0
}

function Setup-PostgreSQL {
    Write-Host ">>> Setting up PostgreSQL via Docker..." -ForegroundColor Yellow
    docker run -d `
        --name pg-7963 `
        --restart always `
        -p 5432:5432 `
        -e POSTGRES_DB=seven963 `
        -e POSTGRES_USER=postgres `
        -e POSTGRES_PASSWORD=postgres `
        -v pg-data:/var/lib/postgresql/data `
        postgres:16-alpine `
        -c shared_buffers=1GB `
        -c effective_cache_size=3GB `
        -c maintenance_work_mem=256MB `
        -c max_connections=200
}

function Setup-RabbitMQ {
    Write-Host ">>> Setting up RabbitMQ via Docker..." -ForegroundColor Yellow
    docker run -d `
        --name rmq-7963 `
        --restart always `
        -p 5672:5672 `
        -p 15672:15672 `
        -e RABBITMQ_DEFAULT_USER=guest `
        -e RABBITMQ_DEFAULT_PASS=guest `
        rabbitmq:3-management-alpine
}

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "Starting Installation..." -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

Install-Packages
Setup-Docker
Setup-Redis
Setup-Elasticsearch
Setup-PostgreSQL
Setup-RabbitMQ

Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "Installation Complete!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "Start the platform:" -ForegroundColor White
Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "  python -m app.main" -ForegroundColor Gray
Write-Host ""
Write-Host "Start workers:" -ForegroundColor White
Write-Host "  celery -A app.workers.celery_app worker -l info -Q default,high_priority,bulk_import,indexing,cache_warm,ai_tasks,telemetry" -ForegroundColor Gray
Write-Host ""
Write-Host "Start flower:" -ForegroundColor White
Write-Host "  celery -A app.workers.celery_app flower --port=5555" -ForegroundColor Gray
