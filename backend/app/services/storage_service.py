# app/services/storage_service.py
from pathlib import Path
import logging
from io import BytesIO
import shutil

class StorageService:
    def __init__(self, upload_dir: str = "static/uploads"):
        logging.getLogger(__name__).setLevel(logging.INFO)
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        logging.info(f"StorageService initialized. Files will be saved in '{self.upload_dir}'")

    # ============================
    # Upload file
    # ============================
    def upload_file(self, file_data: BytesIO, object_name: str, content_type: str = "application/octet-stream") -> str:
        """
        Lưu file vào thư mục local thay vì MinIO.
        Trả về URL tương đối để truy cập file.
        """
        file_path = self.upload_dir / object_name

        try:
            # Nếu file_data là BytesIO
            if hasattr(file_data, "read"):
                with file_path.open("wb") as f:
                    shutil.copyfileobj(file_data, f)
            else:
                # Nếu là file path
                shutil.copyfile(file_data, file_path)

            # Trả về đường dẫn public
            return f"/static/uploads/{object_name}"

        except Exception as e:
            logging.error(f"Upload file error: {e}")
            raise

    # ============================
    # Delete file
    # ============================
    def delete_file(self, object_name: str) -> bool:
        """
        Xóa file trong thư mục local
        """
        file_path = self.upload_dir / object_name
        try:
            if file_path.exists():
                file_path.unlink()
                return True
            # Nếu file không tồn tại, vẫn return True
            return True
        except Exception as e:
            logging.error(f"Delete file error: {e}")
            raise

# Singleton để dùng giống như cũ
storage_service = StorageService()
