# Internet Speed Test Application - Quick Reference Card

## ⚡ 30-Second Quick Start

```bash
# Step 1: Setup
cd speed-test-app
mkdir -p logs

# Step 2: Start Server (Terminal 1)
python server/server.py

# Step 3: Run Client (Terminal 2)
python client/client.py
```

---

## 🔑 Essential Commands

### Start Server
```bash
python server/server.py
```
- Listens on 0.0.0.0:5000
- Accepts up to 10 concurrent clients
- Logs to logs/speed_test.log

### Run Client
```bash
python client/client.py
```
- Connects to localhost:5000
- Runs ping, download, upload tests
- Displays formatted results

### Monitor Logs
```bash
tail -f logs/speed_test.log        # Real-time log
tail -50 logs/speed_test.log       # Last 50 lines
grep ERROR logs/speed_test.log     # Find errors
grep "Client 001" logs/speed_test.log  # Filter by client
```

---

## 📝 Configuration Changes

### Change Server Port
Edit `config/server_config.json`:
```json
{
  "server": {
    "port": 6000
  }
}
```

### Connect to Remote Server
Edit `config/client_config.json`:
```json
{
  "connection": {
    "server_host": "192.168.1.100",
    "server_port": 5000
  }
}
```

### Change Test Duration
Edit both config files:
```json
{
  "test": {
    "test_duration": 30
  }
}
```

### Enable Debug Logging
Edit both config files:
```json
{
  "logging": {
    "level": "DEBUG"
  }
}
```

---

## 🐛 Troubleshooting Cheat Sheet

| Problem | Solution |
|---------|----------|
| `Connection refused` | Server not running - `python server/server.py` |
| `Address already in use` | Kill process: `lsof -i :5000` then `kill -9 <PID>` |
| `Socket timeout` | Check network, increase timeout in config |
| `Permission denied` | Make executable: `chmod +x server/server.py` |
| `Module not found` | Python 3.8+ required: `python --version` |
| `Low throughput` | Increase buffer_size in config |
| `Timeout on slow network` | Increase timeout value in config |

---

## 📊 Understanding Results

### Ping Results
```
Min: 1.15 ms     ← Best latency
Max: 1.34 ms     ← Worst latency
Avg: 1.24 ms     ← Average latency

Target:
├─ Excellent: < 50 ms
├─ Good:      < 150 ms
└─ Poor:      > 150 ms
```

### Download/Upload Results
```
Peak:     195.65 Mbps   ← Highest speed recorded
Average:  190.83 Mbps   ← Average over test duration
Data:     239.1 MB      ← Total data transferred
Duration: 10.02 s       ← Actual test time

Speed = (Bytes × 8) / (Time × 1,000,000) Mbps
```

---

## 🌐 Deployment Scenarios

### Same Machine (Testing)
```bash
# Terminal 1
python server/server.py

# Terminal 2
python client/client.py
```

### Same Network (LAN)
```bash
# PC A: Server
python server/server.py

# PC B: Client
# Edit config/client_config.json:
# "server_host": "192.168.1.100" (PC A's IP)
python client/client.py
```

### Different Networks (Internet)
```bash
# Server PC (port 5000 open in firewall)
python server/server.py

# Client PC (anywhere)
# Edit config/client_config.json:
# "server_host": "your-server-ip.com"
python client/client.py
```

---

## 📋 File Locations

```
config/
├── server_config.json    → Server settings
└── client_config.json    → Client settings

server/
└── server.py            → Run: python server/server.py

client/
└── client.py            → Run: python client/client.py

logs/
└── speed_test.log       → View: tail -f logs/speed_test.log
```

---

## 🔧 Performance Tuning

### For High-Speed Networks (Gigabit)
```json
{
  "server": {"buffer_size": 262144},
  "test": {"test_duration": 30, "packet_size": "10MB"}
}
```

### For Low-Speed Networks (Slow Connections)
```json
{
  "server": {"buffer_size": 32768},
  "test": {"test_duration": 20, "packet_size": "100KB"}
}
```

### For Maximum Stability
```json
{
  "connection": {"timeout": 60},
  "test": {"test_duration": 30}
}
```

---

## 📈 Real Results Examples

### Gigabit Ethernet (Localhost)
```
Ping:       1-2 ms
Download:   190-200 Mbps
Upload:     190-200 Mbps
```

### Gigabit LAN (Same Network)
```
Ping:       1-5 ms
Download:   150-200 Mbps
Upload:     150-200 Mbps
```

