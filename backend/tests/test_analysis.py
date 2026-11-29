from .conftest import make_png


def upload_fields(description: str = "The boiler makes an unusual noise."):
    return {"description": description}


def test_valid_image_and_description_return_valid_mock_analysis(client):
    response = client.post(
        "/api/analyse",
        data=upload_fields(),
        files={"image": ("unsafe-original-name.png", make_png(), "image/png")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["provider"] == "mock"
    assert payload["observation"]["user_reported"] == ["The boiler makes an unusual noise."]
    assert payload["equipment"]["brand"] is None
    assert payload["equipment"]["model"] is None
    assert payload["equipment"]["serial_number"] is None


def test_empty_description_is_rejected(client):
    response = client.post(
        "/api/analyse",
        data=upload_fields("   "),
        files={"image": ("image.png", make_png(), "image/png")},
    )

    assert response.status_code == 422
    assert "description" in response.json()["detail"]


def test_unsupported_mime_is_rejected(client):
    response = client.post(
        "/api/analyse",
        data=upload_fields(),
        files={"image": ("image.txt", b"not an image", "text/plain")},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "unsupported image MIME type"


def test_mismatched_mime_and_content_is_rejected(client):
    response = client.post(
        "/api/analyse",
        data=upload_fields(),
        files={"image": ("image.png", make_png(), "image/jpeg")},
    )

    assert response.status_code == 422
    assert "does not match" in response.json()["detail"]


def test_safety_signal_gets_conservative_result_without_repair_instructions(client):
    response = client.post(
        "/api/analyse",
        data=upload_fields("There is smoke near an exposed wire."),
        files={"image": ("image.png", make_png(), "image/png")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["priority"]["suggested"] == "urgent_review"
    assert payload["safety_flags"] == ["potential_safety_signal"]
    assert "repair" not in payload["safe_next_step"].lower()
