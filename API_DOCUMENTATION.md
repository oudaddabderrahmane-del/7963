# 7963 Platform - API Documentation

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication

All protected endpoints require a JWT token in the `Authorization` header:
```
Authorization: Bearer <access_token>
```

### Get Access Token
```bash
POST /auth/login
Content-Type: application/json

{
  "username": "user@example.com",
  "password": "password123"
}

Response:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

## Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login
- `POST /auth/refresh` - Refresh access token
- `GET /auth/me` - Get current user info
- `POST /auth/logout` - Logout

### Users
- `GET /users/{user_id}` - Get user profile
- `PUT /users/profile` - Update profile (requires auth)
- `POST /users/{user_id}/follow` - Follow user (requires auth)
- `POST /users/{user_id}/unfollow` - Unfollow user (requires auth)
- `GET /users/{user_id}/followers` - Get followers
- `GET /users/{user_id}/following` - Get following
- `DELETE /users/` - Delete account (requires auth)

### Posts
- `POST /posts/` - Create post (requires auth)
- `GET /posts/{post_id}` - Get post details
- `GET /posts/user/{user_id}` - Get user posts
- `GET /posts/feed` - Get personalized feed (requires auth)
- `PUT /posts/{post_id}` - Update post (requires auth)
- `DELETE /posts/{post_id}` - Delete post (requires auth)
- `POST /posts/{post_id}/like` - Like post (requires auth)
- `POST /posts/{post_id}/unlike` - Unlike post (requires auth)

### Vehicles
- `GET /vehicles/` - List vehicles
- `GET /vehicles/{vehicle_id}` - Get vehicle details
- `GET /vehicles/search` - Search vehicles

### Brands
- `GET /brands/` - List brands
- `GET /brands/{brand_id}` - Get brand details

### Tracks
- `GET /tracks/` - List tracks
- `GET /tracks/{track_id}` - Get track details
- `GET /tracks/search` - Search tracks

### Products
- `GET /products/` - List products
- `GET /products/{product_id}` - Get product details
- `GET /products/search` - Search products
- `GET /products/category/{category}` - Get products by category

### Livestreams
- `GET /livestreams/` - List livestreams
- `GET /livestreams/{livestream_id}` - Get livestream details
- `POST /livestreams/` - Create livestream (requires auth)
- `WS /livestreams/ws/{livestream_id}` - WebSocket connection

### Health
- `GET /health` - Health check
- `GET /status` - Status check

## Response Format

All responses are in JSON format:

Success:
```json
{
  "data": {...},
  "status": 200
}
```

Error:
```json
{
  "detail": "Error message"
}
```

## Status Codes

- `200` - OK
- `201` - Created
- `204` - No Content
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `409` - Conflict
- `500` - Internal Server Error

## Rate Limiting

Rate limiting headers (recommended setup):
- `X-RateLimit-Limit` - Requests per minute
- `X-RateLimit-Remaining` - Remaining requests
- `X-RateLimit-Reset` - Reset time (Unix timestamp)

## Pagination

Query parameters:
- `skip` (default: 0) - Number of items to skip
- `limit` (default: 10, max: 100) - Number of items to return

Example:
```
GET /posts/user/1?skip=0&limit=10
```

## Filtering

Use query parameters for filtering:
```
GET /products/?category=electronics&sort_by=price
```

## Sorting

Sort by field using `sort_by` parameter:
- `created_at` (default, newest first)
- `price`
- `popularity`

## WebSocket

Connect to livestream WebSocket:
```
WS /livestreams/ws/{livestream_id}
```

Messages format:
```json
{
  "type": "message|join|leave",
  "content": "message content",
  "user_id": 1,
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## Error Handling

Error responses include detail and error type:
```json
{
  "detail": "Invalid credentials",
  "type": "UnauthorizedError"
}
```

Common errors:
- `ValidationError` - Invalid input data
- `UnauthorizedError` - Missing or invalid authentication
- `ForbiddenError` - Insufficient permissions
- `NotFoundError` - Resource not found
- `ConflictError` - Resource already exists
- `ServerError` - Internal server error

## Examples

### Register User
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "newuser",
    "email": "user@example.com",
    "password": "SecurePass123!",
    "full_name": "New User"
  }'
```

### Get User Posts
```bash
curl http://localhost:8000/api/v1/posts/user/1?skip=0&limit=10
```

### Create Post (with authentication)
```bash
curl -X POST http://localhost:8000/api/v1/posts/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "title": "My First Post",
    "content": "This is my first post",
    "image_url": "https://example.com/image.jpg"
  }'
```

### Search Products
```bash
curl "http://localhost:8000/api/v1/products/search?query=tire&skip=0&limit=20"
```
