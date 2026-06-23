# Internet Speed Test Application

A comprehensive speed test application that measures ping latency, download speed, and upload speed over TCP network connections. Similar to Speedtest.net but built from scratch using Python.

## Project Structure

```
speed-test-app/
├── server/
│   └── server.py              # Multi-threaded TCP server
├── client/
│   └── client.py              # Speed test client
├── config/
│   ├── server_config.json     # Server configuration
│   └── client_config.json     # Client configuration
├── logs/                      # Log directory
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Features

### Server
- Multi-threaded TCP server supporting concurrent clients
- Configurable listening port (default: 5000)
- Supports three test types:
  - **Ping Test**: Echo-based latency measurement
  - **Download Test**: Sends random data to client for specified duration
  - **Upload Test**: Receives data from client and measures throughput
- Configurable packet sizes (1KB, 10KB, 100KB, 1MB)
- Memory-efficient: generates data on-the-fly, doesn't store in memory
- Connection timeout handling
- Comprehensive logging to file and console
- Statistics tracking per client

### Client
- Connects to remote server
- Performs three sequential tests:
  1. **Ping Test** (5 iterations): Measures RTT in milliseconds
  2. **Download Test** (10 seconds): Measures download speed
  3. **Upload Test** (10 seconds): Measures upload speed
- Real-time speed display during tests
- Final results display in Speedtest.net format
- Error handling and reconnection logic
- Configurable test parameters

### Measurements
- **Ping**: Minimum, Maximum, Average latency (milliseconds)
- **Download Speed**: Current, Average, Peak speed (Mbps)
- **Upload Speed**: Current, Average, Peak speed (Mbps)
- **Total Data Transferred**: During tests (MB)

## Installation

### Requirements
- Python 3.8+
- No external dependencies required (uses only standard library)

### Setup

1. **Clone or download the project**
```bash
cd speed-test-app
```

2. **Create log directory**
```bash
mkdir -p logs
```

3. **Optional: Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

## Configuration

### Server Configuration (`config/server_config.json`)

```json
{
  "port": 5000,
  "host": "0.0.0.0",
  "timeout": 30,
  "test_duration": 10,
  "packet_sizes": {
    "1KB": 1024,
    "10KB": 10240,
    "100KB": 102400,
    "1MB": 1048576
  },
  "buffer_size": 65536,
  "max_connections": 10
}
```

- **port**: TCP port to listen on
- **host**: Interface to bind to (0.0.0.0 = all interfaces)
- **timeout**: Connection timeout in seconds
- **test_duration**: Duration of download/upload tests in seconds
- **packet_sizes**: Available packet sizes for testing
- **buffer_size**: Internal buffer size for socket operations
- **max_connections**: Maximum concurrent clients

### Client Configuration (`config/client_config.json`)

```json
{
  "server_host": "localhost",
  "server_port": 5000,
  "timeout": 30,
  "test_duration": 10,
  "ping_count": 5,
  "packet_size": "1MB"
}
```

- **server_host**: Server hostname or IP address
- **server_port**: Server port number
- **timeout**: Socket timeout in seconds
- **test_duration**: Duration of download/upload tests in seconds
- **ping_count**: Number of ping iterations
- **packet_size**: Packet size to use for tests

## Running the Application

### Option 1: Same Machine (Localhost)

**Terminal 1 - Start Server:**
```bash
python server/server.py
```

Output:
```
[2024-01-15 10:30:45] [INFO] Speed Test Server started on 0.0.0.0:5000
[2024-01-15 10:30:45] [INFO] Listening for connections...
```

**Terminal 2 - Run Client:**
```bash
python client/client.py
```

### Option 2: Different PCs on Network

**PC B (Server):**
```bash
# Edit config/server_config.json to set appropriate host
python server/server.py
```

**PC A (Client):**
```bash
# Edit config/client_config.json:
# Set "server_host" to PC B's IP address (e.g., "192.168.1.100")
# Set "server_port" to match server's port (default: 5000)

python client/client.py
```

### Option 3: Docker (Optional Future Enhancement)

```bash
# Server
docker run -p 5000:5000 speed-test-server

