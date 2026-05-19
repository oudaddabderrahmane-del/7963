# 7963 Platform

A futuristic motorsport, transport, engineering, and social media platform built with modern technologies.

## 📋 Overview

7963 is a comprehensive platform designed for:
- **Motorsport Enthusiasts**: Follow races, championships, and driver rankings
- **Car Enthusiasts**: Explore vehicles, compare specifications, and share modifications
- **Engineers**: Collaborate on projects and share technical innovations
- **Content Creators**: Stream live events and share short-form content
- **Community**: Connect with like-minded individuals

## 🏗️ Architecture

### Frontend
- **Framework**: Next.js 15
- **Styling**: TailwindCSS with custom cyberpunk theme
- **Animations**: Framer Motion
- **State Management**: Zustand
- **HTTP Client**: Axios

### Backend
- **API**: FastAPI with async/await
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Cache**: Redis
- **Search**: Elasticsearch
- **Authentication**: JWT with bcrypt
- **Real-time**: WebSockets

### DevOps
- **Containerization**: Docker
- **Orchestration**: Docker Compose
- **Reverse Proxy**: Nginx
- **CI/CD**: Ready for GitHub Actions/GitLab CI

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- Git

### Installation

**Linux/macOS:**
```bash
bash install.sh
```

**Windows:**
```bash
install.bat
```

Or manually:

```bash
# Clone repository
git clone <repository-url>
cd 7963

# Create environment files
cp .env.example .env.backend
cp .env.example .env.frontend

# Start services
docker-compose up -d

# Access services
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/api/v1/docs
```

## 📂 Project Structure

```
7963/
├── backend/
│   ├── fastapi/                 # FastAPI application
│   │   ├── app/
│   │   │   ├── api/v1/          # API routers
│   │   │   ├── core/            # Configuration & security
│   │   │   ├── models/          # SQLAlchemy models
│   │   │   ├── schemas/         # Pydantic schemas
│   │   │   ├── services/        # Business logic
│   │   │   ├── middleware/      # Custom middleware
│   │   │   └── utils/           # Utilities
│   │   ├── main.py              # Application entry point
│   │   └── requirements.txt      # Python dependencies
│   ├── django_admin/            # Django admin panel
│   ├── database/                # Database schemas & migrations
│   └── services/                # Microservices (future)
├── frontend/
│   ├── src/
│   │   ├── app/                 # Next.js app directory
│   │   ├── components/          # React components
│   │   ├── hooks/               # Custom React hooks
│   │   ├── lib/                 # Utilities & API client
│   │   ├── styles/              # Global CSS
│   │   └── types/               # TypeScript types
│   └── package.json
├── devops/
│   ├── docker/                  # Dockerfiles
│   └── nginx/                   # Nginx configuration
├── docker-compose.yml           # Service orchestration
└── README.md
```

## 🔑 Key Features

### User Management
- User registration and authentication
- JWT-based token management
- Role-based access control (RBAC)
- User profiles with social features

### Social Features
- Post creation and sharing
- Comments and discussions
- Like/favorite functionality
- Follow/unfollow users
- Personalized feed

### Motorsport Features
- Vehicle database with specifications
- Racing track information
- Championship tracking
- Rankings and leaderboards
- Telemetry data collection

### Content Features
- Livestream support with WebSocket
- Short-form video platform
- Engineering project showcase
- Product marketplace

### Search & Discovery
- Full-text search with Elasticsearch
- Advanced filtering
- Recommendations

## 🔌 API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user
- `POST /api/v1/auth/refresh` - Refresh access token
- `GET /api/v1/auth/me` - Get current user

### Users
- `GET /api/v1/users/{user_id}` - Get user profile
- `PUT /api/v1/users/profile` - Update profile
- `POST /api/v1/users/{user_id}/follow` - Follow user
- `POST /api/v1/users/{user_id}/unfollow` - Unfollow user

