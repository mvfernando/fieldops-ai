from io import BytesIO

import pytest
from app.core.config import get_settings
from app.main import app
from fastapi.testclient import TestClient
from PIL import Image


@pytest.fixture(autouse=True)
def clear_settings_cache() -> None:
    get_settings.cache_clear()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def make_png() -> bytes:
    image = Image.new("RGB", (2, 2), color=(30, 60, 90))
    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()
