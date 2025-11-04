## Quick-Run Cheat Sheet: Edge-Based Animal Intrusion Detection

This cheat sheet provides the essential commands to get your system running quickly.

--- 

### **Initial Setup (Run on ALL Laptops)**

1.  **Clone Repo:**
    ```bash
    git clone https://github.com/your-repo/animal-intrusion-detection.git
    cd animal-intrusion-detection
    ```
2.  **Generate Token:**
    ```bash
    cp .env.example .env
    ./scripts/generate_keys.sh
    ```
    *Copy the `SECRET_TOKEN` from one laptop's `.env` to all others.*

3.  **Install Python Dependencies (per role):**
    *   **Edge:** `pip install -r edge/requirements.txt`
    *   **Fog:** `pip install -r fog/requirements.txt`
    *   **Cloud:** `pip install -r cloud/requirements.txt`

4.  **Download YOLO Model (on Fog/Fog+Cloud Laptop):**
    ```bash
    ./models/get_models.sh
    ```

5.  **Build Frontend (on Cloud/Fog+Cloud Laptop):**
    ```bash
    cd frontend && npm install && npm run build && cd ..
    ```

--- 

### **2-Laptop Setup**

*   **Laptop A (Edge)**
    *   **Role:** Captures video, sends to Fog+Cloud.
    *   **Command:**
        ```bash
        ./scripts/start_edge.sh --fog-host http://<IP_OF_LAPTOP_B>:8001
        ```

*   **Laptop B (Fog + Cloud Combined)**
    *   **Role:** Detects, stores, serves frontend.
    *   **Command:**
        ```bash
        ./scripts/start_fog.sh --cloud-host http://127.0.0.1:8002 &
        ./scripts/start_cloud.sh
        ```

--- 

### **3-Laptop Setup**

*   **Laptop A (Edge)**
    *   **Role:** Captures video, sends to Fog.
    *   **Command:**
        ```bash
        ./scripts/start_edge.sh --fog-host http://<IP_OF_LAPTOP_B>:8001
        ```

*   **Laptop B (Fog)**
    *   **Role:** Detects, forwards to Cloud.
    *   **Command:**
        ```bash
        ./scripts/start_fog.sh --cloud-host http://<IP_OF_LAPTOP_C>:8002
        ```

*   **Laptop C (Cloud)**
    *   **Role:** Stores, serves frontend.
    *   **Command:**
        ```bash
        ./scripts/start_cloud.sh
        ```

--- 

### **View Frontend**

Open browser on any device to: `http://<IP_OF_CLOUD_LAPTOP>:8002`

--- 

### **Local Docker Demo (Single Machine)**

```bash
docker-compose up --build
# Access frontend at http://localhost:8002
# Stop with: docker-compose down
```

--- 

### **Role Switching (Example)**

To switch a node's role (e.g., from Fog to Cloud):

```bash
python scripts/role_switch.py --target-ip <NODE_IP> --target-port <NODE_PORT> --new-role cloud
```

--- 

**Remember to replace `<IP_OF_..._LAPTOP>` with the actual IP addresses of your machines.**
