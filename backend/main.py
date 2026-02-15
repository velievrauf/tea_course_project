from fastapi import FastAPI
from .routers import products, orders, reports, batch, reviews

app = FastAPI(
    title="Tea Shop API",
    description="Веб-сервис магазина чая. Реализует: Каталог, Корзину, Управление складом, Отзывы.",
    version="2.0"
)

app.include_router(products.router)
app.include_router(orders.router)
app.include_router(reviews.router)
app.include_router(reports.router)
app.include_router(batch.router)

@app.get("/")
def root():
    return {"message": "Tea Shop API is running"}