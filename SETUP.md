# Internet Speed Test Application - Setup & Usage Guide

## Quick Start (5 minutes)

### Prerequisites
- Python 3.8 or higher
- Two machines or two terminal windows on same machine
- Network connectivity between them

### Installation
```bash
# 1. Navigate to project directory
cd speed-test-app

# 2. Create logs directory
mkdir -p logs

# 3. That's it! No package installation needed - uses only standard library
```

### Run Tests

**Terminal 1 - Start Server:**
```bash
python server/server.py
```

Expected output:
```
╔════════════════════════════════════════════════════════════════╗
║     Internet Speed Test Server v1.0                            ║
║     Starting server on 0.0.0.0:5000...
╚════════════════════════════════════════════════════════════════╝

[2024-01-15 10:30:45] [INFO] Speed Test Server started on 0.0.0.0:5000
[2024-01-15 10:30:45] [INFO] Configuration: Duration=10s, Buffer=65536 bytes, Max Connections=10
[2024-01-15 10:30:45] [INFO] Waiting for connections...
```

**Terminal 2 - Run Client (same machine):**
```bash
python client/client.py
```

**Terminal 2 - Run Client (different machine):**
```bash
# Edit config/client_config.json and change:
# "server_host": "192.168.1.100"  (change to server's IP)
# Then run:
python client/client.py
```

---

## Detailed Setup Instructions

### 1. System Requirements

#### Hardware Minimum
- CPU: 1 GHz dual-core
- RAM: 512 MB
- Disk: 100 MB free space

#### Hardware Recommended
- CPU: 2 GHz quad-core
- RAM: 2 GB
- Disk: 500 MB free space

#### Operating Systems
- Linux (Ubuntu, Debian, CentOS, etc.)
- macOS (10.12+)
- Windows (7, 8, 10, 11)
- Other Unix-like systems

### 2. Python Installation

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install python3 python3-pip python3-venv
python3 --version  # Should be 3.8+
```

#### macOS (with Homebrew)
```bash
brew install python3
python3 --version  # Should be 3.8+
```

#### Windows (from python.org)
1. Download Python from https://www.python.org/downloads/
2. Run installer, check "Add Python to PATH"
3. Open PowerShell/CMD and verify: `python --version`

#### Docker (Optional)
```bash
docker run -it python:3.10 bash
```

### 3. Project Setup

```bash
# Clone or download project
git clone <repository> speed-test-app
cd speed-test-app

# Create virtual environment (recommended)
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate           # Linux/macOS
# OR
venv\Scripts\activate              # Windows

# Create required directories
mkdir -p logs config

