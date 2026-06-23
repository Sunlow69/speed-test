# Internet Speed Test Application - Examples & Use Cases

## Real-World Use Cases

### Use Case 1: ISP Performance Monitoring

**Scenario:** Monitor your internet speed over time to verify ISP SLA compliance.

**Setup:**

1. Run server on always-on machine (Raspberry Pi, NAS, etc.)
2. Configure server to listen on all interfaces

```bash
# On Server (192.168.1.100)
python server/server.py
```

3. Run client periodically from client machine

```bash
# On Client machine
# Create cron job for hourly testing

# Edit crontab
crontab -e

# Add line (runs test every hour)
0 * * * * cd /path/to/speed-test-app && python client/client.py >> results.log 2>&1
```

**Result:** Historical data showing ISP performance trends

```
2024-01-15 10:00 - Download: 95.2 Mbps, Upload: 45.3 Mbps
2024-01-15 11:00 - Download: 98.7 Mbps, Upload: 46.1 Mbps
2024-01-15 12:00 - Download: 92.1 Mbps, Upload: 44.8 Mbps
...
```

---

### Use Case 2: Network Troubleshooting

**Scenario:** Diagnose why your network feels slow.

**Steps:**

1. Test local LAN speed
```bash
# Server on one PC
python server/server.py

# Client on another PC on same LAN
# Expected: > 100 Mbps on Gigabit network
python client/client.py
```

2. If LAN speed is low:
   - Check cable connections
   - Update network drivers
   - Change WiFi channel
   - Check for interference

3. If LAN speed is good but internet is slow:
   - Issue is with ISP/modem/router
   - Not local network

4. Test to remote server
```bash
# Point client to internet-facing server
python client/client.py
```

---

### Use Case 3: WiFi Performance Analysis

**Scenario:** Test WiFi vs Ethernet performance to understand AP issues.

**Configuration:**

```bash
# Test 1: Ethernet connection
# Server and client both wired
python client/client.py

# Results:
# Download: 95.3 Mbps (expected)
# Upload:   94.8 Mbps (expected)

# Test 2: WiFi connection
# Client connected to WiFi
python client/client.py

# Results:
# Download: 45.2 Mbps (50% reduction!)
# Upload:   42.1 Mbps (degradation)

# Conclusion: WiFi throughput is half of wired - check:
# - Distance from AP
# - Interference (change WiFi channel)
# - WiFi standard (802.11ac vs 802.11n)
# - AP antenna alignment
# - Firmware updates
```

---

### Use Case 4: Network Capacity Planning

**Scenario:** Determine if network can support new applications.

**Test Setup:**

```python
# Create test_capacity_planning.py
import json
from client.client import SpeedTestClient, ClientConfig

test_scenarios = {
    'morning_peak': {
        'time': '09:00',
        'description': 'Morning work hours'
    },
    'midday': {
        'time': '12:00',
        'description': 'Lunch time (lighter usage)'
    },
    'evening_peak': {
        'time': '18:00',
        'description': 'Evening peak hours'
    }
}

results = {}

for scenario, info in test_scenarios.items():
    print(f"\n{'='*60}")
    print(f"Testing: {info['description']}")
    print(f"{'='*60}\n")
    
    config = ClientConfig()
    client = SpeedTestClient(config)
    client.run_all_tests()
    
    results[scenario] = {
        'ping': client.results['ping'],
        'download': client.results['download'],
        'upload': client.results['upload'],
        'description': info['description']
    }

# Save results
with open('capacity_analysis.json', 'w') as f:
    json.dump(results, f, indent=2)

print("\nAnalysis Summary:")
for scenario, result in results.items():
    print(f"\n{result['description']}:")
    print(f"  Download: {result['download']['avg']:.1f} Mbps")
    print(f"  Upload:   {result['upload']['avg']:.1f} Mbps")
    print(f"  Latency:  {result['ping']['avg']:.1f} ms")
```

**Run it:**
```bash
python test_capacity_planning.py
```

---

### Use Case 5: Remote Office Network Testing

**Scenario:** Test speed at multiple office locations.

