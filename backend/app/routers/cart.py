# app/routers/cart.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services.cart_service import cart_service
from app.schemas.cart import CartItemAdd, CartResponse
from app.core.security import require_active_user as require_user


router = APIRouter(prefix="/api/v1/cart", tags=["Cart"])

@router.post("/items", response_model=CartResponse)
def add_item_to_cart(item: CartItemAdd, db: Session = Depends(get_db), user=Depends(require_user)):
    try:
        cart = cart_service.add_item(db, user.id, item)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return cart

@router.get("/", response_model=CartResponse)
def get_cart(db: Session = Depends(get_db), user=Depends(require_user)):
    return cart_service.get_or_create_cart(db, user.id)

@router.put("/items/{item_id}", response_model=CartResponse)
def update_item(item_id:int, payload, db: Session = Depends(get_db), user=Depends(require_user)):
    try:
        cart = cart_service.update_item_quantity(db, user.id, item_id, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return cart

@router.delete("/items/{item_id}", response_model=CartResponse)
def remove_item(item_id:int, db: Session = Depends(get_db), user=Depends(require_user)):
    try:
        cart = cart_service.remove_item(db, user.id, item_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return cart

@router.post("/checkout", response_model=None, status_code=201)
def checkout(db: Session = Depends(get_db), user=Depends(require_user)):
    try:
        order = cart_service.checkout(db, user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return order
