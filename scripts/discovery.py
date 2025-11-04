import socket
import json
import time
import threading
import os
import argparse
import uuid
from typing import Dict, List, Tuple

DISCOVERY_PORT = int(os.getenv("DISCOVERY_PORT", 9999))

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # doesn't even have to be reachable
        s.connect(('10.255.255.255', 1))
        IP = s.getsockname()[0]
    except Exception:
        IP = '127.0.0.1'
    finally:
        s.close()
    return IP

class DiscoveryService:
    def __init__(self, node_id: str, role_override: str = None):
        self.node_id = node_id
        self.local_ip = get_local_ip()
        self.peers: Dict[str, Dict] = {}
        self.role_override = role_override
        self.is_running = False
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    def _listener(self):
        self.sock.bind( ('' , DISCOVERY_PORT))
        print(f"[Discovery] Listening for peers on port {DISCOVERY_PORT}...")
        while self.is_running:
            try:
                data, addr = self.sock.recvfrom(1024)
                message = json.loads(data.decode())
                if message['node_id'] != self.node_id:
                    self.peers[message['node_id']] = {
                        'ip': message['ip'],
                        'timestamp': time.time()
                    }
            except (socket.timeout, json.JSONDecodeError):
                continue

    def _broadcaster(self):
        message = json.dumps({
            'node_id': self.node_id,
            'ip': self.local_ip
        }).encode()
        while self.is_running:
            self.sock.sendto(message, ('<broadcast>', DISCOVERY_PORT))
            time.sleep(2)

    def _cleanup_peers(self):
        while self.is_running:
            now = time.time()
            for node_id, info in list(self.peers.items()):
                if now - info['timestamp'] > 10: # 10-second timeout
                    print(f"[Discovery] Peer {node_id} timed out.")
                    del self.peers[node_id]
            time.sleep(5)

    def start(self):
        self.is_running = True
        threading.Thread(target=self._listener, daemon=True).start()
        threading.Thread(target=self._broadcaster, daemon=True).start()
        threading.Thread(target=self._cleanup_peers, daemon=True).start()

    def stop(self):
        self.is_running = False
        self.sock.close()
        print("[Discovery] Service stopped.")

    def elect_roles(self) -> Tuple[str, Dict[str, str]]:
        if self.role_override:
            print(f"[Discovery] Role overridden by user: {self.role_override}")
            # Even with an override, we need to know the IPs of other nodes
            all_nodes = {self.node_id: self.local_ip}
            for node_id, info in self.peers.items():
                all_nodes[node_id] = info['ip']
            return self.role_override, {role: ip for role, ip in self._assign_ips(all_nodes).items()}

        all_nodes = {self.node_id: self.local_ip, **{nid: p['ip'] for nid, p in self.peers.items()}}
        sorted_nodes = sorted(all_nodes.items(), key=lambda item: item[1]) # Sort by IP

        node_count = len(sorted_nodes)
        my_role = ""
        assignments = {}

        if node_count == 1:
            my_role = "cloud"
            assignments["cloud"] = self.local_ip
        elif node_count == 2:
            assignments["edge"] = sorted_nodes[0][1]
            assignments["fog+cloud"] = sorted_nodes[1][1]
            if sorted_nodes[0][0] == self.node_id:
                my_role = "edge"
            else:
                my_role = "fog+cloud"
        elif node_count >= 3:
            assignments["edge"] = sorted_nodes[0][1]
            assignments["fog"] = sorted_nodes[1][1]
            assignments["cloud"] = sorted_nodes[2][1]
            if sorted_nodes[0][0] == self.node_id:
                my_role = "edge"
            elif sorted_nodes[1][0] == self.node_id:
                my_role = "fog"
            else:
                my_role = "cloud"
        
        print(f"[Discovery] Election result: My role is {my_role}. All roles: {assignments}")
        return my_role, assignments

    def _assign_ips(self, all_nodes: Dict[str, str]) -> Dict[str, str]:
        """Helper to create a role->ip mapping based on current peers for override scenario."""
        sorted_nodes = sorted(all_nodes.items(), key=lambda item: item[1])
        assignments = {}
        if len(sorted_nodes) == 2:
            assignments["edge"] = sorted_nodes[0][1]
            assignments["fog+cloud"] = sorted_nodes[1][1]
        elif len(sorted_nodes) >= 3:
            assignments["edge"] = sorted_nodes[0][1]
            assignments["fog"] = sorted_nodes[1][1]
            assignments["cloud"] = sorted_nodes[2][1]
        return assignments

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Discovery service for device role election.")
    parser.add_argument("--role", help="Override automatic role election.", choices=['edge', 'fog', 'cloud', 'fog+cloud'])
    args = parser.parse_args()

    node_id = str(uuid.uuid4())
    print(f"[Discovery] Starting with Node ID: {node_id} and IP: {get_local_ip()}")

    service = DiscoveryService(node_id, role_override=args.role)
    service.start()

    try:
        while True:
            print("\n--- Discovery Loop ---")
            print(f"Current peers: {service.peers}")
            my_role, assignments = service.elect_roles()
            print(f"My elected role: {my_role}")
            print(f"Role assignments: {assignments}")
            time.sleep(10)
    except KeyboardInterrupt:
        print("\nShutting down discovery service...")
    finally:
        service.stop()