# You're ready! No pip install needed (uses standard library only)
```

### 4. Configuration

#### Server Configuration (`config/server_config.json`)

**Change listening port:**
```json
{
  "server": {
    "port": 8000
  }
}
```

**Change test duration (default 10s, here 30s):**
```json
{
  "test": {
    "test_duration": 30
  }
}
```

**Change buffer size for high-speed networks:**
```json
{
  "server": {
    "buffer_size": 262144
  }
}
```

**Full configuration options:**
```json
{
  "server": {
    "host": "0.0.0.0",              // 0.0.0.0 = all interfaces
    "port": 5000,                    // TCP port number
    "timeout": 30,                   // Socket timeout seconds
    "max_connections": 10,           // Max concurrent clients
    "buffer_size": 65536             // Socket buffer bytes
  },
  "test": {
    "test_duration": 10,             // Test duration seconds
    "packet_sizes": {
      "1KB": 1024,
      "10KB": 10240,
      "100KB": 102400,
      "1MB": 1048576
    },
    "default_packet_size": "1MB"
  },
  "logging": {
    "level": "INFO",                 // DEBUG, INFO, WARNING, ERROR
    "file": "logs/speed_test.log"
  }
}
```

#### Client Configuration (`config/client_config.json`)

**Connect to remote server:**
```json
{
  "connection": {
    "server_host": "192.168.1.100",  // Server IP address
    "server_port": 5000
  }
}
```

**Change packet size (higher = faster networks):**
```json
{
  "test": {
    "packet_size": "10MB"
  }
}
```

**Full configuration options:**
```json
{
  "connection": {
    "server_host": "localhost",      // Server hostname/IP
    "server_port": 5000,             // Server port
    "timeout": 30,                   // Socket timeout seconds
    "retry_attempts": 3,             // Connection retries
    "retry_delay": 2                 // Delay between retries (s)
  },
  "test": {
    "test_duration": 10,             // Test duration seconds
    "ping_count": 5,                 // Number of ping tests
    "packet_size": "1MB",            // Packet size for transfer
    "buffer_size": 65536,            // Receive buffer bytes
    "display_interval": 1            // Speed display interval (s)
  },
  "logging": {
    "level": "INFO",
    "file": "logs/speed_test.log"
  }
}
```

---

## Running the Application

### Scenario 1: Testing on Same Machine (Localhost)

Perfect for development and testing.

**Terminal 1:**
```bash
python server/server.py
```

**Terminal 2:**
```bash
python client/client.py
```

### Scenario 2: Testing Between Two PCs on LAN

#### On Server PC (IP: 192.168.1.100):
```bash
python server/server.py
```

#### On Client PC:
Edit `config/client_config.json`:
```json
{
  "connection": {
    "server_host": "192.168.1.100",
    "server_port": 5000
  }
}
```

Then run:
```bash
python client/client.py
```

### Scenario 3: Testing Over Internet

#### On Server PC (public IP or domain):
```bash
# Edit config/server_config.json
{
  "server": {
    "host": "0.0.0.0",  // Listen on all interfaces
    "port": 5000
  }
}

python server/server.py
```

#### On Client PC:
```bash
# Edit config/client_config.json
{
  "connection": {
    "server_host": "your-server-ip-or-domain.com",
    "server_port": 5000
  }
}

python client/client.py
```

**Note:** Open firewall port 5000 on server for internet access.

### Scenario 4: Multiple Simultaneous Clients

The server supports multiple concurrent clients. Start multiple clients:

```bash
# Terminal 1: Server
python server/server.py

# Terminal 2: Client 1
python client/client.py

# Terminal 3: Client 2
python client/client.py

# Terminal 4: Client 3
python client/client.py
```

Each client runs independently and server handles them in separate threads.

---

## Example Output

### Server Output
```
╔════════════════════════════════════════════════════════════════╗
║     Internet Speed Test Server v1.0                            ║
║     Starting server on 0.0.0.0:5000...
╚════════════════════════════════════════════════════════════════╝

[2024-01-15 10:30:45] [INFO] Speed Test Server started on 0.0.0.0:5000
[2024-01-15 10:30:45] [INFO] Configuration: Duration=10s, Buffer=65536 bytes, Max Connections=10
[2024-01-15 10:30:45] [INFO] Waiting for connections...
[2024-01-15 10:30:52] [INFO] [Client 001] Connected from 127.0.0.1:52341
[2024-01-15 10:30:52] [DEBUG] [Client 001] Received command: PING
[2024-01-15 10:30:52] [DEBUG] [Client 001] PING test completed
[2024-01-15 10:30:55] [INFO] [Client 001] Starting download test (1048576 byte packets, 10s)
[2024-01-15 10:31:05] [INFO] [Client 001] Download test complete: 148504576 bytes in 10.02s (118.72 Mbps)
[2024-01-15 10:31:15] [INFO] [Client 001] Starting upload test (10s)
[2024-01-15 10:31:25] [INFO] [Client 001] Upload test complete: 125829120 bytes in 10.05s (99.98 Mbps)
[2024-01-15 10:31:25] [INFO] [Client 001] Connection closed

