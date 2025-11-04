import requests
import argparse
import os

# This script is a client to trigger a role switch on a target node.
# The target node must expose a /api/switch-role endpoint to handle this request.

def switch_role(target_ip: str, target_port: int, new_role: str, token: str):
    """Sends a request to a node to switch its role."""
    url = f"http://{target_ip}:{target_port}/api/switch-role"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    payload = {
        "new_role": new_role
    }

    try:
        print(f"Sending role switch request to {url} with new role: {new_role}")
        response = requests.post(url, json=payload, headers=headers, timeout=10)

        if response.status_code == 200:
            print("Role switch command acknowledged by the node.")
            print("Response:", response.json())
        else:
            print(f"Error: Node responded with status code {response.status_code}")
            print("Response:", response.text)

    except requests.exceptions.RequestException as e:
        print(f"Failed to connect to the node: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Utility to dynamically switch the role of a node.")
    parser.add_argument("--target-ip", required=True, help="The IP address of the node to switch.")
    parser.add_argument("--target-port", required=True, type=int, help="The port of the target node's service (e.g., 8001 for fog, 8002 for cloud).")
    parser.add_argument("--new-role", required=True, choices=['edge', 'fog', 'cloud', 'fog+cloud'], help="The new role for the node.")
    
    args = parser.parse_args()

    # Load secret token from .env file
    secret_token = os.getenv("SECRET_TOKEN")
    if not secret_token:
        print("Error: SECRET_TOKEN not found in environment variables. Make sure to run from a shell where .env is loaded.")
        exit(1)

    switch_role(args.target_ip, args.target_port, args.new_role, secret_token)
