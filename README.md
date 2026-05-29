# VELOCITY — Speed Test App
## Complete Setup & Deployment Guide

---

## WHAT YOU GET

- `/server/index.js`   — Express.js backend (download / upload / ping endpoints)
- `/public/index.html` — Full frontend (no build step, pure HTML/CSS/JS)
- `/package.json`      — Node.js dependencies

---

## STEP 1 — Prerequisites

Install **Node.js** (v16 or higher) if you don't have it:

- **Windows / Mac**: Download the installer from https://nodejs.org (choose LTS)
- **Ubuntu/Debian Linux**:
  ```bash
  curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
  sudo apt-get install -y nodejs
  ```

Verify installation:
```bash
node --version   # should print v16.x or higher
npm --version    # should print 8.x or higher
```

---

## STEP 2 — Get the project files

**Option A — Download the ZIP** (from Claude's file link):
1. Download `speedtest.zip`
2. Extract / unzip it somewhere (e.g. `~/speedtest` or `C:\speedtest`)
3. Open a terminal / command prompt and `cd` into that folder:
   ```bash
   cd ~/speedtest
   ```

**Option B — Copy manually**:
Create a folder called `speedtest` with this structure:
```
speedtest/
  package.json
  server/
    index.js
  public/
    index.html
```

---

## STEP 3 — Install dependencies

Inside the `speedtest` folder, run:
```bash
npm install
```
This installs `express` and `cors` (takes ~10 seconds).

---

## STEP 4 — Run locally (development)

```bash
npm start
```

Open your browser at: **http://localhost:3000**

You should see the VELOCITY speed test interface. Hit "START TEST".

> **Tip**: To use auto-restart on file changes during development, run `npm run dev` instead (requires nodemon, installed automatically).

---

## STEP 5 — Deploy to the internet

Choose ONE of the following options:

---

### Option A — Railway (easiest, free tier)

1. Go to https://railway.app and sign up (free)
2. Click **"New Project" → "Deploy from GitHub repo"**
   - Or use **"Empty project" → "Deploy from template"** and paste your files
3. Railway auto-detects Node.js and runs `npm start`
4. Click your project → **"Settings" → "Networking"** → generate a public domain
5. Done — your speed test is live at `https://your-app.up.railway.app`

---

### Option B — Render (free tier, no credit card)

1. Go to https://render.com and sign up
2. Click **"New" → "Web Service"**
3. Connect your GitHub repo (push your code to GitHub first)
   ```bash
   git init
   git add .
   git commit -m "initial"
   git remote add origin https://github.com/YOUR_USER/speedtest.git
   git push -u origin main
   ```
4. In Render settings:
   - **Build command**: `npm install`
   - **Start command**: `npm start`
   - **Environment**: Node
5. Click **"Create Web Service"** — Render builds and deploys automatically
6. Your URL: `https://your-app.onrender.com`

---

### Option C — VPS / Server (DigitalOcean, Linode, AWS EC2)

1. SSH into your server
2. Install Node.js (see Step 1, Linux instructions)
3. Upload your files via SCP or git:
   ```bash
   git clone https://github.com/YOUR_USER/speedtest.git
   cd speedtest
   npm install
   ```
4. Install PM2 (keeps the app running after logout):
   ```bash
   npm install -g pm2
   pm2 start server/index.js --name speedtest
   pm2 save
   pm2 startup   # follow the printed command to enable auto-start
   ```
5. (Optional) Set up Nginx as a reverse proxy on port 80:
   ```nginx
   server {
     listen 80;
     server_name yourdomain.com;

     location / {
       proxy_pass http://localhost:3000;
       proxy_http_version 1.1;
       proxy_set_header Upgrade $http_upgrade;
       proxy_set_header Connection 'upgrade';
       proxy_set_header Host $host;
       proxy_cache_bypass $http_upgrade;
     }
   }
   ```
   Then: `sudo nginx -t && sudo systemctl reload nginx`

---

### Option D — Fly.io (free, global CDN)

1. Install flyctl: https://fly.io/docs/hands-on/install-flyctl/
2. Log in: `fly auth login`
3. In your project folder:
   ```bash
   fly launch   # follow the prompts, say YES to creating a Postgres DB if asked (not needed)
   fly deploy
   ```
4. Your app will be at `https://your-app.fly.dev`

---

## ENVIRONMENT VARIABLES

| Variable | Default | Description               |
|----------|---------|---------------------------|
| `PORT`   | `3000`  | Port the server listens on |

Most hosting platforms set `PORT` automatically.

---

## FOLDER STRUCTURE

```
speedtest/
├── package.json          ← Node.js project config + scripts
├── server/
│   └── index.js          ← Express backend
│       ├── GET  /api/ping      → latency test
│       ├── GET  /api/download  → sends random bytes (10MB default)
│       ├── POST /api/upload    → receives data
│       └── GET  /api/info      → server info
└── public/
    └── index.html         ← Complete frontend (no build needed)
```

---

## TROUBLESHOOTING

**Port already in use**
```bash
PORT=4000 npm start
```

**"Cannot find module 'express'"**
```bash
npm install
```

**Upload test shows 0 Mbps**  
Some browsers don't support streaming uploads. The app falls back to a standard upload automatically. This is expected behavior.

**Speed results seem low compared to Speedtest.net**  
This is a self-hosted test — results reflect the speed between your browser and *your server*, not to a globally optimized CDN. Host the server close to where you'll be testing from for best results.

---

## CUSTOMIZATION

- **Change test file sizes**: Edit `DOWNLOAD_SIZE` and `UPLOAD_SIZE` in `public/index.html`
- **Change gauge max (Mbps)**: Edit `GAUGE_MAX` in `public/index.html` (default: 200 Mbps)
- **Change server port**: Set `PORT` environment variable or edit `server/index.js`
- **Add HTTPS**: Use your hosting provider's built-in SSL, or add `certbot` with Nginx on a VPS
