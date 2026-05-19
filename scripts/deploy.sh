#!/usr/bin/env bash
set -euo pipefail

# 7963 Platform - Production Deployment Script
# Usage: ./scripts/deploy.sh [--prod|--staging]

MODE="${1:---staging}"
COMPOSE_FILE="docker-compose.yml"
PROFILE="staging"

if [ "$MODE" == "--prod" ]; then
  PROFILE="production"
fi

echo "🔧 Deploying 7963 Platform [$PROFILE]..."

# 1. Check prerequisites
command -v docker &>/dev/null || { echo "❌ Docker required"; exit 1; }
command -v docker-compose &>/dev/null || { echo "❌ docker-compose required"; exit 1; }

# 2. Pull latest images
echo "📦 Pulling images..."
docker-compose -f "$COMPOSE_FILE" pull

# 3. Build services
echo "🏗️  Building services..."
docker-compose -f "$COMPOSE_FILE" build

# 4. Start infrastructure first
echo "🚀 Starting infrastructure (postgres, redis, elasticsearch)..."
docker-compose -f "$COMPOSE_FILE" up -d postgres redis elasticsearch

# 5. Wait for postgres
echo "⏳ Waiting for postgres..."
until docker-compose -f "$COMPOSE_FILE" exec -T postgres pg_isready -U postgres -d seven963 2>/dev/null; do
  sleep 2
done
echo "✅ Postgres ready"

# 6. Start backend and database service
echo "🚀 Starting backend services..."
docker-compose -f "$COMPOSE_FILE" up -d backend database-service

# 7. Start workers
echo "🚀 Starting workers..."
docker-compose -f "$COMPOSE_FILE" up -d database-worker database-beat

# 8. Start frontend last
echo "🚀 Starting frontend..."
docker-compose -f "$COMPOSE_FILE" up -d frontend

# 9. Health check
echo "🏥 Running health checks..."
sleep 5

check_health() {
  local name=$1
  local url=$2
  if curl -sf "$url" > /dev/null 2>&1; then
    echo "✅ $name healthy"
  else
    echo "⚠️  $name health check failed"
  fi
}

check_health "Backend" "http://localhost:8000/"
check_health "Frontend" "http://localhost:3000"
check_health "Database Service" "http://localhost:8013/health"

echo ""
echo "🎉 7963 Platform deployed successfully!"
echo "   Frontend:  http://localhost:3000"
echo "   Backend:   http://localhost:8000"
echo "   Database:  http://localhost:8013"
echo "   Docs:      http://localhost:8000/api/v1/docs"
