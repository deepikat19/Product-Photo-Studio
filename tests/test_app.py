
import io
import pytest
from unittest.mock import patch
from PIL import Image

import app as application


@pytest.fixture
def client():

    application.app.config["TESTING"] = True

    with application.app.test_client() as test_client:
        yield test_client


def create_test_image():

    image = Image.new(
        "RGB",
        (100, 100),
        (255, 0, 0)
    )

    image_bytes = io.BytesIO()

    image.save(image_bytes, format="PNG")

    image_bytes.seek(0)

    return image_bytes


def fake_image_processing(
    input_path,
    output_path,
    background_color,
    aspect_ratio,
    resolution,
    add_shadow,
    background_style
):

    image = Image.new(
        "RGB",
        (800, 800),
        background_color
    )

    image.save(output_path)


def test_home_page(client):

    response = client.get("/")

    assert response.status_code == 200


@patch(
    "app.process_with_retry",
    side_effect=fake_image_processing
)
def test_batch_upload(mock_processing, client):

    response = client.post(
        "/upload",
        data={
            "product_images": [
                (create_test_image(), "product1.png"),
                (create_test_image(), "product2.png")
            ],
            "background_style": "solid",
            "background_color": "white",
            "aspect_ratio": "square",
            "resolution": "standard"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200

    assert response.mimetype == "application/zip"

    assert mock_processing.call_count == 2


def test_invalid_background(client):

    response = client.post(
        "/upload",
        data={
            "product_images": (
                create_test_image(),
                "product.png"
            ),
            "background_style": "invalid",
            "background_color": "white",
            "aspect_ratio": "square",
            "resolution": "standard"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400


def test_more_than_20_images(client):

    image_files = [
        (create_test_image(), f"product{i}.png")
        for i in range(21)
    ]

    response = client.post(
        "/upload",
        data={
            "product_images": image_files,
            "background_style": "solid",
            "background_color": "white",
            "aspect_ratio": "square",
            "resolution": "standard"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400
    
def test_retry_after_temporary_failure():

    from unittest.mock import patch

    with patch(
        "app.create_white_background",
        side_effect=[
            RuntimeError("Temporary failure"),
            None
        ]
    ) as mock_processing:

        application.process_with_retry(
            "fake_input.png",
            "fake_output.png",
            (255, 255, 255),
            "square",
            "standard",
            False,
            "solid"
        )

        assert mock_processing.call_count == 2
        
def test_cost_guard_rejects_over_limit(client, monkeypatch):

    monkeypatch.setattr(application, "VERTEX_AI_ENABLED", True)
    monkeypatch.setattr(application, "ESTIMATED_COST_PER_IMAGE_USD", 0.11)
    monkeypatch.setattr(application, "MAX_RUN_COST_USD", 1.00)

    image_files = [
        (create_test_image(), f"product{i}.png")
        for i in range(10)
    ]

    response = client.post("/upload", data={
        "product_images": image_files,
        "background_style": "solid",
        "background_color": "white",
        "aspect_ratio": "square",
        "resolution": "standard"
    }, content_type="multipart/form-data")

    assert response.status_code == 400
    assert b"exceeding" in response.data
    

def test_partial_batch_failure(client):
    from unittest.mock import patch
    import zipfile

    call_count = [0]

    def process_with_one_failure(input_path, output_path, *args):
        call_count[0] += 1

        # Second image ko intentionally fail karenge
        if call_count[0] == 2:
            raise RuntimeError("Simulated processing failure")

        image = Image.new("RGB", (800, 800), (255, 255, 255))
        image.save(output_path)

    with patch(
        "app.process_with_retry",
        side_effect=process_with_one_failure
    ):
        response = client.post("/upload", data={
            "product_images": [
                (create_test_image(), "product1.png"),
                (create_test_image(), "product2.png")
            ],
            "background_style": "solid",
            "background_color": "white",
            "aspect_ratio": "square",
            "resolution": "standard"
        }, content_type="multipart/form-data")

    assert response.status_code == 200
    assert response.mimetype == "application/zip"

    with zipfile.ZipFile(io.BytesIO(response.data)) as zip_file:
        report = zip_file.read("processing_report.txt").decode()

    assert "product1.png" in report
    assert "product2.png" in report
    assert "SUCCESS" in report
    assert "FAILED" in report
