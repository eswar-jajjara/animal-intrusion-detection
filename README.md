# Edge-Based Animal Intrusion Detection & Smart Crop AI Shield

This repository contains the source code for an Edge-Based Animal Intrusion Detection & Smart Crop AI Shield. The system is designed to run on a local network of 2 or 3 laptops to detect animal intrusions and protect crops using AI.

## Features

*   **Distributed Architecture:** Edge, Fog, and Cloud services designed for deployment across multiple laptops.
*   **AI-Powered Detection:** Utilizes Ultralytics YOLO for efficient object detection on edge-captured frames.
*   **Real-time Processing:** Fog service processes frames and provides immediate detection feedback.
*   **Data Persistence:** Cloud service stores detection records and images using SQLite.
*   **Intuitive Frontend:** React-based web interface for monitoring device statuses, viewing detections, and configuring roles.
*   **Robust Discovery & Role Election:** UDP broadcast-based mechanism for automatic device discovery and role assignment.
*   **Resilience:** Buffering and retry logic for seamless operation even if services are temporarily unreachable.
*   **Containerization:** Dockerfiles and `docker-compose.yml` for easy local development and testing.
*   **Configurable:** Environment variables for easy setup and customization.

## Architecture Overview

For a detailed understanding of the system's design and component interactions, please refer to the [Architecture Document](docs/architecture.md).

## Getting Started

Follow these steps to set up and run the system on your local network.

### Prerequisites

Ensure you have the following installed on all participating laptops:

*   **Python 3.11+**
*   **pip**
*   **Git**
*   **Webcam** (on at least one Edge device)
*   **Network Connectivity** (all laptops on the same Wi-Fi)
*   **Node.js & npm** (for frontend build on the Cloud laptop)
*   **Docker & Docker Compose** (optional, for containerized testing)

### Installation

1.  **Clone the Repository**
    On each laptop, open a terminal and clone the project:
    ```bash
    git clone https://github.com/your-repo/animal-intrusion-detection.git
    cd animal-intrusion-detection
    ```

2.  **Create and Configure `.env` File**
    Copy the example environment file and generate a unique `SECRET_TOKEN`. **This token must be identical across all laptops.**
    ```bash
    cp .env.example .env
    ./scripts/generate_keys.sh
    ```
    *Copy the generated `SECRET_TOKEN` from the `.env` file on one laptop to the `.env` files on all other laptops.*

3.  **Install Python Dependencies**
    For each service you plan to run on a laptop, install its Python dependencies:
    *   **Edge Laptop:** `pip install -r edge/requirements.txt`
    *   **Fog Laptop:** `pip install -r fog/requirements.txt`
    *   **Cloud Laptop:** `pip install -r cloud/requirements.txt`

4.  **Download YOLO Model (Fog Service)**
    On the laptop(s) designated as Fog (or Fog+Cloud), download the YOLO model:
    ```bash
    ./models/get_models.sh
    ```

5.  **Build Frontend (Cloud Service)**
    On the laptop designated as Cloud (or Fog+Cloud), build the frontend. This creates the `dist` folder served by the Cloud service.
    ```bash
    cd frontend
    npm install
    npm run build
    cd ..
    ```

## Running the System

The system supports both 2-laptop and 3-laptop deployments. You can use automatic role election or manual overrides.

### 3-Laptop Setup

Each core service runs on a dedicated laptop. Replace `<IP_OF_..._LAPTOP>` with the actual IP addresses of your machines.

*   **Laptop A (Edge)**
    ```bash
    ./scripts/start_edge.sh --fog-host http://<IP_OF_FOG_LAPTOP>:8001
    ```

*   **Laptop B (Fog)**
    ```bash
    ./scripts/start_fog.sh --cloud-host http://<IP_OF_CLOUD_LAPTOP>:8002
    ```

*   **Laptop C (Cloud)**
    ```bash
    ./scripts/start_cloud.sh
    ```

### 2-Laptop Setup

One laptop runs Edge, the other runs combined Fog and Cloud services.

*   **Laptop A (Edge)**
    ```bash
    ./scripts/start_edge.sh --fog-host http://<IP_OF_FOG_CLOUD_LAPTOP>:8001
    ```

*   **Laptop B (Fog+Cloud Combined)**
    ```bash
    # Start Fog in background, then Cloud in foreground
    ./scripts/start_fog.sh --cloud-host http://127.0.0.1:8002 &
    ./scripts/start_cloud.sh
    ```

### Role Override

You can manually assign roles using the `--role` argument with `scripts/discovery.py` or directly when starting services if supported. For example:

```bash
python scripts/discovery.py --role edge
```

### Viewing the Frontend

Once the Cloud service is running (on Laptop C in 3-laptop setup, or Laptop B in 2-laptop setup), open a web browser and navigate to:

`http://<IP_OF_CLOUD_LAPTOP>:8002`

## Local Testing with Docker Compose

For a quick local test of all services running in containers on a single machine:

1.  Ensure Docker and Docker Compose are installed.
2.  From the project root directory, run:
    ```bash
    docker-compose up --build
    ```
    *Note: The Dockerized Edge service will not have webcam access; it will simulate sending frames.*
3.  Access the frontend at `http://localhost:8002`.
4.  To stop the services:
    ```bash
    docker-compose down
    ```

## Role Switching Utility

Use `scripts/role_switch.py` to dynamically change a node's role at runtime. This utility sends a request to the target node's `/api/switch-role` endpoint.

```bash
python scripts/role_switch.py --target-ip <NODE_IP> --target-port <NODE_PORT> --new-role <ROLE>
```

## Troubleshooting

Encountering issues? Refer to the [Troubleshooting Guide](docs/troubleshooting.md) for common problems and solutions.

## Contributing

Contributions are welcome! Please refer to our contributing guidelines (coming soon).

## License

This project is licensed under the MIT License - see the LICENSE file for details (coming soon).