### Posts
- `POST /api/v1/posts/` - Create post
- `GET /api/v1/posts/{post_id}` - Get post
- `PUT /api/v1/posts/{post_id}` - Update post
- `DELETE /api/v1/posts/{post_id}` - Delete post
- `POST /api/v1/posts/{post_id}/like` - Like post
- `GET /api/v1/posts/feed` - Get personalized feed

### Vehicles
- `GET /api/v1/vehicles/` - List vehicles
- `GET /api/v1/vehicles/{vehicle_id}` - Get vehicle details
- `GET /api/v1/brands/` - List vehicle brands

### Products
- `GET /api/v1/products/` - List products
- `GET /api/v1/products/{product_id}` - Get product details
- `GET /api/v1/products/search` - Search products

### Livestreams
- `GET /api/v1/livestreams/` - List livestreams
- `POST /api/v1/livestreams/` - Create livestream
- `WS /api/v1/livestreams/ws/{livestream_id}` - WebSocket connection

## 🔐 Security

- JWT authentication with token refresh
- Password hashing with bcrypt
- CORS protection
- SQL injection prevention via SQLAlchemy ORM
- XSS protection headers
- CSRF protection ready
- Rate limiting (recommended with reverse proxy)

## 📊 Database Schema

Main tables:
- `users` - User accounts and profiles
- `posts` - User-generated content
- `comments` - Post comments
- `likes` - Post likes
- `followers` - User follow relationships
- `vehicles` - Vehicle database
- `brands` - Vehicle manufacturers
- `tracks` - Racing tracks
- `championships` - Motorsport championships
- `products` - Product marketplace
- `livestreams` - Live streaming
- `telemetry` - Sim racing telemetry
- `engineering_projects` - Engineering projects

## 🚢 Deployment

### Docker Compose (Development)
```bash
docker-compose up -d
```

### Production Deployment
1. Update environment variables in `.env.backend` and `.env.frontend`
2. Set `DEBUG=False` and secure `SECRET_KEY`
3. Configure database backups
4. Set up CI/CD pipeline
5. Deploy with load balancer
6. Configure SSL certificates

## 📝 Configuration

### Backend Configuration (`.env.backend`)
```env
DATABASE_URL=postgresql://user:password@host:5432/7963_db
REDIS_URL=redis://host:6379/0
SECRET_KEY=your-secret-key-here
DEBUG=False
```

### Frontend Configuration (`.env.frontend`)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
NODE_ENV=production
```

## 🧪 Testing

```bash
# Run backend tests
cd backend/fastapi
pytest

# Run frontend tests
cd frontend
npm test
```

## 📦 Installation Commands

### Backend Setup
```bash
cd backend/fastapi

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start server
uvicorn main:app --reload
```

### Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build
npm run start
```

### Database Setup
```bash
# Using Docker
docker-compose up postgres -d

# Run initialization script
psql -U 7963_user -d 7963_db -f backend/database/schemas/init.sql
```

### Redis Setup
```bash
# Using Docker
docker-compose up redis -d

# Using local installation
redis-server
```

### Elasticsearch Setup
```bash
# Using Docker
docker-compose up elasticsearch -d

# Using local installation
elasticsearch
```

## 🛠️ Development Tools

- **API Documentation**: Swagger UI at `/api/v1/docs`
- **Alternative Docs**: ReDoc at `/api/v1/redoc`
- **Database Admin**: pgAdmin (optional)
- **Redis Admin**: Redis Commander (optional)
- **API Testing**: Postman collection available

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.

## 🙋 Support

For issues, questions, or feature requests, please open an issue on GitHub or contact the development team.

## 🔗 Links

- **Documentation**: [Full API Documentation](docs/)
- **GitHub**: [Repository](https://github.com/7963/platform)
- **Issues**: [Bug Reports](https://github.com/7963/platform/issues)
- **Discussions**: [Community Forum](https://github.com/7963/platform/discussions)

## 📞 Contact

- Email: support@7963.com
- Website: https://7963.com
- Twitter: [@7963platform](https://twitter.com/7963platform)

---

Made with ❤️ by the 7963 Team
