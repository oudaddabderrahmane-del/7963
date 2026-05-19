"""
Products and shopping related routes.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas import ProductResponse
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", response_model=list)
async def list_products(
    category: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    sort_by: str = Query("created_at", regex="^(created_at|price|popularity)$"),
    db: AsyncSession = Depends(get_db)
):
    """List products with optional filtering and sorting."""
    return {"message": "Products list"}


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)):
    """Get product details."""
    return {"message": f"Product {product_id}"}


@router.get("/search", response_model=list)
async def search_products(
    query: str = Query(..., min_length=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Search products by name or description."""
    return {"message": f"Search results for {query}"}


@router.get("/category/{category}", response_model=list)
async def get_products_by_category(
    category: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Get products by category."""
    return {"message": f"Products in {category}"}
