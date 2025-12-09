from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


# Schema cho Thống kê Doanh số
class SalesReport(BaseModel):
    period: str = Field(..., description="Thời điểm bắt đầu của chu kỳ (ISO Format)")
    total_orders: int = Field(..., description="Tổng số đơn hàng")
    total_sales: float = Field(..., description="Tổng doanh thu")

    model_config = {"from_attributes": True}


# Schema cho Sản phẩm bán chạy
class TopSellingVariant(BaseModel):
    variant_id: int
    product_id: int
    size: str
    color: str
    total_quantity_sold: int

    model_config = {"from_attributes": True}