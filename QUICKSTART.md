# 7963 Platform - Quick Start Commands

## Installation

### Automatic Installation
```bash
# Linux/macOS
bash install.sh

# Windows
install.bat
```

### Manual Installation

#### Backend Setup
```bash
cd backend/fastapi
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

#### Frontend Setup
```bash
cd frontend
npm install
```

#### Start Services
```bash
# Docker Compose
docker-compose up -d

# Or manually:
# Terminal 1 - Backend
cd backend/fastapi
uvicorn main:app --reload

# Terminal 2 - Frontend
cd frontend
npm run dev

# Terminal 3 - Redis
redis-server

# Terminal 4 - PostgreSQL
# Start PostgreSQL service based on your system

# Terminal 5 - Elasticsearch
elasticsearch
```

## Useful Commands

### Docker Commands
```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f

# Stop specific service
docker-compose stop <service-name>

# Remove volumes (careful!)
docker-compose down -v

# Rebuild images
docker-compose build --no-cache

# Execute command in container
docker-compose exec <service> <command>
```

### Database Commands
```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U 7963_user -d 7963_db

# Backup database
docker-compose exec postgres pg_dump -U 7963_user 7963_db > backup.sql

# Restore database
docker-compose exec -T postgres psql -U 7963_user 7963_db < backup.sql

# Reset database
docker-compose exec postgres dropdb -U 7963_user 7963_db
docker-compose exec postgres createdb -U 7963_user 7963_db
```

### Redis Commands
```bash
# Connect to Redis
docker-compose exec redis redis-cli

# Flush cache (CAREFUL!)
# In redis-cli: FLUSHALL

# Check memory usage
# In redis-cli: INFO memory
```

### Python Backend Commands
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Run development server
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Run tests
pytest

# Code formatting
black app/
isort app/

# Type checking
mypy app/

# Linting
flake8 app/

# Generate requirements
pip freeze > requirements.txt
```

### Frontend Commands
```bash
# Install dependencies
npm install

# Development server
npm run dev

# Build production
npm run build

# Start production build
npm run start

# Linting
npm run lint

# Format code
npm run format

# Type checking
npm run type-check

# Run tests
npm test

# Generate coverage
npm run test:coverage
```

## Accessing Services

### Development URLs
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs (Swagger): http://localhost:8000/api/v1/docs
- API Docs (ReDoc): http://localhost:8000/api/v1/redoc
- PostgreSQL: localhost:5432
- Redis: localhost:6379
- Elasticsearch: http://localhost:9200

### Production URLs
- Frontend: https://7963.com
- Backend API: https://api.7963.com/api/v1
- API Docs: https://api.7963.com/api/v1/docs

## Testing

### Backend Tests
```bash
cd backend/fastapi

# Run all tests
pytest

# Run specific test file
pytest tests/test_auth.py

# Run with coverage
pytest --cov=app

# Run with verbose output
pytest -v

# Run with markers
pytest -m "unit"
```

### Frontend Tests
```bash
cd frontend

# Run tests
npm test

# Run with coverage
npm run test:coverage

# Watch mode
npm test -- --watch
```

## Debugging

### Backend Debugging
```python
# Add to code
import pdb; pdb.set_trace()

# Or use breakpoint() in Python 3.7+
breakpoint()

# Then use debugger commands:
# n - next
# s - step into
# c - continue
# p <variable> - print variable
# l - list code
# pp <variable> - pretty print
```

### Frontend Debugging
```javascript
// Chrome DevTools
console.log('Debug message')
debugger  // Breakpoint
console.table(data)  // Pretty print objects
```

### Docker Debugging
```bash
# View container logs
docker-compose logs -f <service>

# Execute command in running container
docker-compose exec <service> sh

# Inspect container
docker-compose inspect <service>

# Check container resource usage
docker stats <service>
```

## Environment Variables

### Create Environment Files
```bash
cp .env.example .env.backend
cp .env.example .env.frontend
```

### Edit Environment Variables
```bash
# Backend (.env.backend)
DATABASE_URL=postgresql+asyncpg://...
SECRET_KEY=your-secret-key
DEBUG=False

# Frontend (.env.frontend)
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
NODE_ENV=development
```

## Troubleshooting

### Port Already in Use
```bash
# Find process using port
lsof -i :8000  # Linux/macOS
netstat -ano | findstr :8000  # Windows

# Kill process
kill -9 <PID>  # Linux/macOS
taskkill /PID <PID> /F  # Windows
```

### Docker Issues
```bash
# Clean up Docker
docker system prune -a

# Check Docker logs
docker logs <container>

# Rebuild images
docker-compose build --no-cache
```

### Database Issues
```bash
# Check database status
docker-compose ps postgres

# Reset database
docker-compose down -v
docker-compose up postgres
```

### Frontend Build Issues
```bash
# Clear cache and reinstall
rm -rf node_modules
npm cache clean --force
npm install
```

## Performance Monitoring

```bash
# Monitor container resources
docker stats

# Check database performance
docker-compose exec postgres psql -U 7963_user -d 7963_db
# SELECT * FROM pg_stat_statements ORDER BY mean_time DESC;

# Monitor Redis memory
docker-compose exec redis redis-cli INFO memory

# Check Elasticsearch health
curl http://localhost:9200/_cluster/health
```

## Updating Dependencies

### Python
```bash
# Update specific package
pip install --upgrade <package-name>

# Update all packages
pip install --upgrade pip
pip list --outdated

# Update requirements.txt
pip freeze > requirements.txt
```

### Node.js
```bash
# Check for outdated packages
npm outdated

# Update specific package
npm update <package-name>

# Update all packages
npm update

# Clean install
rm package-lock.json
npm install
```

## Useful Links

- API Documentation: http://localhost:8000/api/v1/docs
- Frontend: http://localhost:3000
- PostgreSQL Docs: https://www.postgresql.org/docs/
- Redis Docs: https://redis.io/documentation
- FastAPI Docs: https://fastapi.tiangolo.com/
- Next.js Docs: https://nextjs.org/docs
- TailwindCSS Docs: https://tailwindcss.com/docs

## Getting Help

- Check logs: `docker-compose logs -f`
- Read documentation: See README.md, API_DOCUMENTATION.md
- Open an issue: https://github.com/7963/platform/issues
- Join discussions: https://github.com/7963/platform/discussions

## Tips & Tricks

```bash
# Hot reload changes
docker-compose up -d --force-recreate

# View real-time logs with timestamps
docker-compose logs -f --timestamps

# Only build without starting
docker-compose build

# Run command without starting service
docker-compose run --rm <service> <command>

# Save output to file
docker-compose logs > app.log

# Check service health
curl http://localhost:8000/health
```
