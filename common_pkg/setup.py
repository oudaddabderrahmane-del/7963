from setuptools import setup

setup(
    name="common_pkg",
    version="1.0.0",
    packages=[
        "common_pkg",
        "common_pkg.database",
        "common_pkg.security",
        "common_pkg.models",
        "common_pkg.utils",
        "common_pkg.monitoring",
        "common_pkg.app",
        "common_pkg.app.database",
        "common_pkg.app.security",
        "common_pkg.app.models",
        "common_pkg.app.utils",
        "common_pkg.app.ai",
        "common_pkg.app.messaging",
    ],
    package_dir={"common_pkg": "."},
    install_requires=[
        "fastapi>=0.110.0",
        "sqlalchemy[asyncio]>=2.0",
        "asyncpg>=0.29",
        "redis>=5.0",
        "pydantic>=2.5",
        "pydantic-settings>=2.0",
        "python-jose[cryptography]>=3.3",
    ],
    python_requires=">=3.11",
)