```python
# Create test_multi_site.py
from client.client import SpeedTestClient, ClientConfig

offices = {
    'HQ': '10.0.1.50',
    'Branch_1': '10.0.2.50',
    'Branch_2': '10.0.3.50',
    'Branch_3': '10.0.4.50'
}

results = {}

for office_name, server_ip in offices.items():
    print(f"\n{'='*60}")
    print(f"Testing: {office_name} ({server_ip})")
    print(f"{'='*60}\n")
    
    try:
        config = ClientConfig()
        config.config['connection']['server_host'] = server_ip
        
        client = SpeedTestClient(config)
        client.run_all_tests()
        
        results[office_name] = {
            'server': server_ip,
            'ping': client.results['ping'],
            'download': client.results['download'],
            'upload': client.results['upload']
        }
    except Exception as e:
        print(f"Error testing {office_name}: {e}")
        results[office_name] = {'error': str(e)}

# Print summary
print("\n" + "="*60)
print("MULTI-SITE NETWORK TEST SUMMARY")
print("="*60 + "\n")

print(f"{'Location':<15} {'Ping':<10} {'Download':<15} {'Upload':<15}")
print("-" * 55)

for office_name, result in results.items():
    if 'error' not in result:
        ping = f"{result['ping']['avg']:.1f} ms"
        download = f"{result['download']['avg']:.1f} Mbps"
        upload = f"{result['upload']['avg']:.1f} Mbps"
        print(f"{office_name:<15} {ping:<10} {download:<15} {upload:<15}")
    else:
        print(f"{office_name:<15} ERROR: {result['error']}")

# Save detailed results
import json
with open('multi_site_results.json', 'w') as f:
    json.dump(results, f, indent=2)
```

**Run it:**
```bash
python test_multi_site.py
```

---

### Use Case 6: VoIP/Video Conference Quality Assessment

**Scenario:** Determine if network quality is suitable for real-time applications.

```python
# Create test_voip_readiness.py
from client.client import SpeedTestClient, ClientConfig

def assess_voip_readiness(ping_ms, download_mbps, upload_mbps):
    """
    Assess if network is suitable for VoIP.
    
    Requirements:
    - Ping: < 150 ms (< 50 ms preferred)
    - Download: > 0.5 Mbps
    - Upload: > 0.5 Mbps
    - Jitter: < 30 ms (not measured here)
    """
    
    print("\n" + "="*60)
    print("VoIP NETWORK ASSESSMENT")
    print("="*60 + "\n")
    
    # Ping assessment
    print("LATENCY (Ping):")
    print(f"  Current: {ping_ms:.1f} ms")
    if ping_ms < 50:
        print("  Status:  ✓ EXCELLENT (ideal for VoIP)")
    elif ping_ms < 150:
        print("  Status:  ✓ GOOD (acceptable for VoIP)")
    else:
        print("  Status:  ✗ POOR (problematic for VoIP)")
    
    # Bandwidth assessment
    print("\nBANDWIDTH:")
    print(f"  Download: {download_mbps:.1f} Mbps (minimum: 0.5 Mbps)")
    print(f"  Upload:   {upload_mbps:.1f} Mbps (minimum: 0.5 Mbps)")
    
    if download_mbps >= 1.0 and upload_mbps >= 1.0:
        print("  Status:  ✓ EXCELLENT (supports HD video)")
    elif download_mbps >= 0.5 and upload_mbps >= 0.5:
        print("  Status:  ✓ GOOD (supports standard video)")
    else:
        print("  Status:  ✗ POOR (video may fail)")
    
    # Overall assessment
    print("\nOVERALL ASSESSMENT:")
    
    if ping_ms < 150 and download_mbps >= 0.5 and upload_mbps >= 0.5:
        print("  ✓ Network is SUITABLE for VoIP/Video Conferencing")
        return True
    else:
        print("  ✗ Network may have ISSUES for real-time applications")
        print("\n  Recommendations:")
        if ping_ms >= 150:
            print(f"    - High latency ({ping_ms:.1f}ms) may cause echo/delay")
        if download_mbps < 0.5:
            print(f"    - Download bandwidth ({download_mbps:.1f}Mbps) too low")
        if upload_mbps < 0.5:
            print(f"    - Upload bandwidth ({upload_mbps:.1f}Mbps) too low")
        return False

# Run assessment
config = ClientConfig()
client = SpeedTestClient(config)
client.run_all_tests()

if client.results['ping'] and client.results['download'] and client.results['upload']:
    assess_voip_readiness(
        client.results['ping']['avg'],
        client.results['download']['avg'],
        client.results['upload']['avg']
    )
```

