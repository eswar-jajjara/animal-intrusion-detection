#!/bin/bash
MODEL_FILE="yolov8n.pt"

if [ -f "$MODEL_FILE" ]; then
    echo "$MODEL_FILE already exists, skipping download."
else
    echo "Downloading YOLOv8n model..."
    wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt -O $MODEL_FILE
    echo "Download complete."
fi
