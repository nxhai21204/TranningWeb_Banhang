# app/routers/orders_router.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services.order_service import order_service
from app.core.security import require_active_user, require_manager

router = APIRouter(prefix="/api/v1/orders", tags=["Orders"])

@router.post("/create")
def create_order(db: Session = Depends(get_db), current_user=Depends(require_active_user)):
    return order_service.create_order_from_cart(db, current_user.id)

@router.get("/{order_id}")
def get_order(order_id: int, db: Session = Depends(get_db), current_user=Depends(require_active_user)):
    return order_service.get_order(db, order_id)

@router.put("/{order_id}/confirm")
def admin_confirm(order_id: int, db: Session = Depends(get_db), manager=Depends(require_manager)):
    return order_service.confirm_order_by_admin(db, order_id, manager)

@router.put("/{order_id}/cancel")
def cancel(order_id: int, db: Session = Depends(get_db), current_user=Depends(require_active_user)):
    # allow user to cancel own order or admin
    return order_service.cancel_order(db, order_id, current_user)
