from pathlib import Path
import json, socket, concurrent.futures

def probe(ip):
    try:
        with socket.create_connection((ip, 11434), timeout=0.25):
            return ip
    except Exception: return None

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
try: s.connect(("8.8.8.8", 80)); local_ip = s.getsockname()[0]
except Exception: local_ip = "127.0.0.1"
finally: s.close()
prefix = ".".join(local_ip.split(".")[:3])
ips = [f"{prefix}.{i}" for i in range(1, 255) if f"{prefix}.{i}" != local_ip]
with concurrent.futures.ThreadPoolExecutor(max_workers=40) as ex:
    found = [ip for ip in ex.map(probe, ips) if ip]
peers = {f"peer-{i+1}": f"http://{ip}:11434" for i, ip in enumerate(found)}
Path("swarm_peers.json").write_text(json.dumps({"peers": peers}, indent=2) + chr(10))
print("DISCOVERED_PEERS:", peers)
