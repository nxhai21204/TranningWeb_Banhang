# app/routers/cart_router.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services.cart_service import cart_service
from app.schemas.cart import CartItemCreate
from app.core.security import require_active_user

router = APIRouter(prefix="/api/v1/cart", tags=["Cart"])

@router.post("/add")
def add_to_cart(payload: CartItemCreate, db: Session = Depends(get_db), current_user=Depends(require_active_user)):
    return cart_service.add_item(db, current_user.id, payload.product_variant_id, payload.quantity)

@router.get("/", response_model=dict)
def get_my_cart(db: Session = Depends(get_db), current_user=Depends(require_active_user)):
    return cart_service.get_cart(db, current_user.id)

@router.delete("/item/{cart_item_id}")
def remove_item(cart_item_id: int, db: Session = Depends(get_db), current_user=Depends(require_active_user)):
    cart_service.remove_item(db, current_user.id, cart_item_id)
    return {"message": "Removed"}
