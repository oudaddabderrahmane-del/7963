from setuptools import setup

setup(
    name="7963-common",
    version="1.0.0",
    packages=[
        "common_pkg",
        "common_pkg.database",
        "common_pkg.security",
        "common_pkg.messaging",
        "common_pkg.monitoring",
        "common_pkg.utils",
        "common_pkg.models",
        "common_pkg.ai",
    ],
    package_dir={"common_pkg": "app"},
    install_requires=[
        "pydantic>=2.0",
        "pydantic-settings>=2.0",
        "sqlalchemy[asyncio]>=2.0",
        "asyncpg>=0.28",
        "redis>=5.0",
        "pyjwt>=2.8",
        "cryptography>=41.0",
        "prometheus-client>=0.19",
        "opentelemetry-api>=1.22",
        "opentelemetry-sdk>=1.22",
        "opentelemetry-instrumentation-fastapi>=0.43b0",
        "boto3>=1.34",
        "aioboto3>=12.0",
    ],
)
