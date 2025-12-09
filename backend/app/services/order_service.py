from sqlalchemy.orm import Session
from fastapi import HTTPException
from decimal import Decimal

from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.inventory import Inventory
from app.models.inventory_log import InventoryLog
from app.models.product_variant import ProductVariant
from app.models.product import Product


class OrderService:

    # ============================
    # TẠO ĐƠN HÀNG
    # ============================
    def create_order(self, db: Session, user_id: int, items: list):
        if not items:
            raise HTTPException(400, "Danh sách sản phẩm trống")

        order = Order(
            user_id=user_id,
            status="pending",
            payment_status="unpaid",
            payment_method="COD",
            total_amount=0
        )
        db.add(order)
        db.commit()
        db.refresh(order)

        total = Decimal(0)

        for it in items:
            variant = db.query(ProductVariant).filter(ProductVariant.id == it.product_variant_id).first()
            if not variant:
                raise HTTPException(404, f"Variant {it.product_variant_id} không tồn tại")

            # --- kiểm kho ---
            if variant.stock < it.quantity:
                raise HTTPException(400, f"Hết hàng: {variant.size} - {variant.color}")

            # --- TRỪ KHO ---
            variant.stock -= it.quantity

            # --- GHI LOG ---
            log = InventoryLog(
                product_variant_id=variant.id,
                quantity=-it.quantity,
                type="order",
                note=f"Order {order.id}"
            )
            db.add(log)

            # --- TẠO ORDER ITEM ---
            oi = OrderItem(
                order_id=order.id,
                product_variant_id=variant.id,
                price=variant.price,
                quantity=it.quantity
            )
            db.add(oi)

            total += Decimal(variant.price) * it.quantity

        order.total_amount = total

        db.commit()
        db.refresh(order)
        return order


    # ============================
    # LẤY ĐƠN
    # ============================
    def get_order(self, db: Session, order_id: int):
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise HTTPException(404, "Order not found")
        return order


    # ============================
    # HỦY ĐƠN (HOÀN KHO)
    # ============================
    def cancel_order(self, db: Session, order_id: int, actor_user):
        order = self.get_order(db, order_id)

        if order.status == "canceled":
            raise HTTPException(400, "Đơn đã hủy trước đó")

        # --- hoàn kho nếu đã trừ ---
        order_items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()

        for oi in order_items:
            variant = db.query(ProductVariant).filter(ProductVariant.id == oi.product_variant_id).first()
            if variant:
                variant.stock += oi.quantity

                # log
                log = InventoryLog(
                    product_variant_id=variant.id,
                    quantity=oi.quantity,
                    type="cancel",
                    note=f"Cancel order {order.id}"
                )
                db.add(log)

        order.status = "canceled"
        order.payment_status = "refunded"

        db.commit()
        db.refresh(order)
        return order


    # ============================
    # TRẢ VỀ DỮ LIỆU ĐẸP CHO FRONTEND
    # ============================
    def get_order_detail_for_fe(self, db: Session, order_id: int):
        order = self.get_order(db, order_id)

        items_raw = (
            db.query(OrderItem, ProductVariant, Product)
            .join(ProductVariant, OrderItem.product_variant_id == ProductVariant.id)
            .join(Product, ProductVariant.product_id == Product.id)
            .filter(OrderItem.order_id == order.id)
            .all()
        )

        items = []
        for oi, v, p in items_raw:
            items.append({
                "id": oi.id,
                "product_variant_id": v.id,
                "quantity": oi.quantity,
                "price": float(oi.price),
                "size": v.size,
                "color": v.color,
                "product_name": p.name,
                "product_thumbnail": p.thumbnail if hasattr(p, "thumbnail") else None
            })

        return {
            "id": order.id,
            "status": order.status,
            "payment_status": order.payment_status,
            "payment_method": order.payment_method,
            "total_amount": float(order.total_amount),
            "created_at": order.created_at,
            "items": items
        }


order_service = OrderService()
