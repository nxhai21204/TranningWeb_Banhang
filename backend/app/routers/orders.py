from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.models.order import Order
from app.schemas.order import OrderCreate, OrderRead, OrderUpdate
from app.database.session import get_db
from app.core.dependencies import require_active_user, require_manager
from app.services.order_service import order_service
from app.models.user import User


router = APIRouter(prefix="/api/v1/orders", tags=["Orders"])


# ========================
# TẠO ĐƠN HÀNG
# ========================
@router.post("/", response_model=OrderRead)
def create_order(
    payload: OrderCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_active_user)
):
    order = order_service.create_order(db, user.id, payload.items)
    return order_service.get_order_detail_for_fe(db, order.id)


# ========================
# XEM CHI TIẾT ĐƠN
# ========================
@router.get("/{order_id}", response_model=OrderRead)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    user=Depends(require_active_user)
):
    order = order_service.get_order(db, order_id)

    if user.role == "user" and order.user_id != user.id:
        raise HTTPException(403, "Không có quyền xem đơn này")

    return order_service.get_order_detail_for_fe(db, order_id)


# ========================
# DANH SÁCH ĐƠN
# ========================
@router.get("/", response_model=List[OrderRead])
def list_orders(
    db: Session = Depends(get_db),
    user=Depends(require_active_user)
):
    if user.role in ["admin", "manager"]:
        orders = db.query(Order).all()
    else:
        orders = db.query(Order).filter(Order.user_id == user.id).all()

    return [order_service.get_order_detail_for_fe(db, o.id) for o in orders]


# ========================
# HỦY ĐƠN (USER + ADMIN)
# ========================
@router.put("/{order_id}/cancel", response_model=OrderRead)
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    user=Depends(require_active_user)
):
    order = order_service.get_order(db, order_id)

    if user.role == "user":
        if order.user_id != user.id:
            raise HTTPException(403, "Không có quyền")
        if order.status not in ["pending"]:
            raise HTTPException(400, "User chỉ được hủy đơn pending")

    order_service.cancel_order(db, order_id, user)
    return order_service.get_order_detail_for_fe(db, order_id)


# ========================
# XÁC NHẬN GIAO HÀNG
# ========================
@router.put("/{order_id}/deliver", response_model=OrderRead)
def deliver_order(
    order_id: int,
    db: Session = Depends(get_db),
    manager=Depends(require_manager)
):
    order = order_service.get_order(db, order_id)

    if order.status not in ["confirmed", "shipping"]:
        raise HTTPException(400, "Không thể giao đơn ở trạng thái này")

    order.status = "delivered"
    order.payment_status = "paid"

    db.commit()
    db.refresh(order)

    return order_service.get_order_detail_for_fe(db, order.id)


# ========================
# ĐỔI PHƯƠNG THỨC THANH TOÁN
# ========================
@router.put("/{order_id}/payment-method", response_model=OrderRead)
def update_payment_method(
    order_id: int,
    method: str,
    db: Session = Depends(get_db),
    user=Depends(require_active_user)
):
    if method not in ["COD", "MOMO", "VNPAY"]:
        raise HTTPException(400, "Phương thức không hợp lệ")

    order = order_service.get_order(db, order_id)

    if order.user_id != user.id:
        raise HTTPException(403, "Không có quyền đổi")

    if order.status != "pending":
        raise HTTPException(400, "Chỉ đổi khi đơn pending")

    order.payment_method = method
    db.commit()
    db.refresh(order)

    return order_service.get_order_detail_for_fe(db, order_id)
