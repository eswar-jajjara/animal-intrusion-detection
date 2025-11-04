import os
import json
import uuid
from fastapi import FastAPI, File, UploadFile, Depends, HTTPException, Form
from fastapi.security import HTTPBearer
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from pydantic import BaseModel
from typing import List, Dict
import datetime
import aiofiles

# --- Configuration ---
SECRET_TOKEN = os.getenv("SECRET_TOKEN")
DATABASE_URL = "sqlite:///./detections.db"
STORAGE_PATH = "./storage"

# --- Database Setup ---
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Detection(Base):
    __tablename__ = "detections"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    image_path = Column(String)
    detections_json = Column(String)

Base.metadata.create_all(bind=engine)

# --- Pydantic Models ---
class DetectionLog(BaseModel):
    id: int
    timestamp: datetime.datetime
    image_path: str
    detections: List[Dict]

    class Config:
        orm_mode = True

# --- FastAPI App ---
app = FastAPI(title="Cloud Service")
security = HTTPBearer()

# Create storage directory if it doesn't exist
os.makedirs(STORAGE_PATH, exist_ok=True)

# --- Security Dependency ---
def verify_token(credentials = Depends(security)):
    if not SECRET_TOKEN or credentials.credentials != SECRET_TOKEN:
        raise HTTPException(status_code=403, detail="Invalid or missing token")
    return credentials

# --- API Endpoints ---
@app.post("/api/register", status_code=200)
async def register_device(payload: Dict):
    """Allows a node to announce its presence after role election."""
    print(f"Received registration from node: {payload}")
    # In a real app, you would store and track these nodes
    return {"message": "Registration successful"}

@app.post("/api/store", status_code=201, dependencies=[Depends(verify_token)])
async def store_detection(image: UploadFile = File(...), data: str = Form(...)):
    """Stores detection data and the associated image."""
    try:
        detection_data = json.loads(data)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON data in form.")

    # Save the image
    image_filename = f"{uuid.uuid4()}.jpg"
    image_path = os.path.join(STORAGE_PATH, image_filename)
    try:
        async with aiofiles.open(image_path, 'wb') as out_file:
            content = await image.read()
            await out_file.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save image: {e}")

    # Save detection record to the database
    db = SessionLocal()
    db_detection = Detection(
        image_path=image_path,
        detections_json=json.dumps(detection_data.get('detections', []))
    )
    db.add(db_detection)
    db.commit()
    db.refresh(db_detection)
    db.close()

    return {"message": "Detection stored successfully", "id": db_detection.id}

@app.get("/api/logs", response_model=List[DetectionLog])
async def get_logs(skip: int = 0, limit: int = 100):
    """Retrieves paginated detection logs."""
    db = SessionLocal()
    detections = db.query(Detection).offset(skip).limit(limit).all()
    db.close()
    
    # Manually parse the JSON string for the response model
    result = []
    for det in detections:
        result.append(DetectionLog(
            id=det.id,
            timestamp=det.timestamp,
            image_path=det.image_path,
            detections=json.loads(det.detections_json)
        ))
    return result

@app.post("/api/switch-role", dependencies=[Depends(verify_token)])
async def switch_role(payload: Dict):
    new_role = payload.get("new_role")
    print(f"Received request to switch role to: {new_role}")
    return {"message": f"Acknowledged. Role switch to {new_role} initiated. This is a simulated action."}

@app.post("/api/transfer_state", dependencies=[Depends(verify_token)])
async def transfer_state(payload: Dict):
    print(f"Received state transfer: {payload}")
    return {"message": "State received successfully."}

# --- Frontend Serving ---
# This will serve the built React app. 
# Make sure the frontend build output is in a 'build' or 'dist' directory
# and update the path accordingly.
app.mount("/", StaticFiles(directory="../frontend/dist", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
