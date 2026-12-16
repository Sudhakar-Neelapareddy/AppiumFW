"""Host-local cooperative resource leases (macOS/Linux)."""

import fcntl
import hashlib
import os
import tempfile
from pathlib import Path


class ResourceLease:
    def __init__(self, root=None):
        self.root = Path(root or (Path(tempfile.gettempdir()) / f"appiumfw-{os.getuid()}"))
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.handles = []

    def acquire(self, key):
        path = self.root / hashlib.sha256(key.encode()).hexdigest()
        handle = path.open("a+")
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            handle.close()
            return False
        self.handles.append(handle)
        return True

    def close(self):
        while self.handles:
            self.handles.pop().close()

    def reserve(self, devices, base_ports, available):
        assignments = {}
        try:
            for worker, device in devices.items():
                if not self.acquire("device:" + device):
                    raise RuntimeError(f"Device already reserved: {device}")
                ports = {}
                for name, base in base_ports.items():
                    for port in range(base, min(base + 1000, 65536)):
                        if port in ports.values() or not available(port):
                            continue
                        if self.acquire(f"port:{port}"):
                            ports[name] = port
                            break
                    else:
                        raise RuntimeError(f"No available port for {name}")
                assignments[worker] = ports
            return assignments
        except BaseException:
            self.close()
            raise
