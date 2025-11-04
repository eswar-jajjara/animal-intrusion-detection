import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import os

# Set a dummy secret token for testing purposes
os.environ['SECRET_TOKEN'] = 'test-secret-token'

# Mock the YOLO model before importing the app
@pytest.fixture(autouse=True)
def mock_yolo():
    with patch('ultralytics.YOLO') as mock_yolo_class:
        mock_model = MagicMock()
        # Configure the mock model to return a predictable result
        mock_model.names = {0: 'animal'}
        mock_box = MagicMock()
        mock_box.cls = 0
        mock_box.conf = 0.95
        mock_box.xyxy = [[10, 20, 30, 40]]
        mock_result = MagicMock()
        mock_result.boxes = [mock_box]
        mock_model.return_value = [mock_result]
        mock_yolo_class.return_value = mock_model
        yield

# Now, import the app
from fog.main import app

client = TestClient(app)

@pytest.fixture
def test_image_bytes():
    """Creates a dummy 1x1 pixel black JPEG image."""
    import numpy as np
    import cv2
    img = np.zeros((1, 1, 3), dtype=np.uint8)
    _, encoded_img = cv2.imencode('.jpg', img)
    return encoded_img.tobytes()

def test_detect_endpoint_success(test_image_bytes):
    """Tests the /api/detect endpoint with a valid token and a mock model."""
    headers = {"Authorization": "Bearer test-secret-token"}
    files = {'frame': ('test.jpg', test_image_bytes, 'image/jpeg')}

    # Mock the requests.post call to the cloud service
    with patch('requests.post') as mock_post:
        mock_response = MagicMock()
        mock_response.status_code = 201
        mock_post.return_value = mock_response

        response = client.post("/api/detect", headers=headers, files=files)
        
        assert response.status_code == 200
        data = response.json()
        assert "detections" in data
        assert len(data["detections"]) == 1
        detection = data["detections"][0]
        assert detection["class"] == "animal"
        assert detection["confidence"] > 0.9
        assert detection["bbox"] == [10, 20, 30, 40]
        # Verify that the cloud forwarder was called
        mock_post.assert_called_once()

def test_detect_endpoint_no_token(test_image_bytes):
    """Tests that the endpoint is protected."""
    files = {'frame': ('test.jpg', test_image_bytes, 'image/jpeg')}
    response = client.post("/api/detect", files=files)
    assert response.status_code == 403 # FastAPI returns 403 for invalid auth, not 401

def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"health": "healthy"}
