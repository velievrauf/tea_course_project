from pydantic import BaseModel
from typing import Optional, List
from datetime import date

class ProductBase(BaseModel):
    name: str
    price: float
    description: Optional[str] = None
    type_id: int
    category_id: int

class ProductCreate(ProductBase):
    pass

class Product(ProductBase):
    product_id: int
    class Config:
        from_attributes = True

class ReviewCreate(BaseModel):
    product_id: int
    customer_id: int
    rating: int
    comment: str
    is_complaint: bool = False

class Review(ReviewCreate):
    review_id: int
    review_date: date
    class Config:
        from_attributes = True

class SupplyCreate(BaseModel):
    supplier_name: str
    product_id: int
    quantity: int
    cost: float
    supply_date: date

class OrderItemBase(BaseModel):
    product_id: int
    quantity: int

class OrderCreate(BaseModel):
    customer_id: int
    items: List[OrderItemBase]

class Order(BaseModel):
    order_id: int
    order_date: date
    total_amount: float
    status: str
    class Config:
        from_attributes = True

class BatchImportRequest(BaseModel):
    products: List[ProductCreate]