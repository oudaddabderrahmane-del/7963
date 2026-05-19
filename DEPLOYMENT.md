# 7963 Platform - Deployment Guide

## Development Environment

### Using Docker Compose (Recommended)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild images
docker-compose build --no-cache

# Check service status
docker-compose ps
```

## Production Deployment

### Prerequisites
- Linux server (Ubuntu 22.04 or similar)
- Docker & Docker Compose
- Domain name
- SSL certificate (Let's Encrypt or commercial)
- SSH access to server

### Step 1: Server Setup

```bash
# Update system
sudo apt update
sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker
```

### Step 2: Clone Repository

```bash
# Clone repository
git clone <repository-url> /opt/7963
cd /opt/7963

# Create environment files
cp .env.example .env.backend
cp .env.example .env.frontend
```

### Step 3: Configure Environment

Edit `.env.backend`:
```env
DEBUG=False
SECRET_KEY=your-secure-random-key-here
DATABASE_URL=postgresql+asyncpg://user:strong-password@postgres:5432/7963_db
REDIS_URL=redis://:strong-password@redis:6379/0
ALLOWED_ORIGINS=["https://7963.com","https://www.7963.com","https://api.7963.com"]
```

Edit `.env.frontend`:
```env
NEXT_PUBLIC_API_URL=https://api.7963.com/api/v1
NODE_ENV=production
```

### Step 4: Configure Nginx SSL

```bash
# Create SSL directory
mkdir -p /etc/nginx/ssl

# Copy SSL certificates (or generate with Let's Encrypt)
sudo certbot certonly --standalone -d 7963.com -d www.7963.com -d api.7963.com

# Update nginx config with SSL paths
# Edit devops/nginx/conf.d/ssl.conf
```

### Step 5: Start Services

```bash
# Build and start services
docker-compose up -d --build

# Wait for services to be healthy
docker-compose ps

# Check logs
docker-compose logs -f
```

### Step 6: Initialize Database

```bash
# Run database migrations
docker-compose exec postgres psql -U 7963_user -d 7963_db -f /docker-entrypoint-initdb.d/01-init.sql

# Create admin user (in FastAPI shell)
docker-compose exec fastapi python
# Then in Python shell:
# from app.services.user_service import UserService
# from app.core.database import AsyncSessionLocal
# (create admin user)
```

## Monitoring & Maintenance

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f fastapi
docker-compose logs -f frontend
docker-compose logs -f postgres
```

### Database Backup

```bash
# Create backup
docker-compose exec postgres pg_dump -U 7963_user 7963_db > backup_$(date +%Y%m%d_%H%M%S).sql

# Restore backup
docker-compose exec -T postgres psql -U 7963_user 7963_db < backup.sql
```

### Database Maintenance

```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U 7963_user -d 7963_db

# In psql:
# VACUUM;  -- Reclaim space
# ANALYZE; -- Update statistics
# REINDEX; -- Rebuild indexes
```

### Health Checks

```bash
# Check service health
curl http://localhost:8000/health
curl http://localhost/health

# Check database
docker-compose exec postgres pg_isready

# Check Redis
docker-compose exec redis redis-cli ping

# Check Elasticsearch
curl http://localhost:9200
```

## Scaling

### Horizontal Scaling

```yaml
# Update docker-compose.yml for multiple instances
services:
  fastapi:
    deploy:
      replicas: 3
  frontend:
    deploy:
      replicas: 2
```

### Load Balancing

Configure Nginx upstream:
```nginx
upstream fastapi_backend {
    least_conn;
    server fastapi:8000;
    server fastapi:8001;
    server fastapi:8002;
}
```

## Performance Optimization

### Redis Caching
- Cache frequently accessed data
- Set appropriate TTL values
- Monitor cache hit rates

### Database Optimization
- Create proper indexes
- Use connection pooling
- Regular VACUUM and ANALYZE

### Frontend Optimization
- Enable gzip compression
- Optimize images
- Code splitting
- Lazy loading

## Security Hardening

### Nginx Security Headers
```nginx
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "no-referrer-when-downgrade" always;
add_header Content-Security-Policy "default-src 'self'" always;
```

### Database Security
- Use strong passwords
- Restrict network access
- Regular backups
- Encryption at rest

### Application Security
- Keep dependencies updated
- Use HTTPS only
- Implement rate limiting
- Regular security audits

## Troubleshooting

### Services Won't Start
```bash
# Check logs
docker-compose logs fastapi

# Check Docker disk space
docker system df

# Clean up Docker
docker system prune -a

# Rebuild images
docker-compose build --no-cache
```

### Database Connection Issues
```bash
# Test connection
docker-compose exec fastapi python
from app.core.database import engine
# await engine.connect()

# Check database logs
docker-compose logs postgres
```

### Performance Issues
```bash
# Monitor resource usage
docker stats

# Check slowest queries
docker-compose exec postgres psql -U 7963_user -d 7963_db
# SELECT * FROM pg_stat_statements ORDER BY mean_exec_time DESC;
```

## Backup & Recovery

### Automated Backups
```bash
#!/bin/bash
# backup.sh
BACKUP_DIR="/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

docker-compose exec -T postgres pg_dump -U 7963_user 7963_db > "$BACKUP_DIR/db_$TIMESTAMP.sql"
docker run --volumes-from 7963_postgres --rm -v "$BACKUP_DIR:/backup" postgres tar czf /backup/postgres_$TIMESTAMP.tar.gz /var/lib/postgresql/data
```

### Disaster Recovery
```bash
# Restore from backup
docker-compose down
docker-compose up -d postgres
docker-compose exec -T postgres psql -U 7963_user 7963_db < backup.sql
docker-compose up -d
```

## CI/CD Integration

### GitHub Actions Example
```yaml
name: Deploy to Production

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy
        run: |
          ssh user@server.com 'cd /opt/7963 && git pull && docker-compose up -d --build'
```

## Support & Help

For deployment issues:
1. Check logs: `docker-compose logs -f`
2. Review configuration files
3. Test individual services
4. Check network connectivity
5. Contact support

For more information:
- API Documentation: `/api/v1/docs`
- GitHub Issues: [Issues Page](https://github.com/7963/platform/issues)
- Documentation: [Docs](https://docs.7963.com)
