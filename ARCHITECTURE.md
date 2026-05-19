# 7963 Platform Architecture

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Layer                             │
│                  (Web Browser, Mobile App)                       │
└────────────────────────────┬────────────────────────────────────┘
                             │
                     ┌───────▼────────┐
                     │  Nginx Proxy   │ (Port 80/443)
                     │  Load Balance  │
                     │  SSL/TLS       │
                     └───────┬───────┬┘
                             │       │
        ┌────────────────────┘       └────────────────────┐
        │                                                 │
    ┌───▼──────┐                                    ┌──────▼───┐
    │ Frontend  │                                    │  Backend  │
    │ Next.js   │                                    │  FastAPI  │
    │ React     │                                    │  Uvicorn  │
    │ Port 3000 │                                    │  Port 8000│
    └───┬──────┘                                    └──────┬───┘
        │                                                   │
        │                           ┌───────────────────────┘
        │                           │
        └─────────────┬─────────────┘
                      │
          ┌───────────▼──────────────┐
          │  API Gateway / Router     │
          │  /api/v1/*               │
          │  /ws/*                   │
          └───────────┬──────────────┘
                      │
        ┌─────────────┼─────────────┐
        │             │             │
    ┌───▼───┐   ┌──────▼─────┐  ┌──▼─────┐
    │Database│   │   Cache    │  │ Search  │
    │        │   │            │  │         │
    │PostgreSQL  │  Redis    │  │  ES    │
    │            │ (Sessions)│  │(Full-text)
    │ Tables:    │ (Caching) │  │         │
    │- Users     └──────────┘  └────────┘
    │- Posts
    │- Vehicles
    │- Products
    │- etc.
    └────────────┘

```

## Component Architecture

### Frontend (Next.js 15)
```
src/
├── app/              # App Router pages
│   ├── page.tsx      # Home page
│   ├── layout.tsx    # Root layout
│   └── [routes]/     # Dynamic routes
├── components/       # React components
│   ├── layouts/      # Header, Footer
│   ├── common/       # Common components
│   └── features/     # Feature components
├── lib/              # Utilities
│   ├── api.ts        # API client
│   └── auth-store.ts # State management
├── hooks/            # Custom hooks
├── types/            # TypeScript types
└── styles/           # Global styles
```

### Backend (FastAPI)
```
backend/fastapi/
├── app/
│   ├── api/v1/       # API routers
│   │   ├── auth.py   # Authentication
│   │   ├── users.py  # User management
│   │   ├── posts.py  # Posts
│   │   └── ...
│   ├── core/         # Core functionality
│   │   ├── config.py # Configuration
│   │   ├── database.py # DB setup
│   │   └── security.py # JWT/Auth
│   ├── models/       # SQLAlchemy models
│   ├── schemas/      # Pydantic schemas
│   ├── services/     # Business logic
│   ├── middleware/   # Custom middleware
│   └── utils/        # Utilities
├── main.py           # Application entry
└── requirements.txt  # Dependencies
```

## Data Flow

### User Registration
```
1. User submits registration form (Frontend)
2. Frontend validates input
3. POST /api/v1/auth/register
4. FastAPI validates with Pydantic schema
5. UserService.create_user()
6. Hash password with bcrypt
7. Insert into PostgreSQL
8. Return user response
9. Frontend stores token in localStorage
10. Redirect to dashboard
```

### Creating a Post
```
1. User fills post form (Frontend)
2. Frontend validates
3. POST /api/v1/posts/ (with JWT token)
4. FastAPI verifies JWT token
5. Get current user from token
6. PostService.create_post()
7. Create Post record in PostgreSQL
8. Optionally index in Elasticsearch
9. Cache in Redis
10. Return post response
11. Frontend updates feed
```

### Feed Loading
```
1. User visits feed page (Frontend)
2. Frontend requests GET /api/v1/posts/feed
3. FastAPI gets current user from JWT
4. Get following list from PostgreSQL
5. Query posts from following users
6. Apply pagination
7. Join with user & like data
8. Return to frontend
9. Frontend renders posts
10. User can like/comment
```

## Database Schema Relationships

```
Users
  ├─ has many Posts (author_id)
  ├─ has many Comments (author_id)
  ├─ has many Likes
  ├─ has many Followers (follow relationships)
  ├─ has many Livestreams (author_id)
  └─ has many EngineeringProjects (author_id)

Posts
  ├─ belongs to User (author)
  ├─ has many Comments
  ├─ has many Likes
  └─ has_and_belongs_to Users (likes)

Vehicles
  ├─ belongs to Brand
  └─ has many Telemetry records

Brands
  └─ has many Vehicles

Tracks
  └─ has many Telemetry records

Championships
  └─ has many Races

Products
  └─ can be ordered by users

Livestreams
  └─ belongs to User (author)

Telemetry
  ├─ belongs to User
  ├─ belongs to Vehicle
  └─ belongs to Track

EngineeringProjects
  └─ belongs to User (author)
```

## API Communication Flow

```
Frontend Request:
1. Browser -> HTTP/HTTPS Request
2. Nginx (reverse proxy) routes to FastAPI
3. Middleware stack processes request
4. Route handler matches and executes
5. Service layer performs business logic
6. Database query/cache lookup
7. Response built
8. Middleware post-processing
9. HTTP Response back through Nginx
10. Browser receives response
11. Frontend updates state/UI
```

## Authentication Flow

```
Login:
1. User submits credentials
2. POST /auth/login
3. Verify username/password with bcrypt
4. Create JWT tokens (access + refresh)
5. Return tokens to client
6. Client stores in localStorage

Authenticated Request:
1. Frontend adds token to Authorization header
2. Axios interceptor adds Bearer token
3. Server receives request
4. Middleware checks token
5. Validates JWT signature and expiration
6. Extracts user_id from token
7. Processes request with user context
8. Returns authorized response

Token Refresh:
1. Access token expires
2. Frontend detects 401 response
3. Sends refresh token to /auth/refresh
4. Server validates refresh token
5. Issues new access token
6. Client retries original request
```

## Caching Strategy

```
Redis Cache Layers:
├─ User Sessions
│  └─ Key: session:{user_id}
│  └─ TTL: 24 hours
├─ User Profiles
│  └─ Key: user:{user_id}
│  └─ TTL: 1 hour
├─ Posts Feed
│  └─ Key: feed:{user_id}:{page}
│  └─ TTL: 15 minutes
├─ Vehicle Data
│  └─ Key: vehicle:{vehicle_id}
│  └─ TTL: 24 hours
└─ Product Catalog
   └─ Key: product:{product_id}
   └─ TTL: 6 hours
```

## WebSocket Communication

```
Livestream Connection:
1. Client connects to WS endpoint
2. FastAPI accepts connection
3. Add client to broadcast group
4. Listen for incoming messages
5. Broadcast messages to group
6. Handle disconnection
7. Clean up connection

Message Format:
{
  "type": "message|join|leave",
  "content": "message text",
  "user_id": 123,
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## Scalability Considerations

### Horizontal Scaling
- Load balancer distributes requests
- Multiple FastAPI instances
- Multiple Frontend instances
- Database replication
- Redis cluster

### Vertical Scaling
- Increase server resources
- Optimize database indexes
- Caching strategy
- Connection pooling

### Performance Optimization
- Database query optimization
- Index tuning
- Redis caching
- Elasticsearch indexing
- Frontend code splitting
- API response pagination

## Security Architecture

```
Security Layers:
├─ HTTPS/TLS (transport)
├─ CORS (cross-origin)
├─ JWT (authentication)
├─ RBAC (authorization)
├─ Password hashing (bcrypt)
├─ SQL injection prevention (ORM)
├─ XSS protection (headers)
├─ CSRF protection (ready)
└─ Rate limiting (recommended)
```

## Monitoring & Logging

```
Logging:
├─ Application logs (files + console)
├─ Access logs (Nginx)
├─ Database logs (PostgreSQL)
├─ Error tracking (optional: Sentry)
└─ Performance metrics (optional: DataDog)

Health Checks:
├─ API health endpoint
├─ Database connectivity
├─ Redis connectivity
├─ Elasticsearch health
└─ Service status page
```

## Deployment Architecture

```
Production Deployment:
┌──────────────────────────────────┐
│      Internet / Load Balancer    │
└────────────┬─────────────────────┘
             │
    ┌────────▼─────────┐
    │  Nginx (SSL/TLS) │
    └────────┬─────────┘
             │
    ┌────────┴────────┬──────────┐
    │                 │          │
┌───▼───┐        ┌───▼──┐  ┌───▼───┐
│FastAPI│        │FastAPI│  │Frontend│
│  (1)  │        │  (2)  │  │Replica │
└───┬───┘        └───┬──┘  └───┬───┘
    │                │          │
    └────────┬───────┴────┬─────┘
             │            │
        ┌────▼────┐   ┌───▼────────┐
        │PostgreSQL   │ Redis/Cache│
        │(Primary)    │            │
        └──────────┘  └────────────┘
```

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | Next.js 15 | Web framework |
| Frontend | React 19 | UI library |
| Frontend | TailwindCSS | Styling |
| Frontend | Framer Motion | Animations |
| Frontend | Zustand | State management |
| Backend | FastAPI | API framework |
| Backend | SQLAlchemy | ORM |
| Backend | Pydantic | Validation |
| Database | PostgreSQL | Main database |
| Cache | Redis | Caching & sessions |
| Search | Elasticsearch | Full-text search |
| Auth | JWT | Authentication |
| Server | Nginx | Reverse proxy |
| Container | Docker | Containerization |
| Orchestration | Docker Compose | Container orchestration |

## Future Enhancements

- Microservices architecture
- Kubernetes deployment
- GraphQL API option
- Real-time notifications (Socket.io)
- Machine learning integration
- Advanced analytics dashboard
- Mobile app (React Native)
- Content delivery network (CDN)
- Multi-region deployment
- Advanced caching (Redis cluster)