============================================================
Server Statistics
============================================================
Total Clients Connected:    1
Currently Active Clients:   0
Total Tests Run:            3
Total Data Sent:            148.50 MB
Total Data Received:        125.83 MB
============================================================
```

### Client Output
```
╔════════════════════════════════════════════════════════════════╗
║     Internet Speed Test Client - Complete Test Suite           ║
╚════════════════════════════════════════════════════════════════╝

[Attempt 1/3] Connecting to localhost:5000...
✓ Connected to server successfully!

╔════════════════════════════════════════════════════════════════╗
║ PING TEST - Measuring Latency                                  ║
╚════════════════════════════════════════════════════════════════╝

  [1/5] RTT: 1.23 ms
  [2/5] RTT: 1.15 ms
  [3/5] RTT: 1.34 ms
  [4/5] RTT: 1.28 ms
  [5/5] RTT: 1.19 ms

  Min: 1.15 ms
  Max: 1.34 ms
  Avg: 1.24 ms

╔════════════════════════════════════════════════════════════════╗
║ DOWNLOAD TEST - Measuring Download Speed                       ║
╚════════════════════════════════════════════════════════════════╝

  Test starting...
  [1.0s] Current: 185.42 Mbps | Average: 185.42 Mbps | Downloaded: 23.2 MB
  [2.0s] Current: 195.65 Mbps | Average: 190.54 Mbps | Downloaded: 47.8 MB
  [3.0s] Current: 189.23 Mbps | Average: 190.10 Mbps | Downloaded: 71.5 MB
  [4.0s] Current: 192.45 Mbps | Average: 190.69 Mbps | Downloaded: 95.6 MB
  [5.0s] Current: 188.76 Mbps | Average: 190.30 Mbps | Downloaded: 119.2 MB
  [6.0s] Current: 191.32 Mbps | Average: 190.47 Mbps | Downloaded: 143.1 MB
  [7.0s] Current: 193.12 Mbps | Average: 190.85 Mbps | Downloaded: 167.4 MB
  [8.0s] Current: 189.54 Mbps | Average: 190.69 Mbps | Downloaded: 190.8 MB
  [9.0s] Current: 194.23 Mbps | Average: 190.93 Mbps | Downloaded: 214.9 MB
  [10.0s] Current: 190.87 Mbps | Average: 190.83 Mbps | Downloaded: 239.1 MB

  ═══════════════════════════════════════════════════════
  Peak Speed:     195.65 Mbps
  Average Speed:  190.83 Mbps
  Data Downloaded: 239.1 MB
  Duration:       10.02 seconds

╔════════════════════════════════════════════════════════════════╗
║ UPLOAD TEST - Measuring Upload Speed                           ║
╚════════════════════════════════════════════════════════════════╝

  Test starting...
  [1.0s] Current: 165.43 Mbps | Average: 165.43 Mbps | Uploaded: 20.7 MB
  [2.0s] Current: 172.15 Mbps | Average: 168.79 Mbps | Uploaded: 42.2 MB
  [3.0s] Current: 168.92 Mbps | Average: 168.83 Mbps | Uploaded: 63.4 MB
  [4.0s] Current: 170.34 Mbps | Average: 169.21 Mbps | Uploaded: 84.8 MB
  [5.0s] Current: 169.87 Mbps | Average: 169.34 Mbps | Uploaded: 106.1 MB
  [6.0s] Current: 171.23 Mbps | Average: 169.66 Mbps | Uploaded: 127.7 MB
  [7.0s] Current: 170.56 Mbps | Average: 169.78 Mbps | Uploaded: 149.2 MB
  [8.0s] Current: 169.12 Mbps | Average: 169.68 Mbps | Uploaded: 170.5 MB
  [9.0s] Current: 172.45 Mbps | Average: 170.07 Mbps | Uploaded: 192.3 MB
  [10.0s] Current: 170.34 Mbps | Average: 170.10 Mbps | Uploaded: 213.8 MB

  ═══════════════════════════════════════════════════════
  Peak Speed:     172.45 Mbps
  Average Speed:  170.10 Mbps
  Data Uploaded:  213.8 MB
  Duration:       10.05 seconds

