from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/reviews", tags=["Reviews & Complaints"])

@router.post("/", response_model=schemas.Review)
def add_review(review: schemas.ReviewCreate, db: Session = Depends(get_db)):
    """
    Оставить отзыв или рекламацию.
    """
    new_review = models.Review(**review.dict())
    db.add(new_review)
    db.commit()
    db.refresh(new_review)
    return new_review

@router.get("/product/{product_id}", response_model=List[schemas.Review])
def get_product_reviews(product_id: int, db: Session = Depends(get_db)):
    return db.query(models.Review).filter(models.Review.product_id == product_id).all()