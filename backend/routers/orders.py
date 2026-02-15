from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/orders", tags=["Cart & Orders"])

@router.post("/checkout", response_model=schemas.Order)
def create_order(order_data: schemas.OrderCreate, db: Session = Depends(get_db)):
    """
    Оформление заказа (Корзина -> Заказ).
    Проверяет наличие товара на складе.
    """
    total_sum = 0
    valid_items = []
    
    for item in order_data.items:
        inventory = db.query(models.Inventory).filter(models.Inventory.product_id == item.product_id).first()
        if not inventory or inventory.quantity_available < item.quantity:
            raise HTTPException(status_code=400, detail=f"Not enough stock for product {item.product_id}")
            
        product = db.query(models.Product).filter(models.Product.product_id == item.product_id).first()
        subtotal = float(product.price) * item.quantity
        total_sum += subtotal
        
        inventory.quantity_available -= item.quantity
        
        valid_items.append({
            "product_id": item.product_id,
            "quantity": item.quantity,
            "price_per_unit": product.price,
            "subtotal": subtotal
        })

    new_order = models.Order(
        customer_id=order_data.customer_id,
        total_amount=total_sum,
        status="paid" 
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    
    for item in valid_items:
        db_item = models.OrderItem(order_id=new_order.order_id, **item)
        db.add(db_item)
    
    db.commit()
    return new_order