import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI(title="7963 API Gateway", version="1.0.0")

SERVICE_MAP = {
    "chat": "http://chat-service:8012",
    "feed": "http://feed-service:8004",
    "ai": "http://ai-service:8008",
    "media": "http://media-service:8007",
    "search": "http://search-service:8006",
    "notifications": "http://notification-service:8009",
    "live": "http://live-service:8010",
    "monetization": "http://monetization-service:8011",
    "moderation": "http://moderation-service:8012",
    "profiles": "http://social-service:8012",
    "videos": "http://social-service:8012",
    "database": "http://database-service:8013",
}

async def proxy_request(service: str, path: str, request: Request):
    base = SERVICE_MAP.get(service)
    if not base:
        return JSONResponse({"success": False, "error": "NOT_FOUND", "message": f"Service {service} not found"}, status_code=404)
    async with httpx.AsyncClient(base_url=base, timeout=30) as client:
        url = f"/api/v1/{path}"
        method = request.method.lower()
        body = await request.body()
        headers = dict(request.headers)
        headers.pop("host", None)
        try:
            response = await getattr(client, method)(url, content=body, headers=headers)
            return JSONResponse(response.json(), status_code=response.status_code)
        except httpx.TimeoutError:
            return JSONResponse({"success": False, "error": "TIMEOUT", "message": "Service timed out"}, status_code=504)
        except Exception as e:
            return JSONResponse({"success": False, "error": "GATEWAY_ERROR", "message": str(e)}, status_code=502)

@app.api_route("/api/v1/{service}/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def gateway(service: str, path: str, request: Request):
    return await proxy_request(service, path, request)

@app.get("/health")
async def health():
    return {"service": "api-gateway", "status": "healthy"}
