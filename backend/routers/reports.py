from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from ..database import get_db

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/sales-by-customer")
def report_sales_by_customer(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT * FROM salesbycustomer LIMIT 20"))
    return [dict(row._mapping) for row in result]

@router.get("/low-inventory")
def report_low_inventory(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT * FROM inventorystatus WHERE status = 'Low Stock' LIMIT 20"))
    return [dict(row._mapping) for row in result]

@router.get("/top-products")
def report_top_products(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT * FROM sales_report() LIMIT 10"))
    return [dict(row._mapping) for row in result]