======================================================================
FINAL RESULTS - Internet Speed Test
======================================================================

Server:         localhost:5000
Packet Size:    1024 KB
Test Duration:  10 seconds

┌─ Latency ─────────────────────────────────────────────────────────┐
│  Minimum:            1.15 ms                                      │
│  Maximum:            1.34 ms                                      │
│  Average:            1.24 ms                                      │
│  Samples:               5                                         │
└───────────────────────────────────────────────────────────────────┘

┌─ Download Speed ──────────────────────────────────────────────────┐
│  Peak:             195.65 Mbps                                    │
│  Average:          190.83 Mbps                                    │
│  Data:             239.1 MB                                       │
│  Duration:          10.02 seconds                                 │
└───────────────────────────────────────────────────────────────────┘

┌─ Upload Speed ────────────────────────────────────────────────────┐
│  Peak:             172.45 Mbps                                    │
│  Average:          170.10 Mbps                                    │
│  Data:             213.8 MB                                       │
│  Duration:          10.05 seconds                                 │
└───────────────────────────────────────────────────────────────────┘

┌─ SUMMARY ─────────────────────────────────────────────────────────┐
│  Ping:                 1.24 ms                                    │
│  Download:           190.83 Mbps                                  │
│  Upload:             170.10 Mbps                                  │
└───────────────────────────────────────────────────────────────────┘

======================================================================
```

---

## Troubleshooting

### Problem: "Connection refused"
```
Error: [Errno 111] Connection refused
```

**Causes:**
1. Server not running
2. Wrong port number
3. Wrong host address

**Solutions:**
```bash
# Check if server is running
netstat -an | grep 5000

# Start server if not running
python server/server.py

# Verify client config has correct server_host and server_port
cat config/client_config.json
```

### Problem: "Address already in use"
```
Error: [Errno 98] Address already in use
```

**Solutions:**
```bash
# Find process using port 5000
lsof -i :5000

# Kill the process (Linux/macOS)
kill -9 <PID>

# Or change port in config/server_config.json
{
  "server": {
    "port": 6000
  }
}
```

### Problem: "Socket timeout"
```
Error: Socket timeout
```

**Causes:**
1. Network latency too high
2. Firewall blocking packets
3. Server processing too slow

**Solutions:**
```bash
# Increase timeout in config
{
  "connection": {
    "timeout": 60
  }
}

# Check firewall
sudo iptables -L | grep 5000
```

### Problem: "Permission denied" on Linux
```
Error: Permission denied
```

**Solution:**
```bash
# Make scripts executable
chmod +x server/server.py client/client.py

# Or run with python explicitly
python server/server.py
```

### Problem: Low throughput on local network
```
Expected: 1000 Mbps (Gigabit)
Actual: 100 Mbps
```

**Solutions:**
```bash
# Increase buffer size for high-speed networks
{
  "server": {
    "buffer_size": 262144
  }
}

# Use larger packet size
{
  "test": {
    "packet_size": "10MB"
  }
}

# Check network hardware/drivers
ethtool eth0
```

### Problem: Python version incompatible
```
Error: module 'socket' has no attribute 'IPPROTO_TCP'
```

**Solution:**
```bash
# Check Python version
python --version

# Should be 3.8 or higher. If not, install it:
# Ubuntu/Debian
sudo apt-get install python3.10

# macOS
brew install python@3.10

