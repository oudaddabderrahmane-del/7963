from pydantic_settings import BaseSettings
from typing import Dict, Any
import json


class Settings(BaseSettings):
    APP_NAME: str = "payments-service"
    DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost:5432/payments"
    REDIS_URL: str = "redis://localhost:6379/0"
    STRIPE_SECRET_KEY: str = "sk_test_placeholder"
    STRIPE_WEBHOOK_SECRET: str = "whsec_placeholder"
    PAYPAL_CLIENT_ID: str = "paypal_client_id_placeholder"
    PAYPAL_CLIENT_SECRET: str = "paypal_client_secret_placeholder"
    PAYPAL_ENVIRONMENT: str = "sandbox"
    MINIMUM_PAYOUT_USD: float = 10.0
    PLATFORM_FEE_PERCENTAGE: float = 0.05
    SUBSCRIPTION_TIERS: str = json.dumps({
        "free": {"name": "Free", "price": 0, "features": ["basic_access"]},
        "creator": {
            "name": "Creator",
            "price": 9.99,
            "features": ["basic_access", "monetization", "analytics"],
        },
        "pro": {
            "name": "Pro",
            "price": 29.99,
            "features": [
                "basic_access",
                "monetization",
                "analytics",
                "priority_support",
                "custom_branding",
            ],
        },
        "enterprise": {
            "name": "Enterprise",
            "price": 99.99,
            "features": [
                "basic_access",
                "monetization",
                "analytics",
                "priority_support",
                "custom_branding",
                "dedicated_manager",
                "api_access",
            ],
        },
    })

    @property
    def subscription_tiers_dict(self) -> Dict[str, Any]:
        return json.loads(self.SUBSCRIPTION_TIERS)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