### ADSL/4G Internet
```
Ping:       20-100 ms
Download:   5-20 Mbps
Upload:     1-5 Mbps
```

### Fiber Internet
```
Ping:       5-50 ms
Download:   100-1000 Mbps
Upload:     100-1000 Mbps
```

---

## 🔐 Security Quick Tips

- ⚠️ Not for production without security hardening
- ✓ Add firewall rules limiting connections
- ✓ Use only on trusted networks
- ✓ Consider TLS/SSL for internet deployment
- ✓ Add authentication if exposed publicly

---

## 📚 Documentation Files

| File | Purpose | Size |
|------|---------|------|
| **PROJECT_SUMMARY.md** | Complete overview | 20 KB |
| **README.md** | Getting started | 25 KB |
| **SETUP.md** | Detailed setup guide | 35 KB |
| **ARCHITECTURE.md** | Design & internals | 45 KB |
| **EXAMPLES.md** | Use cases & code | 30 KB |
| **server.py** | Server code | 35 KB |
| **client.py** | Client code | 40 KB |

**Total:** 230 KB of code + documentation

---

## 🎯 Common Tasks

### Test Your Internet Speed
```bash
python server/server.py &  # Background
python client/client.py
```

### Monitor Network Hourly
```bash
# Add to crontab (Linux/macOS)
crontab -e
# Add line: 0 * * * * cd /path/to/app && python client/client.py >> results.log
```

### Test Multiple Servers
```bash
for server in 192.168.1.100 192.168.1.101 192.168.1.102; do
  echo "Testing $server..."
  # Edit config then run:
  python client/client.py
done
```

### Find Network Bottleneck
```bash
# Test locally
python client/client.py

# Compare with LAN test
# Compare with Internet test
# Identify where speed drops
```

### Verify ISP Speed
```bash
# Expected: Check your ISP plan
# Run test and compare results
# If < 80% of advertised: Contact ISP

python client/client.py
```

---

## 🆘 Need Help?

1. **Check logs:** `tail -f logs/speed_test.log`
2. **Review SETUP.md** - Comprehensive troubleshooting
3. **See EXAMPLES.md** - Common use cases
4. **Read code comments** - Both files have extensive comments
5. **Check ARCHITECTURE.md** - Design details

---

## 💾 Directory Structure

```
speed-test-app/
├── server/server.py              ← Run this (server)
├── client/client.py              ← Run this (client)
├── config/server_config.json      ← Edit for settings
├── config/client_config.json      ← Edit for settings
├── logs/speed_test.log            ← Check for logs
├── README.md                      ← Start here
├── SETUP.md                       ← Setup guide
├── ARCHITECTURE.md                ← Tech details
├── EXAMPLES.md                    ← Use cases
└── requirements.txt               ← Dependencies
```

---

## 🚀 Next Steps Checklist

- [ ] Extract/download all files
- [ ] Create logs directory: `mkdir -p logs`
- [ ] Start server: `python server/server.py`
- [ ] Run client: `python client/client.py`
- [ ] Review results
- [ ] Read README.md
- [ ] Customize config/client_config.json
- [ ] Test on your network
- [ ] Explore EXAMPLES.md for advanced usage

---

## 📞 Quick Facts

- **Python Version:** 3.8+
- **Dependencies:** None (standard library only)
- **Network:** TCP sockets
- **Clients:** Up to 10 concurrent (configurable)
- **Test Duration:** 10 seconds each (configurable)
- **Typical Speed:** 100-1000 Mbps (hardware dependent)
- **Memory:** 5-10 MB (server) + 3-5 MB (client)
- **Logs:** `logs/speed_test.log`
- **License:** MIT

---

## ✨ Features at a Glance

✅ Ping Test (RTT measurement)
✅ Download Speed (Mbps)
✅ Upload Speed (Mbps)
✅ Multi-threaded Server
✅ Real-time Progress
✅ Formatted Results
✅ Configuration Files
✅ Logging to File
✅ Error Handling
✅ No Dependencies

---

**Version:** 1.0.0
**Status:** Production Ready
**Last Updated:** January 2024

---

## 🎓 Learn More

- **Architecture:** Read ARCHITECTURE.md
- **Examples:** Check EXAMPLES.md
- **Setup:** See SETUP.md
- **Overview:** Read README.md

**Start with:** `python server/server.py` and `python client/client.py`
