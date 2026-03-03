# Production Deployment Guide
## Sandpiper Car Wash - Full Stack Deployment

This guide covers deploying your backend and frontend for production, including Play Store requirements.

---

## 📋 Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Production Architecture                   │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Android App (Play Store)                                   │
│         ↓                                                    │
│  Web App (Vercel/Netlify)                                   │
│         ↓                                                    │
│  Backend API (VPS/Cloud)                                    │
│         ↓                                                    │
│  Database (PostgreSQL)                                      │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Option 1: Recommended (Cloud VPS)

**Best for**: Production, scalability, full control

### Backend Deployment (VPS)

#### Provider Options:

| Provider | Price/Month | Specs | Best For |
|----------|-------------|-------|----------|
| **DigitalOcean** | $12 | 2GB RAM, 1 CPU, 50GB SSD | Starting out |
| **Linode** | $12 | 2GB RAM, 1 CPU, 50GB SSD | Starting out |
| **Hetzner** | €5 | 2GB RAM, 1 CPU, 20GB SSD | Budget option |
| **AWS EC2** | $15+ | 2GB RAM, 1 CPU, 30GB SSD | Enterprise |
| **Google Cloud** | $15+ | 2GB RAM, 1 CPU, 30GB SSD | Enterprise |

#### Step-by-Step: DigitalOcean Deployment

**1. Create Droplet**

```bash
# Login to DigitalOcean
# Create Droplet with:
# - OS: Ubuntu 22.04 LTS
# - Plan: Basic ($12/month)
# - Region: Choose closest to your users
# - Enable: IPv6, Monitoring
```

**2. SSH into Server**

```bash
ssh root@your-server-ip
```

**3. Install Dependencies**

```bash
# Update system
apt update && apt upgrade -y

# Install Python, Node.js, PostgreSQL, Nginx
apt install -y python3 python3-pip python3-venv \
               nodejs npm \
               postgresql postgresql-contrib \
               nginx \
               certbot python3-certbot-nginx \
               git curl wget

# Install Docker (optional, for containerized deployment)
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
```

**4. Setup PostgreSQL Database**

```bash
# Start PostgreSQL
systemctl start postgresql
systemctl enable postgresql

# Create database and user
sudo -u postgres psql

CREATE DATABASE carwash_prod;
CREATE USER carwash_user WITH PASSWORD 'your-strong-password-here';
GRANT ALL PRIVILEGES ON DATABASE carwash_prod TO carwash_user;
\q
```

**5. Deploy Backend**

```bash
# Create app directory
mkdir -p /var/www/carwash/backend
cd /var/www/carwash/backend

# Clone your repository (or upload via SCP)
git clone https://github.com/your-username/car_wash.git .
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cat > .env << EOF
DATABASE_URL=postgresql://carwash_user:your-strong-password-here@localhost:5432/carwash_prod
SECRET_KEY=your-super-secret-key-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
EMAIL_FROM=noreply@sandpiper.com
CORS_ORIGINS=["https://sandpiper.com","https://www.sandpiper.com"]
EOF

# Initialize database
python -m src.main  # Or your migration command

# Create systemd service
cat > /etc/systemd/system/carwash-backend.service << EOF
[Unit]
Description=Sandpiper Car Wash Backend
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/carwash/backend
Environment="PATH=/var/www/carwash/backend/venv/bin"
ExecStart=/var/www/carwash/backend/venv/bin/uvicorn src.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
systemctl daemon-reload
systemctl enable carwash-backend
systemctl start carwash-backend
systemctl status carwash-backend
```

**6. Setup Nginx Reverse Proxy**

```bash
# Create Nginx config
cat > /etc/nginx/sites-available/carwash << EOF
server {
    listen 80;
    server_name api.sandpiper.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Rate limiting
    location /api/v1/login {
        limit_req zone=login burst=5 nodelay;
        proxy_pass http://127.0.0.1:8000;
    }
}

# Rate limiting zone
limit_req_zone \$binary_remote_addr zone=login:10m rate=5r/m;
EOF

# Enable site
ln -s /etc/nginx/sites-available/carwash /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx
```

