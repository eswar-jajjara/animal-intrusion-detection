# Deployment Guide

This guide explains how to deploy and run the Edge-Based Animal Intrusion Detection & Smart Crop AI Shield on your local network.

## Prerequisites

Before you begin, ensure you have the following installed on all participating laptops:

*   **Python 3.11+**: For running backend and edge scripts.
*   **pip**: Python package installer.
*   **Git**: For cloning the repository.
*   **Webcam**: At least one laptop designated as the Edge device must have a functional webcam.
*   **Network Connectivity**: All laptops must be on the same Wi-Fi network and able to communicate with each other (check firewall settings if you encounter issues).
*   **Node.js & npm (for Frontend development/build)**: Only needed if you plan to modify or rebuild the frontend. The Cloud service will serve a pre-built frontend.
*   **Docker & Docker Compose (Optional)**: For local multi-service testing using containers.

## Installation Steps

1.  **Clone the Repository**
    On each laptop, open a terminal or command prompt and clone the project:
    ```bash
    git clone https://github.com/your-repo/animal-intrusion-detection.git
    cd animal-intrusion-detection
    ```

2.  **Create and Configure `.env` File**
    Copy the example environment file and then generate a unique `SECRET_TOKEN`.
    ```bash
    cp .env.example .env
    # Run the script to generate a token and update .env
    ./scripts/generate_keys.sh
    ```
    **Important:** Ensure the `SECRET_TOKEN` in the `.env` file is identical across all laptops. You can copy the generated token from one laptop's `.env` file to the others.

3.  **Install Python Dependencies**
    For each service you plan to run on a laptop, install its Python dependencies:
    *   **Edge Laptop:**
        ```bash
        pip install -r edge/requirements.txt
        ```
    *   **Fog Laptop:**
        ```bash
        pip install -r fog/requirements.txt
        ```
    *   **Cloud Laptop:**
        ```bash
        pip install -r cloud/requirements.txt
        ```

4.  **Download YOLO Model (Fog Service)**
    On the laptop(s) designated as Fog (or Fog+Cloud), download the YOLO model:
    ```bash
    ./models/get_models.sh
    ```

5.  **Build Frontend (Cloud Service)**
    On the laptop designated as Cloud (or Fog+Cloud), you need to build the frontend. This will create the `dist` folder that the Cloud service serves.
    ```bash
    cd frontend
    npm install
    npm run build
    cd ..
    ```

## Running the System

The system supports both 2-laptop and 3-laptop deployments, with automatic role election or manual override.

### 3-Laptop Setup (Recommended for full distribution)

In this setup, each core service (Edge, Fog, Cloud) runs on a dedicated laptop.

*   **Laptop A (Edge)**
    *   **Role:** Captures video from webcam and sends to Fog.
    *   **Command:**
        ```bash
        ./scripts/start_edge.sh --fog-host http://<IP_OF_FOG_LAPTOP>:8001
        ```
        Replace `<IP_OF_FOG_LAPTOP>` with the actual IP address of Laptop B.

*   **Laptop B (Fog)**
    *   **Role:** Receives frames from Edge, performs detection, forwards to Cloud.
    *   **Command:**
        ```bash
        ./scripts/start_fog.sh --cloud-host http://<IP_OF_CLOUD_LAPTOP>:8002
        ```
        Replace `<IP_OF_CLOUD_LAPTOP>` with the actual IP address of Laptop C.

*   **Laptop C (Cloud)**
    *   **Role:** Stores detections, serves frontend.
    *   **Command:**
        ```bash
        ./scripts/start_cloud.sh
        ```

### 2-Laptop Setup (Combined Fog+Cloud)

In this setup, one laptop runs the Edge service, and the other runs both Fog and Cloud services.

*   **Laptop A (Edge)**
    *   **Role:** Captures video from webcam and sends to Fog+Cloud combined service.
    *   **Command:**
        ```bash
        ./scripts/start_edge.sh --fog-host http://<IP_OF_FOG_CLOUD_LAPTOP>:8001
        ```
        Replace `<IP_OF_FOG_CLOUD_LAPTOP>` with the actual IP address of Laptop B.

*   **Laptop B (Fog+Cloud Combined)**
    *   **Role:** Receives frames, performs detection, stores detections, serves frontend.
    *   **Command:**
        ```bash
        # This command will start both Fog and Cloud services on the same machine.
        # The Fog service will forward to the Cloud service on localhost.
        ./scripts/start_fog.sh --cloud-host http://127.0.0.1:8002 &
        ./scripts/start_cloud.sh
        ```
        **Note:** You might need to adjust the `start_fog.sh` and `start_cloud.sh` scripts to ensure they run in the background or in separate terminal windows if you want to manage them independently. For simplicity, `start_fog.sh` is backgrounded here.

### Role Override (Manual Assignment)

You can manually assign roles using the `--role` parameter with the `discovery.py` script or directly when starting the services if the service script supports it.

Example for manual role assignment (using `discovery.py` for election, then starting services):

1.  **Start Discovery on all Laptops (e.g., 3 Laptops):**
    *   Laptop A: `python scripts/discovery.py --role edge`
    *   Laptop B: `python scripts/discovery.py --role fog`
    *   Laptop C: `python scripts/discovery.py --role cloud`

    After discovery, you would then start the respective services using the commands from the 3-Laptop Setup, ensuring the `--fog-host` and `--cloud-host` parameters point to the correct IPs.

### Viewing the Frontend

Once the Cloud service is running (on Laptop C in 3-laptop setup, or Laptop B in 2-laptop setup), open a web browser and navigate to:

`http://<IP_OF_CLOUD_LAPTOP>:8002`

This will display the React frontend dashboard.

## Local Testing with Docker Compose

For a quick local test of all services running in containers on a single machine:

1.  Ensure Docker and Docker Compose are installed.
2.  From the project root directory, run:
    ```bash
    docker-compose up --build
    ```
    This will build the Docker images and start all services. The Edge service in Docker will not have webcam access, but will simulate sending frames.
3.  Access the frontend at `http://localhost:8002`.
4.  To stop the services:
    ```bash
    docker-compose down
    ```
