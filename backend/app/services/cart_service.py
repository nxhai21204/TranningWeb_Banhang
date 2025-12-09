# app/services/cart_service.py
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.product_variant import ProductVariant
from app.models.product import Product, ProductImage


class CartService:
    def get_or_create_cart(self, db: Session, user_id: int):
        cart = db.query(Cart).filter(Cart.user_id == user_id).first()
        if not cart:
            cart = Cart(user_id=user_id)
            db.add(cart)
            db.commit()
            db.refresh(cart)
        return cart

    def add_item(self, db: Session, user_id: int, product_variant_id: int, quantity: int):
        cart = self.get_or_create_cart(db, user_id)
        pv = db.query(ProductVariant).filter(ProductVariant.id == product_variant_id).first()
        if not pv:
            raise HTTPException(404, "Variant not found")
        price = pv.price if hasattr(pv, "price") else pv.product.price
        item = db.query(CartItem).filter(CartItem.cart_id == cart.id, CartItem.product_variant_id == product_variant_id).first()
        if item:
            item.quantity += quantity
        else:
            item = CartItem(cart_id=cart.id, product_variant_id=product_variant_id, quantity=quantity, price=price)
            db.add(item)
        db.commit()
        db.refresh(item)
        return item

    def get_cart(self, db: Session, user_id: int):
        cart = self.get_or_create_cart(db, user_id)
        items = db.query(CartItem).filter(CartItem.cart_id == cart.id).all()
        total = sum(float(i.price) * i.quantity for i in items)
        return {"id": cart.id, "user_id": cart.user_id, "items": items, "total": total}

    def remove_item(self, db: Session, user_id: int, cart_item_id: int):
        cart = self.get_or_create_cart(db, user_id)
        item = db.query(CartItem).filter(CartItem.id == cart_item_id, CartItem.cart_id == cart.id).first()
        if not item:
            raise HTTPException(404, "Item not found")
        db.delete(item)
        db.commit()
        return True

cart_service = CartService()
