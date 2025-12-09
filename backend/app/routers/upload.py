from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
from app.core.security import require_active_user
from app.services.storage_service import storage_service
import uuid
from io import BytesIO

router = APIRouter(prefix="/api/v1/upload", tags=["Upload"])

@router.post("/image", summary="Upload ảnh (User active)")
async def upload_image(
        file: UploadFile = File(...),
        _=Depends(require_active_user)
):
    ext = file.filename.split(".")[-1].lower()
    content_type = file.content_type

    if ext not in ["png", "jpg", "jpeg", "gif"]:
        raise HTTPException(status_code=400, detail="File không hợp lệ (Chỉ chấp nhận png, jpg, jpeg, gif)")

    file_name = f"{uuid.uuid4()}.{ext}"
    file_data = BytesIO(await file.read())

    try:
        # Sử dụng storage_service mock
        image_url = storage_service.upload_file(
            file_data=file_data,
            object_name=file_name,
            content_type=content_type
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Lỗi khi upload: {e}")

    return {
        "message": "Upload thành công",
        "file_name": file_name,
        "url": image_url
    }