# Client
docker run --network host speed-test-client --server-host <server-ip>
```

## Usage Examples

### Basic Speed Test
```bash
python client/client.py
```

### Custom Server Address
Edit `config/client_config.json`:
```json
{
  "server_host": "192.168.1.100",
  "server_port": 5000,
  ...
}
```

### Custom Test Duration
Edit `config/server_config.json` and `config/client_config.json`:
```json
{
  "test_duration": 30
}
```

### Different Packet Size
Edit `config/client_config.json`:
```json
{
  "packet_size": "10MB"
}
```

## Example Output

```
╔════════════════════════════════════════════════════════════════╗
║           Internet Speed Test - Results                        ║
╚════════════════════════════════════════════════════════════════╝

Server: 192.168.1.100:5000
Test Duration: 10 seconds
Packet Size: 1 MB

┌─ Ping Test ─────────────────────────────────────────────────┐
│ Latency:                                                      │
│   Minimum:          5.23 ms                                   │
│   Maximum:          12.45 ms                                  │
│   Average:          8.34 ms                                   │
│                                                               │
│ Iterations: 5                                                 │
└─────────────────────────────────────────────────────────────┘

┌─ Download Speed ────────────────────────────────────────────┐
│ Speed:                                                        │
│   Peak:             125.45 Mbps                               │
│   Average:          112.30 Mbps                               │
│                                                               │
│ Data Transferred:   140 MB                                    │
│ Duration:           10.02 seconds                             │
└─────────────────────────────────────────────────────────────┘

┌─ Upload Speed ──────────────────────────────────────────────┐
│ Speed:                                                        │
│   Peak:             98.76 Mbps                                │
│   Average:          92.15 Mbps                                │
│                                                               │
│ Data Transferred:   115 MB                                    │
│ Duration:           10.05 seconds                             │
└─────────────────────────────────────────────────────────────┘

Overall Statistics:
├─ Total Download Speed:  112.30 Mbps
├─ Total Upload Speed:     92.15 Mbps
├─ Average Ping:            8.34 ms
└─ Total Data:             255 MB
```

## Architecture

### Communication Protocol

#### Ping Test
```
Client: PING [timestamp]\n
Server: PONG [timestamp]\n
```

#### Download Test
```
Client: START_DOWNLOAD_TEST [duration] [packet_size]\n
Server: Sends random data packets for specified duration
Client: Measures bytes received and calculates speed
Server: TEST_COMPLETE [total_bytes_sent]\n
```

#### Upload Test
```
Client: START_UPLOAD_TEST [duration] [packet_size]\n
Client: Sends random data packets for specified duration
Server: Measures bytes received and calculates speed
Server: TEST_COMPLETE [total_bytes_received]\n
```

### Threading Model

**Server:**
- Main thread listens for connections
- Each client connection handled in separate thread
- Thread pool managed via Python's threading module

**Client:**
- Single-threaded for simplicity
- Sequential test execution (ping → download → upload)

### Data Flow

```
Client                          Server
  |                              |
  |-------- PING ------->        |
  |<------ PONG --------         |
  |                              |
  |--- START_DOWNLOAD_TEST --->  |
  |<--- random_data_packets ---- |
  |                              |
  |-- START_UPLOAD_TEST ----->   |
  |--- random_data_packets ----> |
  |<-- TEST_COMPLETE -------     |
