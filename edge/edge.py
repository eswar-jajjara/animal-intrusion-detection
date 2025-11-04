import cv2
import requests
import time
import os
import argparse
from collections import deque

# --- Configuration ---
FOG_HOST = os.getenv("FOG_HOST", "http://127.0.0.1:8001")
SECRET_TOKEN = os.getenv("SECRET_TOKEN")
MAX_BUFFER_SIZE = int(os.getenv("MAX_BUFFER_SIZE", 100))
FPS = 10

def send_frame(frame, fog_url):
    """Sends a single frame to the fog service for detection."""
    _, encoded_frame = cv2.imencode('.jpg', frame)
    files = {'frame': ('image.jpg', encoded_frame.tobytes(), 'image/jpeg')}
    headers = {
        "Authorization": f"Bearer {SECRET_TOKEN}"
    }
    try:
        response = requests.post(f"{fog_url}/api/detect", files=files, headers=headers, timeout=5)
        response.raise_for_status() # Raise an exception for bad status codes
        print(f"Successfully sent frame, detection result: {response.json()}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"Error sending frame to fog service: {e}")
        return False

def main(fog_host: str):
    print(f"Starting edge device...")
    print(f"Fog service host: {fog_host}")
    print(f"Target FPS: {FPS}")
    print(f"Max buffer size: {MAX_BUFFER_SIZE}")

    if not SECRET_TOKEN:
        print("Error: SECRET_TOKEN environment variable not set.")
        return

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    frame_buffer = deque(maxlen=MAX_BUFFER_SIZE)
    last_capture_time = 0

    while True:
        time_since_last_capture = time.time() - last_capture_time
        if time_since_last_capture < 1.0/FPS:
            time.sleep(1.0/FPS - time_since_last_capture)
        
        ret, frame = cap.read()
        if not ret:
            print("Error: Failed to capture frame.")
            break
        
        last_capture_time = time.time()

        # Attempt to send the frame
        if not send_frame(frame, fog_host):
            # If sending fails, buffer the frame
            print("Fog service unreachable, buffering frame.")
            frame_buffer.append(frame)
        else:
            # If sending succeeds, flush the buffer
            if frame_buffer:
                print(f"Fog service is back online. Flushing {len(frame_buffer)} buffered frames...")
                while frame_buffer:
                    buffered_frame = frame_buffer.popleft()
                    if not send_frame(buffered_frame, fog_host):
                        # If it fails again, put it back and stop trying for now
                        frame_buffer.appendleft(buffered_frame)
                        print("Failed to flush buffer, will retry later.")
                        break

        # Optional: Display the frame locally
        cv2.imshow('Edge Camera Feed', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("Edge device stopped.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Edge device script for animal intrusion detection.")
    parser.add_argument("--role", default='edge', help="Role of this device.")
    parser.add_argument("--fog-host", default=FOG_HOST, help="URL of the fog service.")
    
    args = parser.parse_args()

    main(args.fog_host)
