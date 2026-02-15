from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/products", tags=["Catalog & Inventory"])

@router.get("/", response_model=List[schemas.Product])
def get_catalog(
    skip: int = 0, 
    limit: int = 20, 
    category_id: Optional[int] = None, 
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Каталог товаров с фильтрацией по категории и поиском по названию.
    """
    query = db.query(models.Product)
    if category_id:
        query = query.filter(models.Product.category_id == category_id)
    if search:
        query = query.filter(models.Product.name.ilike(f"%{search}%"))
        
    return query.offset(skip).limit(limit).all()

@router.post("/", response_model=schemas.Product)
def add_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    db_product = models.Product(**product.dict())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    db_inv = models.Inventory(product_id=db_product.product_id, quantity_available=0, location="Main Warehouse")
    db.add(db_inv)
    db.commit()
    return db_product

@router.post("/supply")
def add_supply(supply: schemas.SupplyCreate, db: Session = Depends(get_db)):
    """
    Принять поставку (Управление запасами).
    Обновляет количество в таблице Inventory через триггер или вручную.
    """
    new_supply = models.Supply(**supply.dict())
    db.add(new_supply)
    
    inventory = db.query(models.Inventory).filter(models.Inventory.product_id == supply.product_id).first()
    if inventory:
        inventory.quantity_available += supply.quantity
    else:
        inventory = models.Inventory(product_id=supply.product_id, quantity_available=supply.quantity, location="Warehouse A")
        db.add(inventory)
        
    db.commit()
    return {"message": "Supply accepted and inventory updated"}