```

## Performance Characteristics

### Memory Usage
- **Server**: ~5-10 MB base + ~1 MB per connected client
- **Client**: ~3-5 MB
- No buffering of entire test data

### Throughput
- Typical: 100-1000 Mbps (depends on network hardware)
- Packet overhead: <1%

### Latency
- Typical ping: 0.5-50 ms (LAN: <1ms, Internet: 10-100ms)

## Logging

All events are logged to `logs/speed_test.log` with timestamps:

```
[2024-01-15 10:30:45] [INFO] Speed Test Server started on 0.0.0.0:5000
[2024-01-15 10:30:52] [INFO] Client connected from 127.0.0.1:52341
[2024-01-15 10:30:52] [INFO] Client request: PING
[2024-01-15 10:30:52] [DEBUG] Ping RTT: 1.23 ms
[2024-01-15 10:30:55] [INFO] Client request: START_DOWNLOAD_TEST 10 1048576
[2024-01-15 10:31:05] [INFO] Download test complete. Bytes sent: 148504576
[2024-01-15 10:31:15] [INFO] Client request: START_UPLOAD_TEST 10 1048576
[2024-01-15 10:31:25] [INFO] Upload test complete. Bytes received: 125829120
[2024-01-15 10:31:25] [INFO] Client disconnected from 127.0.0.1:52341
```

## Troubleshooting

### Connection Refused
```
Error: [Errno 111] Connection refused
```
**Solution**: Ensure server is running and listening on correct port.

### Timeout Errors
```
Error: Socket timeout
```
**Solution**: Increase timeout values in config files, check network stability.

### Port Already in Use
```
Error: [Errno 98] Address already in use
```
**Solution**: Change port in config or kill process using port.

### Firewall Blocking
```
Connection times out
```
**Solution**: Allow application through firewall or disable temporarily for testing.

## Security Considerations

⚠️ **Warning**: This application is for educational and testing purposes only.

### Current Implementation
- No authentication
- No encryption
- No data validation (can be DDoS vector)
- Trusts all clients

### Recommended for Production
1. Add authentication (API key, OAuth)
2. Implement TLS/SSL encryption
3. Add rate limiting per IP
4. Validate all input data
5. Implement request signing
6. Add client authentication
7. Use HTTPS with proper certificates

## Future Improvements

### Planned Features
1. **Packet Loss Measurement**
   - Track lost packets during transfer
   - Calculate loss percentage
   - Detect retransmissions

2. **Jitter Measurement**
   - Track latency variation
   - Calculate standard deviation
   - Detect network instability

3. **Web Dashboard**
   - Real-time monitoring interface
   - Historical data visualization
   - Multi-client results comparison
   - Interactive graphs (Chart.js)

4. **Advanced Statistics**
   - Throughput graphs over time
   - Percentile calculations (p50, p95, p99)
   - Speed variation analysis
   - Network condition detection

5. **Performance Optimizations**
   - UDP-based tests for lower latency
   - IPv6 support
   - Connection pooling
   - Async I/O with asyncio
   - Binary protocol instead of text

6. **Database Integration**
   - Store historical results
   - PostgreSQL/SQLite backend
   - Result querying and comparison
   - Trend analysis

7. **Additional Tests**
   - DNS resolution time
   - HTTP/HTTPS speed test
   - Streaming test
   - Simultaneous download/upload

8. **Client Enhancements**
   - GUI with PyQt/Tkinter
   - Progress bars
   - Real-time graph visualization
   - Browser extension

9. **Server Enhancements**
   - REST API endpoints
   - Results database
   - Client location detection
   - Geographic latency analysis

10. **Containerization**
    - Docker support
    - Kubernetes deployment
    - Docker Compose for easy setup

## Development Notes

### Testing Locally
```bash
# Test 1: Basic functionality
python server/server.py &
sleep 2
python client/client.py

# Test 2: Multiple clients
for i in {1..5}; do
  python client/client.py &
done
```

### Profiling Performance
```bash
python -m cProfile -s cumulative server/server.py
python -m cProfile -s cumulative client/client.py
```

### Network Simulation
```bash
# Simulate latency (Linux)
sudo tc qdisc add dev eth0 root netem delay 50ms

# Simulate packet loss
sudo tc qdisc add dev eth0 root netem loss 1%

# Simulate bandwidth limit
sudo tc qdisc add dev eth0 root tbf rate 10mbit burst 32kbit latency 400ms
```

## Code Documentation

### Server Module
- `SpeedTestServer`: Main server class
  - `listen()`: Start listening for connections
  - `handle_client()`: Handle individual client connection
  - `handle_ping_test()`: Echo ping test
  - `handle_download_test()`: Send random data
  - `handle_upload_test()`: Receive and measure data

### Client Module
- `SpeedTestClient`: Main client class
  - `connect()`: Connect to server
  - `run_ping_test()`: Measure latency
  - `run_download_test()`: Measure download speed
  - `run_upload_test()`: Measure upload speed
  - `display_results()`: Format and show results

## License

MIT License - Feel free to use and modify for educational purposes.

## Support

For issues or questions:
1. Check logs in `logs/speed_test.log`
2. Enable debug mode in config
3. Verify network connectivity
4. Check firewall settings

---

**Version**: 1.0.0  
**Last Updated**: January 2024  
**Python**: 3.8+
