# app/routers/product_variants.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.database.session import get_db
from app.core.dependencies import require_manager
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.models.inventory import Inventory
from app.schemas.product import ProductVariantCreate, ProductVariantRead

router = APIRouter(
    prefix="/api/v1",
    tags=["Product Variants"]
)


# ====================================================================
# Hàm lấy biến thể an toàn với rollback
# ====================================================================
def get_variant_safe(db: Session, variant_id: int):
    try:
        return db.query(ProductVariant).filter(ProductVariant.id == variant_id).first()
    except SQLAlchemyError as e:
        db.rollback()
        print(f"Lỗi SQLAlchemy: {e}")
        return None


# ====================================================================
# Lấy danh sách biến thể theo product_id
# ====================================================================
@router.get("/products/{product_id}/variants", response_model=list[ProductVariantRead])
def list_variants_by_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(404, "Product không tồn tại")
    return product.variants


# ====================================================================
# Tạo biến thể mới với khả năng nhập kho ban đầu
# ====================================================================
@router.post(
    "/products/{product_id}/variants",
    response_model=ProductVariantRead,
    status_code=status.HTTP_201_CREATED
)
def create_variant(
    product_id: int,
    data: ProductVariantCreate,
    db: Session = Depends(get_db),
    manager=Depends(require_manager)
):
    # Kiểm tra sản phẩm
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(404, "Product không tồn tại")

    # Kiểm tra trùng size + color
    exists = (
        db.query(ProductVariant)
        .filter(
            ProductVariant.product_id == product_id,
            ProductVariant.size == data.size,
            ProductVariant.color == data.color,
        )
        .first()
    )
    if exists:
        raise HTTPException(400, "Biến thể size + color đã tồn tại")

    # Tạo variant mới với stock = 0
    variant = ProductVariant(
        product_id=product_id,
        size=data.size,
        color=data.color,
        stock=0,
    )
    db.add(variant)
    db.flush()  # lấy id variant mới

    # Nếu quantity > 0, tạo Inventory log và cập nhật stock
    if data.quantity > 0:
        inventory = Inventory(
            product_variant_id=variant.id,
            quantity=data.quantity,
            type="IN",
            note="Nhập kho ban đầu"
        )
        variant.stock += data.quantity
        db.add(inventory)

    db.commit()
    db.refresh(variant)
    return variant


# ====================================================================
# Update biến thể — chỉ cập nhật size/color, không cho phép update stock
# ====================================================================
@router.put("/variants/{variant_id}", response_model=ProductVariantRead)
def update_variant(
    variant_id: int,
    data: ProductVariantCreate,
    db: Session = Depends(get_db),
    manager=Depends(require_manager)
):
    variant = get_variant_safe(db, variant_id)
    if not variant:
        raise HTTPException(404, "Variant không tìm thấy")

    # Kiểm tra trùng size + color (ngoại trừ chính nó)
    exists = (
        db.query(ProductVariant)
        .filter(
            ProductVariant.product_id == variant.product_id,
            ProductVariant.size == data.size,
            ProductVariant.color == data.color,
            ProductVariant.id != variant.id
        )
        .first()
    )

    if exists:
        raise HTTPException(400, "Biến thể size + color đã tồn tại")

    # Chỉ cập nhật size/color
    variant.size = data.size
    variant.color = data.color

    db.commit()
    db.refresh(variant)
    return variant


# ====================================================================
# Xóa biến thể và tất cả inventory liên quan
# ====================================================================
@router.delete("/variants/{variant_id}", status_code=200)
def delete_variant(variant_id: int, db: Session = Depends(get_db)):
    variant = db.query(ProductVariant).filter(ProductVariant.id == variant_id).first()
    if not variant:
        raise HTTPException(404, "Variant not found")

    # Xóa tất cả inventory log của variant
    db.query(Inventory).filter(Inventory.product_variant_id == variant_id).delete()

    db.delete(variant)
    db.commit()

    return {"message": "Variant deleted successfully"}
