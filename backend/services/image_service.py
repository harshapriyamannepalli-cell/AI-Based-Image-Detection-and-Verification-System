import os
import uuid
from pathlib import Path
from werkzeug.utils import secure_filename
from PIL import Image
from config import Config

class ImageService:
    @staticmethod
    def is_allowed_file(filename: str) -> bool:
        """
        Check if the file has an allowed extension.
        """
        if "." not in filename:
            return False
        ext = filename.rsplit(".", 1)[1].lower()
        return ext in Config.ALLOWED_EXTENSIONS

    @staticmethod
    def save_uploaded_image(file_obj) -> dict:
        """
        Validates, securely renames, and saves an uploaded image file.
        Returns file metadata and stored path.
        """
        if not file_obj or file_obj.filename == "":
            raise ValueError("No file provided or empty filename.")

        orig_filename = secure_filename(file_obj.filename)
        if not ImageService.is_allowed_file(orig_filename):
            raise ValueError(
                f"Invalid file extension. Allowed extensions: {', '.join(Config.ALLOWED_EXTENSIONS)}"
            )

        # Generate unique filename to avoid collision
        ext = orig_filename.rsplit(".", 1)[1].lower()
        unique_id = uuid.uuid4().hex[:12]
        saved_filename = f"scan_{unique_id}.{ext}"
        saved_path = Config.UPLOAD_FOLDER / saved_filename

        # Save to disk
        file_obj.save(str(saved_path))
        file_size = os.path.getsize(str(saved_path))

        # Validate with Pillow to ensure it's a genuine image
        try:
            with Image.open(str(saved_path)) as img:
                img.verify()
            
            # Reopen to read dimensions after verify()
            with Image.open(str(saved_path)) as img:
                width, height = img.size
        except Exception as e:
            if saved_path.exists():
                os.remove(str(saved_path))
            raise ValueError(f"Uploaded file is corrupted or not a valid image format: {e}")

        return {
            "saved_filename": saved_filename,
            "original_filename": orig_filename,
            "file_path": str(saved_path),
            "file_size_bytes": file_size,
            "width": width,
            "height": height
        }