---

### Use Case 7: Network Performance Baseline Establishment

**Scenario:** Establish baseline performance to detect future degradation.

```bash
# Run comprehensive baseline test
mkdir -p performance_baseline

# Take 10 measurements at different times
for i in {1..10}; do
    echo "Baseline measurement $i/10..."
    python client/client.py >> performance_baseline/baseline_$i.log 2>&1
    sleep 3600  # Wait 1 hour between tests
done
```

**Analyze baseline:**
```python
import json
import statistics

measurements = {
    'ping': [],
    'download': [],
    'upload': []
}

# Parse all baseline logs and collect metrics
for i in range(1, 11):
    # Parse baseline_i.log and extract metrics
    pass

# Calculate statistics
for metric, values in measurements.items():
    print(f"\n{metric.upper()}:")
    print(f"  Average:  {statistics.mean(values):.2f}")
    print(f"  Stdev:    {statistics.stdev(values):.2f}")
    print(f"  Min:      {min(values):.2f}")
    print(f"  Max:      {max(values):.2f}")

# Flag degradation > 20% from baseline mean
for metric, values in measurements.items():
    baseline_mean = statistics.mean(values)
    degradation_threshold = baseline_mean * 0.8  # 20% drop
    
    current_value = values[-1]  # Latest measurement
    if current_value < degradation_threshold:
        print(f"\n⚠ WARNING: {metric} degraded from {baseline_mean:.2f} to {current_value:.2f}")
```

---

### Use Case 8: ISP Plan Validation

**Scenario:** Verify you're getting the speeds you pay for.

```bash
# Your ISP plan: 100 Mbps down, 50 Mbps up

python client/client.py

# Results show:
# Download: 92.3 Mbps (92% of advertised)
# Upload: 48.1 Mbps (96% of advertised)

# Interpretation:
# ✓ You're getting ~95% of promised speed
# ✓ Speeds are acceptable
# ✓ No complaint needed

# But if results showed:
# Download: 45.2 Mbps (45% of advertised!)
# Upload: 15.3 Mbps (31% of advertised!)

# ✗ You should contact ISP for complaint
# - Document multiple test results
# - Test at different times
# - Test from multiple locations on your network
```

---

## Technical Examples

### Example 1: Custom Configuration for High-Speed Network

**Scenario:** Testing on Gigabit+ network

```json
{
  "server": {
    "buffer_size": 262144,
    "timeout": 60
  },
  "test": {
    "test_duration": 30,
    "packet_size": "10MB"
  }
}
```

**Rationale:**
- Larger buffer (262KB vs 64KB) reduces context switches
- Longer test duration (30s vs 10s) improves stability
- Larger packet (10MB) reduces packet rate overhead

---

### Example 2: Custom Configuration for Low-Bandwidth Network

**Scenario:** Testing on slow connection (ADSL, 4G, etc.)

```json
{
  "server": {
    "buffer_size": 32768,
    "timeout": 120
  },
  "test": {
    "test_duration": 20,
    "packet_size": "100KB"
  }
}
```

**Rationale:**
- Smaller buffer to reduce memory pressure
- Longer timeout for slow connections
- Longer test duration for more stable average
- Smaller packets to reduce timeout probability

---

### Example 3: Automated Testing with Reporting

```python
# create automated_testing.py
import subprocess
import json
from datetime import datetime
import smtplib
from email.mime.text import MIMEText

def run_speed_test():
    """Run speed test and capture results."""
    result = subprocess.run(
        ['python', 'client/client.py'],
        capture_output=True,
        text=True
    )
    return result

def parse_results(log_output):
    """Parse results from client output."""
    # Extract metrics from output
    results = {}
    # ... parsing logic
    return results

def send_email_report(results):
    """Send results via email."""
    msg = MIMEText(f"""
    Daily Speed Test Report
    =======================
    
    Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    
    Ping: {results['ping']:.2f} ms
    Download: {results['download']:.2f} Mbps
    Upload: {results['upload']:.2f} Mbps
    """)
    
    msg['Subject'] = "Daily Speed Test Report"
    msg['From'] = "speedtest@example.com"
    msg['To'] = "admin@example.com"
    
    with smtplib.SMTP('localhost') as server:
        server.send_message(msg)

def main():
    # Run test
    result = run_speed_test()
    
    # Parse results
    metrics = parse_results(result.stdout)
    
    # Send report
    send_email_report(metrics)
    
    # Log to database (optional)
    # save_to_database(metrics)

if __name__ == '__main__':
    main()
```

