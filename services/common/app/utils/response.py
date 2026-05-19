from typing import Any

def success_response(data: Any = None, message: str = "Success") -> dict:
    return {"success": True, "data": data, "error": None, "message": message}

def error_response(message: str, error_code: str | None = None, details: dict | None = None) -> dict:
    return {"success": False, "data": None, "error": error_code or "ERROR", "message": message, "details": details or {}}
