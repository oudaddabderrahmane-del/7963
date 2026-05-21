from pydantic import BaseModel


class User(BaseModel):
    id: str
    email: str | None = None
    display_name: str | None = None
    photo_url: str | None = None
    role: str = "fan"
