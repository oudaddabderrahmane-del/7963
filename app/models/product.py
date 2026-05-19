from sqlalchemy import (Column, Integer, BigInteger, String, Float,
                         Boolean, DateTime, Text, JSON, Index,
                         UniqueConstraint, ForeignKey, Enum,
                         select, func, Numeric, SmallInteger)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB, TSVECTOR
from sqlalchemy.orm import relationship
from sqlalchemy.ext.hybrid import hybrid_property
import uuid

from app.core.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(300), nullable=False, index=True)
    brand = Column(String(200), index=True)
    sku = Column(String(100), unique=True, index=True)
    upc = Column(String(20))
    category = Column(String(100), index=True)
    subcategory = Column(String(100), index=True)
    description = Column(Text)
    short_description = Column(String(500))
    features = Column(JSONB)
    specifications = Column(JSONB)
    price = Column(Numeric(12, 2), index=True)
    compare_at_price = Column(Numeric(12, 2))
    cost_price = Column(Numeric(12, 2))
    currency = Column(String(3), default="USD")
    unit = Column(String(30))
    stock_quantity = Column(Integer, default=0)
    low_stock_threshold = Column(Integer, default=10)
    is_in_stock = Column(Boolean, default=True, index=True)
    is_backorderable = Column(Boolean, default=False)
    weight_lbs = Column(Float)
    weight_kg = Column(Float)
    length_in = Column(Float)
    width_in = Column(Float)
    height_in = Column(Float)
    package_volume_cu_in = Column(Float)
    color = Column(ARRAY(String))
    size = Column(ARRAY(String))
    material = Column(ARRAY(String))
    compatible_vehicles = Column(ARRAY(String))
    compatible_brands = Column(ARRAY(String))
    compatible_models = Column(ARRAY(String))
    compatible_years = Column(ARRAY(Integer))
    tags = Column(ARRAY(String), index=True)
    image_urls = Column(ARRAY(String))
    video_urls = Column(ARRAY(String))
    documents = Column(ARRAY(String))
    warranty_months = Column(Integer)
    warranty_description = Column(String(500))
    condition = Column(String(30), default="new")
    seller_id = Column(UUID(as_uuid=True),
                       ForeignKey("users.id", ondelete="SET NULL"),
                       nullable=True)
    seller_name = Column(String(200))
    rating = Column(Float, default=0.0)
    review_count = Column(Integer, default=0)
    popularity_score = Column(Integer, default=0, index=True)
    search_vector = Column(TSVECTOR)
    is_active = Column(Boolean, default=True)
    is_featured = Column(Boolean, default=False)
    meta_title = Column(String(200))
    meta_description = Column(String(500))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),
                        onupdate=func.now())

    __table_args__ = (
        Index("idx_products_category_price", "category", "price"),
        Index("idx_products_brand_category", "brand", "category"),
        Index("idx_products_search_vector", "search_vector",
              postgresql_using="gin"),
        Index("idx_products_tags", "tags", postgresql_using="gin"),
        Index("idx_products_popularity", "popularity_score", "rating"),
        Index("idx_products_compatible_vehicles", "compatible_vehicles",
              postgresql_using="gin"),
    )

    @hybrid_property
    def discount_percentage(self):
        if self.compare_at_price and self.compare_at_price > 0:
            return float(
                (self.compare_at_price - self.price) / self.compare_at_price * 100
            )
        return 0.0

    def to_search_document(self) -> dict:
        return {
            "id": str(self.id),
            "name": self.name,
            "brand": self.brand or "",
            "description": self.description or self.short_description or "",
            "category": self.category or "",
            "subcategory": self.subcategory or "",
            "price": float(self.price or 0),
            "compare_at_price": float(self.compare_at_price or 0),
            "currency": self.currency or "USD",
            "sku": self.sku or "",
            "upc": self.upc or "",
            "stock_quantity": self.stock_quantity or 0,
            "is_in_stock": self.is_in_stock,
            "attributes": {
                "color": self.color or [],
                "size": self.size or [],
                "material": self.material or [],
            },
            "tags": self.tags or [],
            "rating": self.rating or 0.0,
            "review_count": self.review_count or 0,
            "seller_id": str(self.seller_id) if self.seller_id else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class ProductCategory(Base):
    __tablename__ = "product_categories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False, index=True)
    slug = Column(String(100), unique=True, index=True)
    parent_id = Column(UUID(as_uuid=True),
                       ForeignKey("product_categories.id"), nullable=True)
    description = Column(Text)
    image_url = Column(String(500))
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    children = relationship("ProductCategory",
                            backref="parent",
                            remote_side=[id],
                            lazy="selectin")

    __table_args__ = (
        Index("idx_product_categories_parent", "parent_id"),
    )


class ProductReview(Base):
    __tablename__ = "product_reviews"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True),
                        ForeignKey("products.id", ondelete="CASCADE"))
    user_id = Column(UUID(as_uuid=True),
                     ForeignKey("users.id", ondelete="SET NULL"))
    rating = Column(SmallInteger, nullable=False)
    title = Column(String(200))
    content = Column(Text)
    pros = Column(ARRAY(String))
    cons = Column(ARRAY(String))
    is_verified_purchase = Column(Boolean, default=False)
    helpful_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("idx_product_reviews_product", "product_id"),
        Index("idx_product_reviews_rating", "product_id", "rating"),
    )
