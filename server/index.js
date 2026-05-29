const express = require('express');
const cors = require('cors');
const path = require('path');
const crypto = require('crypto');

const app = express();
const PORT = process.env.PORT || 3000;

app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, '../public')));

// ─── Download Test ────────────────────────────────────────────────────────────
// Sends a chunk of random bytes; client measures how fast it arrives
app.get('/api/download', (req, res) => {
  const size = parseInt(req.query.size) || 10 * 1024 * 1024; // default 10 MB
  const clampedSize = Math.min(Math.max(size, 1024), 50 * 1024 * 1024); // 1KB – 50MB

  res.setHeader('Content-Type', 'application/octet-stream');
  res.setHeader('Content-Length', clampedSize);
  res.setHeader('Cache-Control', 'no-store, no-cache, must-revalidate');
  res.setHeader('Pragma', 'no-cache');

  // Stream random data in 64 KB chunks to keep memory low
  const CHUNK = 64 * 1024;
  let sent = 0;

  function sendChunk() {
    if (sent >= clampedSize) {
      res.end();
      return;
    }
    const remaining = clampedSize - sent;
    const chunkSize = Math.min(CHUNK, remaining);
    const buf = crypto.randomBytes(chunkSize);
    sent += chunkSize;

    if (!res.write(buf)) {
      res.once('drain', sendChunk);
    } else {
      setImmediate(sendChunk);
    }
  }
  sendChunk();
});

// ─── Upload Test ──────────────────────────────────────────────────────────────
// Receives data from the client; client measures how fast it was sent
app.post('/api/upload', (req, res) => {
  let received = 0;
  req.on('data', (chunk) => { received += chunk.length; });
  req.on('end', () => {
    res.json({ received, ok: true });
  });
  req.on('error', () => res.status(400).json({ ok: false }));
});

// ─── Ping / Latency Test ──────────────────────────────────────────────────────
app.get('/api/ping', (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  res.json({ ts: Date.now(), ok: true });
});

// ─── Server info ──────────────────────────────────────────────────────────────
app.get('/api/info', (req, res) => {
  res.json({
    server: 'SpeedTest Server',
    version: '1.0.0',
    uptime: process.uptime(),
  });
});

// ─── SPA fallback ─────────────────────────────────────────────────────────────
app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, '../public/index.html'));
});

app.listen(PORT, () => {
  console.log(`🚀 SpeedTest server running at http://localhost:${PORT}`);
});
