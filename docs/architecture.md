# Architecture Overview

This document outlines the architecture of the Edge-Based Animal Intrusion Detection & Smart Crop AI Shield system.

## Core Components

The system is composed of three main logical components: **Edge**, **Fog**, and **Cloud**. These components can be deployed across 2 or 3 physical laptops on the same Wi-Fi network.

### 1. Edge Device

*   **Role:** Responsible for local data acquisition.
*   **Functionality:**
    *   Captures video frames from a webcam using OpenCV.
    *   Downsamples frames to a configurable FPS.
    *   Sends frames to the Fog service for object detection.
    *   Implements retry logic and buffering if the Fog service is unreachable.

### 2. Fog Service

*   **Role:** Acts as an intermediary for real-time processing and data forwarding.
*   **Functionality:**
    *   Receives frames from Edge devices.
    *   Performs lightweight object detection (e.g., YOLOv8n) on the frames.
    *   Returns detection results (object class, confidence, bounding box) to the Edge device.
    *   Forwards detection summaries and selected frames to the Cloud service for storage and further analysis.
    *   Implements retry logic and buffering if the Cloud service is unreachable.

### 3. Cloud Service

*   **Role:** Centralized data storage, logging, and user interface hosting.
*   **Functionality:**
    *   Registers and manages connected Edge and Fog devices.
    *   Stores detection records (metadata and images) in a SQLite database.
    *   Provides paginated access to detection logs.
    *   Serves the React-based web frontend.

### 4. Frontend

*   **Role:** User interface for monitoring and control.
*   **Functionality:**
    *   Dashboard displaying device statuses and a list of detections.
    *   Device view for live snapshots from Edge devices.
    *   Role-selection UI for configuring 2-laptop or 3-laptop setups.
    *   Manual role override options.

## Communication Flow

```mermaid
graph TD
    Edge -- Webcam Capture --> Edge
    Edge -- POST /api/detect (Frame) --> Fog
    Fog -- YOLO Detection --> Fog
    Fog -- JSON Detections --> Edge
    Fog -- POST /api/store (Summary + Frame) --> Cloud
    Cloud -- Stores Detections & Images --> Database & Storage
    Frontend -- GET /api/logs --> Cloud
    Frontend -- Serves Static Files --> Cloud
    Discovery -- UDP Broadcast --> All Nodes
    All Nodes -- Role Election --> All Nodes
    Elected Nodes -- POST /api/register --> Cloud
```

## Role Election & Discovery

*   **Mechanism:** UDP broadcast-based discovery on a configurable port (default 9999).
*   **Process:** Nodes broadcast their presence and listen for others.
*   **Role Assignment:**
    *   **3 Laptops:** One Edge (with webcam), one Fog, one Cloud.
    *   **2 Laptops:** One Edge (with webcam), one combined Fog+Cloud.
*   **Tie-breaker:** Deterministic selection based on lowest IP address or UUID (configurable).
*   **Override:** Roles can be manually overridden via CLI flags.
*   **Registration:** After election, nodes register with the Cloud service via `/api/register`.

## Security

*   All critical API endpoints (`/api/detect`, `/api/store`, `/api/switch-role`, `/api/transfer_state`) require an `Authorization: Bearer <SECRET_TOKEN>` header.
*   The `SECRET_TOKEN` is generated and managed via a `.env` file.

## Resilience

*   **Edge to Fog:** If Fog is down, Edge buffers frames and flushes when Fog is back online.
*   **Fog to Cloud:** If Cloud is down, Fog buffers detection summaries and frames, retrying forwarding when Cloud is back online.

## Technologies Used

*   **Backend/Edge:** Python 3.11+
*   **Web Frameworks:** FastAPI (Fog, Cloud)
*   **Frontend:** React (Vite)
*   **Object Detection:** Ultralytics YOLO (with MobileNet SSD switch capability planned)
*   **Image Processing:** OpenCV
*   **Database:** SQLite (via SQLAlchemy)
*   **Containerization:** Docker, Docker Compose

This architecture provides a distributed, resilient, and scalable solution for edge-based animal intrusion detection.
