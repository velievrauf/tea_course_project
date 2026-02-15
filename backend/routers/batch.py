from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/batch", tags=["Batch Operations"])

@router.post("/import-products")
def batch_import_products(data: schemas.BatchImportRequest, db: Session = Depends(get_db)):
    """
    Массовая загрузка товаров одной транзакцией.
    """
    imported_count = 0
    errors = []
    
    try:
        for prod in data.products:
            new_prod = models.Product(**prod.dict())
            db.add(new_prod)
            imported_count += 1
        
        db.commit()
        return {"status": "success", "imported": imported_count}
        
    except Exception as e:
        db.rollback()
        # В реальной системе писали бы в лог ошибок
        raise HTTPException(status_code=400, detail=f"Batch import failed: {str(e)}")