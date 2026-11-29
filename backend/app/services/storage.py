from pathlib import Path
from uuid import uuid4


class PrivateImageStorage:
    def __init__(self, root: Path):
        self.root = root

    def save(self, image_bytes: bytes, mime_type: str) -> str:
        extension = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}[mime_type]
        self.root.mkdir(parents=True, exist_ok=True)
        name = f"{uuid4().hex}.{extension}"
        (self.root / name).write_bytes(image_bytes)
        return name

    def delete(self, reference: str | None) -> None:
        if not reference:
            return
        candidate = (self.root / reference).resolve()
        if candidate.parent != self.root.resolve():
            raise ValueError("invalid private image reference")
        candidate.unlink(missing_ok=True)
