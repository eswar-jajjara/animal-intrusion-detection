import cv2
import numpy as np
from fastapi import FastAPI, File, UploadFile, Depends, HTTPException, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import os
import requests
from typing import List, Dict
from collections import deque
import time

# --- Configuration ---
SECRET_TOKEN = os.getenv("SECRET_TOKEN")
DETECTION_MODEL = os.getenv("DETECTION_MODEL", "yolov8n.pt")
CLOUD_HOST = os.getenv("CLOUD_HOST", "http://127.0.0.1:8002")
MAX_BUFFER_SIZE = int(os.getenv("MAX_BUFFER_SIZE", 100))

app = FastAPI(title="Fog Service")
security = HTTPBearer()

# --- YOLO Model Loading ---
try:
    from ultralytics import YOLO
    model = YOLO(f"/app/models/{DETECTION_MODEL}")
    print("YOLO model loaded successfully.")
except (ImportError, FileNotFoundError):
    print(f"Warning: YOLO model not found at /app/models/{DETECTION_MODEL}. Using dummy detector.")
    model = None

# --- Cloud Forwarding Buffer ---
cloud_buffer = deque(maxlen=MAX_BUFFER_SIZE)

# --- Security Dependency ---
def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if not SECRET_TOKEN or credentials.credentials != SECRET_TOKEN:
        raise HTTPException(status_code=403, detail="Invalid or missing token")
    return credentials

# --- Dummy Detector ---
def dummy_detector(frame):
    """Returns a dummy detection result."""
    return [{
        "class": "animal_placeholder",
        "confidence": 0.99,
        "bbox": [10, 10, 50, 50]
    }]

# --- API Endpoints ---
@app.post("/api/detect", dependencies=[Depends(verify_token)])
async def detect_objects(frame: UploadFile = File(...)):
    """Accepts an image file, runs detection, and returns results."""
    contents = await frame.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if model:
        results = model(img)
        detections = []
        for result in results:
            for box in result.boxes:
                detections.append({
                    "class": model.names[int(box.cls)],
                    "confidence": float(box.conf),
                    "bbox": [int(x) for x in box.xyxy[0]]
                })
    else:
        detections = dummy_detector(img)

    if detections:
        print(f"Detections found: {detections}")
        # Forward to cloud service
        forward_to_cloud(detections, contents)
    
    return {"detections": detections}

@app.get("/api/status")
def get_status():
    return {"status": "ok", "model_loaded": model is not None, "buffered_items": len(cloud_buffer)}

@app.get("/api/health")
def get_health():
    # Simple health check, can be expanded
    return {"health": "healthy"}

@app.post("/api/switch-role", dependencies=[Depends(verify_token)])
async def switch_role(payload: Dict):
    new_role = payload.get("new_role")
    print(f"Received request to switch role to: {new_role}")
    # In a real implementation, this would trigger a graceful shutdown
    # of the current service and startup of the new one.
    # It might involve stopping the uvicorn server and launching a new process.
    # This is a placeholder for that complex logic.
    return {"message": f"Acknowledged. Role switch to {new_role} initiated. This is a simulated action."}

@app.post("/api/transfer_state", dependencies=[Depends(verify_token)])
async def transfer_state(payload: Dict):
    # This endpoint would be called by a node that is giving up its role
    # to transfer its state (e.g., buffered data) to the new node.
    print(f"Received state transfer: {payload}")
    return {"message": "State received successfully."}

# --- Helper Functions ---
def forward_to_cloud(detections: List[Dict], image_bytes: bytes):
    """Forwards detection data and the image to the cloud service."""
    payload = {
        "detections": detections,
        "timestamp": time.time()
    }
    files = {
        'image': ('detection.jpg', image_bytes, 'image/jpeg'),
        'data': ('data.json', str(payload), 'application/json')
    }
    headers = {
        "Authorization": f"Bearer {SECRET_TOKEN}"
    }
    try:
        response = requests.post(f"{CLOUD_HOST}/api/store", files=files, headers=headers, timeout=5)
        if response.status_code == 201:
            print("Successfully forwarded detection to cloud.")
            return True
        else:
            print(f"Cloud service returned an error: {response.status_code} {response.text}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"Failed to connect to cloud service: {e}")
        return False

# --- Background Task for Buffer Flushing ---
@app.on_event("startup")
async def startup_event():
    # This is a simplified example. A more robust solution would use
    # a background task library like asyncio-background or arq.
    import asyncio
    async def flush_cloud_buffer():
        while True:
            if cloud_buffer:
                print(f"Attempting to flush cloud buffer ({len(cloud_buffer)} items)")
                data = cloud_buffer.popleft()
                if not forward_to_cloud(data['detections'], data['image']):
                    cloud_buffer.appendleft(data) # Put it back if it fails
                    print("Failed to flush, will retry later.")
            await asyncio.sleep(10) # Check every 10 seconds
    asyncio.create_task(flush_cloud_buffer())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
