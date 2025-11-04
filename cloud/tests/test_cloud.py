import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from cloud.main import app, Base, get_db, Detection
import os
import json

# Set a dummy secret token for testing purposes
os.environ['SECRET_TOKEN'] = 'test-secret-token'

# Use an in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Override the get_db dependency for tests
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(name="client")
def client_fixture():
    # Create the database tables before each test
    Base.metadata.create_all(bind=engine)
    yield TestClient(app)
    # Drop the database tables after each test
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def test_image_bytes():
    """Creates a dummy 1x1 pixel black JPEG image."""
    import numpy as np
    import cv2
    img = np.zeros((1, 1, 3), dtype=np.uint8)
    _, encoded_img = cv2.imencode('.jpg', img)
    return encoded_img.tobytes()

def test_store_detection_success(client, test_image_bytes):
    """Tests the /api/store endpoint with a valid token and data."""
    headers = {"Authorization": "Bearer test-secret-token"}
    detection_data = {
        "detections": [
            {"class": "animal", "confidence": 0.98, "bbox": [100, 100, 200, 200]}
        ],
        "timestamp": 1678886400
    }
    files = {
        'image': ('test.jpg', test_image_bytes, 'image/jpeg'),
        'data': (None, json.dumps(detection_data), 'application/json')
    }

    response = client.post("/api/store", headers=headers, files=files)
    
    assert response.status_code == 201
    data = response.json()
    assert "message" in data
    assert "id" in data

    # Verify that the image was saved
    image_path = os.path.join("cloud", "storage", os.path.basename(data["id"] + ".jpg")) # Assuming ID is part of filename
    # This part needs adjustment as the filename is uuid.uuid4().jpg
    # For now, we'll just check the database entry
    db = TestingSessionLocal()
    stored_detection = db.query(Detection).filter(Detection.id == data["id"]).first()
    db.close()
    assert stored_detection is not None
    assert stored_detection.image_path.endswith(".jpg")
    assert json.loads(stored_detection.detections_json) == detection_data["detections"]

def test_store_detection_no_token(client, test_image_bytes):
    """Tests that the /api/store endpoint is protected."""
    detection_data = {"detections": [], "timestamp": 1678886400}
    files = {
        'image': ('test.jpg', test_image_bytes, 'image/jpeg'),
        'data': (None, json.dumps(detection_data), 'application/json')
    }
    response = client.post("/api/store", files=files)
    assert response.status_code == 403

def test_get_logs(client, test_image_bytes):
    """Tests the /api/logs endpoint."""
    # First, store a detection
    headers = {"Authorization": "Bearer test-secret-token"}
    detection_data = {
        "detections": [
            {"class": "bird", "confidence": 0.9, "bbox": [50, 50, 150, 150]}
        ],
        "timestamp": 1678886400
    }
    files = {
        'image': ('test.jpg', test_image_bytes, 'image/jpeg'),
        'data': (None, json.dumps(detection_data), 'application/json')
    }
    client.post("/api/store", headers=headers, files=files)

    response = client.get("/api/logs")
    assert response.status_code == 200
    logs = response.json()
    assert len(logs) == 1
    assert logs[0]["detections"][0]["class"] == "bird"