---

### Example 4: Performance Threshold Monitoring

```python
# create threshold_monitor.py
from client.client import SpeedTestClient, ClientConfig

THRESHOLDS = {
    'ping_max_ms': 100,
    'download_min_mbps': 50,
    'upload_min_mbps': 20
}

def check_thresholds(results):
    """Check if results meet thresholds."""
    failures = []
    
    if results['ping']['avg'] > THRESHOLDS['ping_max_ms']:
        failures.append(
            f"Latency too high: {results['ping']['avg']:.1f}ms "
            f"> {THRESHOLDS['ping_max_ms']}ms"
        )
    
    if results['download']['avg'] < THRESHOLDS['download_min_mbps']:
        failures.append(
            f"Download too low: {results['download']['avg']:.1f}Mbps "
            f"< {THRESHOLDS['download_min_mbps']}Mbps"
        )
    
    if results['upload']['avg'] < THRESHOLDS['upload_min_mbps']:
        failures.append(
            f"Upload too low: {results['upload']['avg']:.1f}Mbps "
            f"< {THRESHOLDS['upload_min_mbps']}Mbps"
        )
    
    return failures

# Run test
config = ClientConfig()
client = SpeedTestClient(config)
client.run_all_tests()

# Check thresholds
failures = check_thresholds(client.results)

if failures:
    print("⚠ THRESHOLD VIOLATIONS:")
    for failure in failures:
        print(f"  - {failure}")
    exit(1)  # Fail for monitoring systems
else:
    print("✓ All thresholds met")
    exit(0)
```

**Usage in monitoring:**
```bash
# Add to crontab with alerting
*/5 * * * * python threshold_monitor.py || send_alert.sh
```

---

## Docker Examples (Future)

### Example: Running in Docker

```dockerfile
# Dockerfile for server
FROM python:3.10-slim

WORKDIR /app
COPY server/ /app/server/
COPY config/ /app/config/
COPY requirements.txt /app/

EXPOSE 5000

CMD ["python", "server/server.py"]
```

```bash
# Build and run
docker build -t speed-test-server .
docker run -p 5000:5000 speed-test-server
```

---

## Kubernetes Deployment (Future)

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: speed-test-server
spec:
  replicas: 3
  selector:
    matchLabels:
      app: speed-test-server
  template:
    metadata:
      labels:
        app: speed-test-server
    spec:
      containers:
      - name: server
        image: speed-test-server:latest
        ports:
        - containerPort: 5000
        resources:
          requests:
            memory: "128Mi"
            cpu: "100m"
          limits:
            memory: "512Mi"
            cpu: "500m"
---
apiVersion: v1
kind: Service
metadata:
  name: speed-test-service
spec:
  type: LoadBalancer
  ports:
  - port: 5000
    targetPort: 5000
  selector:
    app: speed-test-server
```

---

## Summary of Use Cases

| Use Case | Frequency | Goal | Metric |
|----------|-----------|------|--------|
| ISP Monitoring | Hourly | Track performance | Mbps trend |
| Troubleshooting | On-demand | Diagnose issues | Mbps vs expected |
| WiFi Analysis | Weekly | Optimize wireless | Mbps comparison |
| Capacity Planning | Monthly | Growth projection | Peak Mbps needed |
| Multi-site Testing | Daily | Network health | Mbps per location |
| VoIP Readiness | Monthly | Application support | Mbps + ms |
| Baseline Establishment | Once | Create reference | Mbps mean/stdev |
| Plan Validation | Quarterly | ISP compliance | % of advertised |

---

**For more examples and use cases, see:**
- `SETUP.md` - Configuration examples
- `ARCHITECTURE.md` - Design patterns and implementation details
- `README.md` - Feature overview