**7. Setup SSL Certificate (HTTPS)**

```bash
# Get SSL certificate (free via Let's Encrypt)
certbot --nginx -d api.sandpiper.com

# Auto-renewal is configured automatically
# Test renewal:
certbot renew --dry-run
```

---

### Frontend Deployment (Vercel - Recommended)

**Why Vercel**: Free tier, automatic deployments, global CDN, Next.js optimized

**1. Push to GitHub**

```bash
cd /home/misbah/projects/car_wash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/your-username/car_wash.git
git push -u origin main
```

**2. Deploy to Vercel**

```bash
# Install Vercel CLI
npm install -g vercel

# Login
vercel login

# Deploy
cd frontend
vercel --prod
```

**3. Configure in Vercel Dashboard**

1. Go to https://vercel.com/dashboard
2. Import your GitHub repository
3. Set build settings:
   - **Framework Preset**: Next.js
   - **Build Command**: `npm run build`
   - **Output Directory**: `out` (for static export)
4. Add environment variables:
   ```
   NEXT_PUBLIC_BACKEND_URL=https://api.sandpiper.com
   NEXT_PUBLIC_APP_ENV=production
   ```

**4. Connect Custom Domain**

1. In Vercel dashboard → Settings → Domains
2. Add: `sandpiper.com` and `www.sandpiper.com`
3. Update DNS records at your domain registrar:
   ```
   Type: CNAME
   Name: www
   Value: cname.vercel-dns.com
   
   Type: A
   Name: @
   Value: 76.76.21.21
   ```

---

## 🐳 Option 2: Docker Deployment (Simpler)

**Best for**: Consistency, easy scaling, CI/CD

### Docker Compose Setup

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: carwash_prod
      POSTGRES_USER: carwash_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - carwash_network
    restart: always

  backend:
    build: ./backend
    command: uvicorn src.main:app --host 0.0.0.0 --port 8000
    environment:
      DATABASE_URL: postgresql://carwash_user:${DB_PASSWORD}@postgres:5432/carwash_prod
      SECRET_KEY: ${SECRET_KEY}
      CORS_ORIGINS: '["https://sandpiper.com"]'
    depends_on:
      - postgres
    networks:
      - carwash_network
    restart: always

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - backend
    networks:
      - carwash_network
    restart: always

volumes:
  postgres_data:

networks:
  carwash_network:
    driver: bridge
```

**Deploy:**

```bash
docker-compose -f docker-compose.prod.yml up -d
```

---

## ☁️ Option 3: Platform-as-a-Service (Easiest)

**Best for**: Quick deployment, no server management

### Backend: Railway.app

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Deploy
cd backend
railway init
railway up
```

**Cost**: $5/month + usage

### Backend: Render.com

```bash
# Push to Git
# Connect repository in Render dashboard
# Configure:
# - Build Command: pip install -r requirements.txt
# - Start Command: uvicorn src.main:app --host 0.0.0.0 --port 8000
```

**Cost**: Free tier available, $7/month for dedicated

### Frontend: Vercel (Free)

Same as Option 1.

---

## 📱 Play Store Requirements

### 1. Privacy Policy URL

**Required for Play Store submission**

Create a simple privacy policy page:

```bash
# Deploy to Vercel as static page
# Or use: https://www.privacypolicies.com/
```

**URL**: `https://sandpiper.com/privacy`

### 2. Backend URL Configuration

Update backend CORS to allow Capacitor:

