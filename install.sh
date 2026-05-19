#!/bin/bash
set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}🚀 7963 Platform Installation Script${NC}\n"

# Check dependencies
echo -e "${YELLOW}Checking dependencies...${NC}"
command -v python3 &> /dev/null || { echo -e "${RED}Python 3 is required${NC}"; exit 1; }
command -v npm &> /dev/null || { echo -e "${RED}Node.js and npm are required${NC}"; exit 1; }
command -v docker &> /dev/null || { echo -e "${RED}Docker is required${NC}"; exit 1; }
command -v docker-compose &> /dev/null || { echo -e "${RED}Docker Compose is required${NC}"; exit 1; }
echo -e "${GREEN}✓ All dependencies found${NC}\n"

# Create environment files
echo -e "${YELLOW}Creating environment files...${NC}"
cat > .env.backend << 'EOF'
# Backend Configuration
DEBUG=False
HOST=0.0.0.0
PORT=8000

# Database
DATABASE_URL=postgresql+asyncpg://7963_user:7963_password_secure@postgres:5432/7963_db

# Redis
REDIS_URL=redis://:7963_redis_password@redis:6379/0

# Elasticsearch
ELASTICSEARCH_HOST=elasticsearch
ELASTICSEARCH_PORT=9200

# JWT
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
ALLOWED_ORIGINS=["http://localhost:3000","http://localhost:8000"]

# Logging
LOG_LEVEL=INFO
EOF

cat > .env.frontend << 'EOF'
# Frontend Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
NODE_ENV=development
EOF

echo -e "${GREEN}✓ Environment files created${NC}\n"

# Install backend dependencies
echo -e "${YELLOW}Installing backend dependencies...${NC}"
cd backend/fastapi
pip3 install -r requirements.txt
cd ../../
echo -e "${GREEN}✓ Backend dependencies installed${NC}\n"

# Install frontend dependencies
echo -e "${YELLOW}Installing frontend dependencies...${NC}"
cd frontend
npm install
cd ../
echo -e "${GREEN}✓ Frontend dependencies installed${NC}\n"

# Start Docker services
echo -e "${YELLOW}Starting Docker services...${NC}"
docker-compose up -d

echo -e "${YELLOW}Waiting for services to be healthy...${NC}"
sleep 10

# Run database migrations
echo -e "${YELLOW}Running database migrations...${NC}"
docker-compose exec -T postgres psql -U 7963_user -d 7963_db -f /docker-entrypoint-initdb.d/01-init.sql

echo -e "${GREEN}✓ Database initialized${NC}\n"

# Summary
echo -e "${GREEN}✅ Installation complete!${NC}\n"
echo -e "${YELLOW}Services:${NC}"
echo "  - Frontend: http://localhost:3000"
echo "  - Backend API: http://localhost:8000"
echo "  - Nginx: http://localhost"
echo "  - PostgreSQL: localhost:5432"
echo "  - Redis: localhost:6379"
echo "  - Elasticsearch: http://localhost:9200\n"

echo -e "${YELLOW}Next steps:${NC}"
echo "  1. Update .env.backend with your actual SECRET_KEY"
echo "  2. Access http://localhost:3000 in your browser"
echo "  3. Create an account and start using the platform\n"

echo -e "${YELLOW}Useful commands:${NC}"
echo "  - View logs: docker-compose logs -f"
echo "  - Stop services: docker-compose down"
echo "  - Restart services: docker-compose restart"
