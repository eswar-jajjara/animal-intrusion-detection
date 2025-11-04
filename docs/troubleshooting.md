# Troubleshooting Guide

This document provides solutions to common issues you might encounter while setting up and running the Edge-Based Animal Intrusion Detection & Smart Crop AI Shield.

## 1. Network Connectivity Issues

**Problem:** Services cannot communicate with each other (e.g., Edge can't reach Fog, Fog can't reach Cloud).

**Possible Solutions:**

*   **Firewall:** Ensure your operating system's firewall (e.g., Windows Defender Firewall, `ufw` on Linux) is not blocking incoming connections on the ports used by the services (8001 for Fog, 8002 for Cloud, 9999 for Discovery).
    *   **Windows:** Go to "Windows Defender Firewall with Advanced Security" -> "Inbound Rules" and create new rules to allow TCP traffic on ports 8001 and 8002, and UDP traffic on port 9999.
    *   **Linux (`ufw`):**
        ```bash
        sudo ufw allow 8001/tcp
        sudo ufw allow 8002/tcp
        sudo ufw allow 9999/udp
        sudo ufw enable
        ```
*   **IP Addresses:** Double-check that the IP addresses used in the `--fog-host` and `--cloud-host` arguments are correct and correspond to the actual IP addresses of the target laptops on your local network. Avoid using `localhost` or `127.0.0.1` unless the services are running on the *same* machine.
*   **Ping Test:** From one laptop, try to `ping` the IP address of another laptop to verify basic network reachability.
    ```bash
    ping <target_ip_address>
    ```
*   **Router Isolation:** Some Wi-Fi routers have a "client isolation" feature that prevents devices on the same network from communicating with each other. Check your router settings and disable this feature if it's enabled.

## 2. `SECRET_TOKEN` Mismatch

**Problem:** Services return `403 Forbidden` errors, or `Invalid or missing token` messages.

**Possible Solutions:**

*   **Consistency:** Ensure the `SECRET_TOKEN` in the `.env` file is *identical* across all laptops running any part of the system. Copy the `.env` file or the token value manually.
*   **Environment Loading:** Verify that the `SECRET_TOKEN` is correctly loaded into the environment where the Python scripts or FastAPI apps are run. The provided `start_*.sh` scripts handle this, but if you're running commands directly, you might need to `export SECRET_TOKEN=YOUR_TOKEN`.

## 3. Webcam Not Found (Edge Service)

**Problem:** Edge service reports `Error: Could not open webcam.`

**Possible Solutions:**

*   **Permissions:** Ensure the application has permission to access the webcam. On some operating systems, you might need to grant explicit permission.
*   **Device Index:** The `cv2.VideoCapture(0)` tries to open the default webcam (index 0). If you have multiple webcams or a different default, you might need to try `cv2.VideoCapture(1)`, `cv2.VideoCapture(2)`, etc., or specify the device path.
*   **Drivers:** Ensure your webcam drivers are installed and up to date.
*   **Other Applications:** Make sure no other application is currently using the webcam.

## 4. YOLO Model Not Found (Fog Service)

**Problem:** Fog service reports `Warning: YOLO model not found... Using dummy detector.`

**Possible Solutions:**

*   **Run `get_models.sh`:** Ensure you have run `./models/get_models.sh` in the project root on the Fog laptop to download the `yolov8n.pt` file into the `models/` directory.
*   **Path:** Verify that the `DETECTION_MODEL` environment variable (or default in `fog/main.py`) correctly points to the model file.

## 5. Frontend Not Displaying / Cloud Service Issues

**Problem:** Frontend is blank, or Cloud service endpoints are unreachable.

**Possible Solutions:**

*   **Frontend Build:** Ensure you have built the frontend by running `npm install && npm run build` in the `frontend/` directory on the Cloud laptop. The `dist` folder must exist.
*   **Cloud Service Running:** Verify that the Cloud service (`start_cloud.sh`) is running without errors.
*   **Port Conflict:** Ensure no other application is using port 8002 on the Cloud laptop.

## 6. Docker Compose Issues

**Problem:** `docker-compose up` fails or containers don't start.

**Possible Solutions:**

*   **Docker Running:** Ensure the Docker daemon is running on your machine.
*   **Build Errors:** Check the logs during the `docker-compose up --build` step for any build errors in the Dockerfiles.
*   **Port Conflicts:** Ensure ports 8001 and 8002 are not already in use on your host machine.
*   **Volume Permissions:** On some systems, Docker might have issues with volume permissions. Ensure the user running Docker has appropriate permissions for the `cloud/storage` and `models` directories.

If you encounter an issue not listed here, please consult the `architecture.md` and `deployment.md` for a better understanding of the system components and their interactions.
