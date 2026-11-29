from io import BytesIO

from fastapi import UploadFile
from PIL import Image, UnidentifiedImageError


class ImageValidationError(ValueError):
    """Raised when an uploaded image cannot be accepted safely."""


async def validate_image(
    upload: UploadFile,
    *,
    allowed_mime_types: frozenset[str],
    max_size_bytes: int,
) -> tuple[bytes, str]:
    declared_mime = (upload.content_type or "").lower()
    if declared_mime not in allowed_mime_types:
        raise ImageValidationError("unsupported image MIME type")

    data = await upload.read(max_size_bytes + 1)
    if not data:
        raise ImageValidationError("image must not be empty")
    if len(data) > max_size_bytes:
        raise ImageValidationError("image exceeds the maximum upload size")

    try:
        with Image.open(BytesIO(data)) as image:
            image.verify()
            detected_format = (image.format or "").upper()
    except (UnidentifiedImageError, OSError) as exc:
        raise ImageValidationError("image is invalid or corrupted") from exc

    expected_formats = {"image/jpeg": "JPEG", "image/png": "PNG", "image/webp": "WEBP"}
    if expected_formats.get(declared_mime) != detected_format:
        raise ImageValidationError("image content does not match its MIME type")
    return data, declared_mime
