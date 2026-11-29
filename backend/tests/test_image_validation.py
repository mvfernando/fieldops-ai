from io import BytesIO

import pytest
from app.services.image_validation import ImageValidationError, validate_image
from fastapi import UploadFile
from starlette.datastructures import Headers

from .conftest import make_png


@pytest.mark.asyncio
async def test_upload_larger_than_limit_is_rejected():
    upload = UploadFile(
        filename="image.png",
        file=BytesIO(make_png()),
        headers=Headers({"content-type": "image/png"}),
    )

    with pytest.raises(ImageValidationError, match="maximum upload size"):
        await validate_image(upload, allowed_mime_types=frozenset({"image/png"}), max_size_bytes=1)
