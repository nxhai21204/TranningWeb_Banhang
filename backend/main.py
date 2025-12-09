from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import logging

from app.core.logging import setup_logging
from app.database.engine import SessionLocal

# Import tất cả router
from app.routers import (
    users,
    products,
    product_variants,   # ⭐ THÊM QUAN TRỌNG
    inventory,
    orders,
    upload,
    category,
    auth,
    reports,
    cart
)

setup_logging()
app = FastAPI(title="Web Bán Quần Áo Backend")

# Static file (nếu dùng local storage)
app.mount("/static", StaticFiles(directory="static"), name="static")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include router
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(products.router)
app.include_router(product_variants.router)   # ⭐ PHẢI CÓ DÒNG NÀY
app.include_router(category.router)
app.include_router(inventory.router)
app.include_router(orders.router)
app.include_router(cart.router)
app.include_router(upload.router)
app.include_router(reports.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Clothing Store API"}