# Then run with explicit version
python3.10 server/server.py
```

---

## Performance Tips

### For Maximum Throughput

**Server side:**
```json
{
  "server": {
    "buffer_size": 262144,
    "timeout": 60
  },
  "test": {
    "test_duration": 30
  },
  "performance": {
    "socket_keepalive": true,
    "disable_nagle": true
  }
}
```

**Client side:**
```json
{
  "test": {
    "packet_size": "10MB",
    "test_duration": 30,
    "buffer_size": 262144
  }
}
```

### For Accurate Latency

**Server side:**
```json
{
  "server": {
    "timeout": 30
  },
  "test": {
    "test_duration": 10
  }
}
```

**Client side:**
```json
{
  "test": {
    "ping_count": 10,
    "test_duration": 10
  }
}
```

### For Low-Bandwidth Networks

**Server side:**
```json
{
  "server": {
    "buffer_size": 32768
  },
  "test": {
    "test_duration": 20,
    "default_packet_size": "100KB"
  }
}
```

**Client side:**
```json
{
  "test": {
    "packet_size": "100KB",
    "test_duration": 20,
    "buffer_size": 32768
  }
}
```

---

## Logging and Debugging

### View Logs

```bash
# Real-time log view (tail -f)
tail -f logs/speed_test.log

# Last 50 lines
tail -50 logs/speed_test.log

# Search for errors
grep ERROR logs/speed_test.log

# Filter by client
grep "Client 001" logs/speed_test.log
```

### Enable Debug Logging

```json
{
  "logging": {
    "level": "DEBUG"
  }
}
```

### Log Rotation (Linux)

```bash
# Add to crontab for daily rotation
0 0 * * * gzip logs/speed_test.log && > logs/speed_test.log
```

---

## Advanced Usage

### Custom Test Scripts

Create `test_custom.py`:
```python
#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')
from client.client import SpeedTestClient, ClientConfig

config = ClientConfig()
client = SpeedTestClient(config)
client.connect()

# Run only ping test
client.run_ping_test()

client.disconnect()
```

Run: `python test_custom.py`

### Batch Testing Multiple Servers

Create `test_batch.py`:
```python
import json
from client.client import SpeedTestClient, ClientConfig

servers = [
    ('192.168.1.100', 5000),
    ('192.168.1.101', 5000),
    ('192.168.1.102', 5000)
]

results = []

for host, port in servers:
    config = ClientConfig()
    config.config['connection']['server_host'] = host
    config.config['connection']['server_port'] = port
    
    client = SpeedTestClient(config)
    client.run_all_tests()
    results.append(client.results)

# Save results
with open('results.json', 'w') as f:
    json.dump(results, f, indent=2)
```

### Network Simulation (Linux)

Simulate latency:
```bash
sudo tc qdisc add dev eth0 root netem delay 50ms
```

Remove simulation:
```bash
sudo tc qdisc del dev eth0 root
```

---

## Security Considerations

⚠️ **Warning**: This application is for educational use. For production, add:

### Recommendations

1. **Use HTTPS/TLS**
```python
import ssl
context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
context.load_cert_chain('cert.pem', 'key.pem')
self.server_socket = context.wrap_socket(...)
```

2. **Add Authentication**
```json
{
  "server": {
    "api_key": "your-secret-key-here"
  }
}
```

3. **Rate Limiting**
```python
from collections import defaultdict
import time

class RateLimiter:
    def __init__(self, max_requests=10, window=60):
        self.max_requests = max_requests
        self.window = window
        self.requests = defaultdict(list)
    
    def is_allowed(self, client_ip):
        now = time.time()
        self.requests[client_ip] = [
            t for t in self.requests[client_ip]
            if t > now - self.window
        ]
        if len(self.requests[client_ip]) < self.max_requests:
            self.requests[client_ip].append(now)
            return True
        return False
```

4. **Input Validation**
```python
def validate_packet_size(size):
    allowed = [1024, 10240, 102400, 1048576]
    return size in allowed
```

---

## License

MIT License - Feel free to use and modify for educational purposes.

---

## Support & Contribution

Issues: Check `logs/speed_test.log` for details
Contributions: Welcome! Feel free to fork and submit PRs.

---

**Last Updated:** January 2024
**Version:** 1.0.0
**Python:** 3.8+