```python
# backend/src/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://sandpiper.com",
        "https://www.sandpiper.com",
        "capacitor://localhost",  # Android app
        "http://localhost",  # Local testing
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 3. Update Frontend Environment

```env
# frontend/.env.production
NEXT_PUBLIC_BACKEND_URL=https://api.sandpiper.com
NEXT_PUBLIC_APP_ENV=production
```

### 4. Update Android App Configuration

```json
// frontend/capacitor.config.json
{
  "server": {
    "androidScheme": "https",
    "allowNavigation": [
      "api.sandpiper.com",
      "sandpiper.com"
    ]
  }
}
```

---

## 💰 Cost Breakdown

| Service | Monthly Cost | Annual Cost |
|---------|-------------|-------------|
| **Backend VPS** (DigitalOcean) | $12 | $144 |
| **Frontend** (Vercel) | $0 (Free tier) | $0 |
| **Database** (Included in VPS) | $0 | $0 |
| **Domain** (Namecheap) | $1 | $12 |
| **SSL Certificate** (Let's Encrypt) | $0 | $0 |
| **Play Store Console** | - | $25 (one-time) |
| **Total** | **$13/month** | **$181/year** |

---

## 🔐 Security Checklist

- [ ] **HTTPS enabled** on all endpoints
- [ ] **Strong passwords** for database and admin
- [ ] **Environment variables** for secrets (never commit .env)
- [ ] **Firewall configured** (only ports 80, 443, 22 open)
- [ ] **Regular backups** of database
- [ ] **Rate limiting** on API endpoints
- [ ] **CORS configured** for production domains only
- [ ] **JWT secret key** is 32+ characters
- [ ] **Database user** has limited permissions
- [ ] **SSH key authentication** (disable password login)

---

## 📊 Monitoring Setup

### Backend Monitoring

```bash
# Install monitoring tools
apt install -y htop iotop nethogs

# Setup log rotation
cat > /etc/logrotate.d/carwash << EOF
/var/www/carwash/backend/logs/*.log {
    daily
    rotate 7
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
}
EOF
```

### Uptime Monitoring

Use free services:
- **UptimeRobot**: https://uptimerobot.com/
- **Pingdom**: 14-day free trial

---

## 🚀 Quick Deploy Commands

### Backend (VPS)

```bash
# SSH into server
ssh root@your-server-ip

# Deploy script
cd /var/www/carwash/backend
git pull
source venv/bin/activate
pip install -r requirements.txt
systemctl restart carwash-backend
```

### Frontend (Vercel)

```bash
# Deploy
cd frontend
git push origin main  # Auto-deploys on Vercel
# OR
vercel --prod
```

### Android App

```bash
# Build after updating backend URL
npm run build:android
cd android
./gradlew bundleRelease
# Upload app-release.aab to Play Console
```

---

## 📞 Support & Troubleshooting

### Backend Not Responding

```bash
# Check service status
systemctl status carwash-backend

# Check logs
journalctl -u carwash-backend -f

# Restart service
systemctl restart carwash-backend
```

### Database Connection Issues

```bash
# Check PostgreSQL status
systemctl status postgresql

# Test connection
psql -U carwash_user -d carwash_prod -h localhost
```

### SSL Certificate Issues

```bash
# Renew certificate
certbot renew

# Check Nginx config
nginx -t
systemctl restart nginx
```

---

## ✅ Pre-Launch Checklist

- [ ] Backend deployed and accessible at `https://api.sandpiper.com`
- [ ] Frontend deployed at `https://sandpiper.com`
- [ ] SSL certificates valid for both domains
- [ ] Database backed up automatically
- [ ] CORS configured for production domains
- [ ] Environment variables set correctly
- [ ] Privacy policy published
- [ ] Terms of service published
- [ ] Contact email configured
- [ ] Play Store listing ready
- [ ] AAB file built and signed
- [ ] App screenshots uploaded
- [ ] Push notifications configured (Firebase)

---

## 🎯 Recommended Setup

**For Launch:**

| Component | Provider | Cost |
|-----------|----------|------|
| **Backend** | DigitalOcean Droplet | $12/mo |
| **Frontend** | Vercel | Free |
| **Database** | PostgreSQL (same VPS) | Included |
| **Domain** | Namecheap | $12/yr |
| **Email** | Gmail SMTP | Free |
| **Monitoring** | UptimeRobot | Free |

**Total**: ~$13/month + $25 one-time Play Store fee

---

**Ready to deploy? Start with the DigitalOcean + Vercel combination for the best balance of cost, control, and ease of use!**
