# VPS Builder Deployment Guide

This guide walks through deploying VPS Builder on a production server.

## Prerequisites

- Ubuntu/Debian-based Linux VPS
- Root or sudo access
- Python 3.10+
- NGINX (recommended)
- SSL certificate (Let's Encrypt recommended)

---

## Step 1: Prepare the Server

### Update system packages
```bash
sudo apt update
sudo apt upgrade -y
```

### Install required packages
```bash
sudo apt install -y python3 python3-pip python3-venv nginx git
```

### Create application user (optional but recommended)
```bash
sudo useradd -r -s /bin/bash -d /opt/vpsbuilder vpsbuilder
```

---

## Step 2: Install VPS Builder

### Clone the repository
```bash
sudo mkdir -p /opt/vpsbuilder
cd /opt/vpsbuilder
# Clone as root since /opt/vpsbuilder is a system directory
# Ownership will be corrected in the next step
sudo git clone https://github.com/Cbetts1/Let-s-.git .
sudo chown -R vpsbuilder:vpsbuilder /opt/vpsbuilder
```

### Create virtual environment
```bash
sudo -u vpsbuilder python3 -m venv /opt/vpsbuilder/venv
sudo -u vpsbuilder /opt/vpsbuilder/venv/bin/pip install -r /opt/vpsbuilder/backend/requirements.txt
```

### Create data directories
```bash
sudo mkdir -p /opt/vpsbuilder/data/projects
sudo mkdir -p /var/www/live
sudo chown -R vpsbuilder:vpsbuilder /opt/vpsbuilder/data
sudo chown -R vpsbuilder:www-data /var/www/live
sudo chmod -R 775 /var/www/live
```

---

## Step 3: Configure Environment

### Create configuration file
```bash
sudo cp /opt/vpsbuilder/.env.example /opt/vpsbuilder/.env
sudo nano /opt/vpsbuilder/.env
```

### Minimal production configuration
```bash
# Directories
VPSBUILDER_BASE=/opt/vpsbuilder
VPSBUILDER_DATA=/opt/vpsbuilder/data
VPSBUILDER_LIVE=/var/www/live

# Server (localhost only - NGINX will proxy)
VPSBUILDER_HOST=127.0.0.1
VPSBUILDER_PORT=8765

# AI Provider (choose based on your needs)
AI_PROVIDER=stub  # or openai, ollama

# Security - generate a strong token
VPSBUILDER_TOKEN=$(openssl rand -hex 32)

# If using OpenAI
# OPENAI_API_KEY=sk-your-key-here
# OPENAI_MODEL=gpt-4o-mini
```

### Set proper permissions
```bash
sudo chown vpsbuilder:vpsbuilder /opt/vpsbuilder/.env
sudo chmod 600 /opt/vpsbuilder/.env
```

---

## Step 4: Setup systemd Service

### Copy and edit service file
```bash
sudo cp /opt/vpsbuilder/deployment/vpsbuilder.service /etc/systemd/system/
sudo nano /etc/systemd/system/vpsbuilder.service
```

**Adjust these lines if needed:**
- `User=vpsbuilder` (or your preferred user)
- `WorkingDirectory=/opt/vpsbuilder/backend`
- `EnvironmentFile=/opt/vpsbuilder/.env`

### Enable and start service
```bash
sudo systemctl daemon-reload
sudo systemctl enable vpsbuilder
sudo systemctl start vpsbuilder
```

### Check status
```bash
sudo systemctl status vpsbuilder
sudo journalctl -u vpsbuilder -f  # View logs
```

---

## Step 5: Configure NGINX

### Create NGINX site configuration
```bash
sudo nano /etc/nginx/sites-available/vpsbuilder
```

### Basic HTTP configuration
```nginx
server {
    listen 80;
    server_name builder.yourdomain.com;

    # Increase max upload size for file uploads
    client_max_body_size 50M;

    location / {
        proxy_pass http://127.0.0.1:8765;
        proxy_http_version 1.1;
        
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support (for future features)
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        
        # Timeouts for long AI requests
        proxy_read_timeout 300;
        proxy_connect_timeout 300;
        proxy_send_timeout 300;
    }

    # Optional: Serve live sites
    location /live/ {
        alias /var/www/live/;
        autoindex off;
        try_files $uri $uri/ =404;
    }
}
```

### Enable the site
```bash
sudo ln -s /etc/nginx/sites-available/vpsbuilder /etc/nginx/sites-enabled/
sudo nginx -t  # Test configuration
sudo systemctl reload nginx
```

---

## Step 6: Setup SSL with Let's Encrypt

### Install Certbot
```bash
sudo apt install -y certbot python3-certbot-nginx
```

### Obtain certificate
```bash
sudo certbot --nginx -d builder.yourdomain.com
```

Certbot will automatically:
- Obtain the SSL certificate
- Configure NGINX with HTTPS
- Set up automatic renewal

### Verify auto-renewal
```bash
sudo certbot renew --dry-run
```

---

## Step 7: Firewall Configuration

### Allow HTTP, HTTPS, and SSH
```bash
sudo ufw allow 22/tcp   # SSH
sudo ufw allow 80/tcp   # HTTP
sudo ufw allow 443/tcp  # HTTPS
sudo ufw enable
```

**Important:** VPS Builder should only listen on `127.0.0.1:8765` (localhost). NGINX handles external access.

---

## Step 8: Verify Installation

### Check service is running
```bash
sudo systemctl status vpsbuilder
```

### Check NGINX is serving
```bash
curl http://127.0.0.1:8765
```

### Access via browser
Navigate to `https://builder.yourdomain.com`

You should see the VPS Builder dashboard.

---

## Maintenance

### View logs
```bash
sudo journalctl -u vpsbuilder -f          # Follow service logs
sudo tail -f /var/log/nginx/access.log    # NGINX access logs
sudo tail -f /var/log/nginx/error.log     # NGINX error logs
```

### Restart service
```bash
sudo systemctl restart vpsbuilder
```

### Update application
```bash
cd /opt/vpsbuilder
sudo -u vpsbuilder git pull
sudo -u vpsbuilder /opt/vpsbuilder/venv/bin/pip install -r backend/requirements.txt
sudo systemctl restart vpsbuilder
```

### Backup data
```bash
# Backup projects
sudo tar -czf vpsbuilder-backup-$(date +%Y%m%d).tar.gz /opt/vpsbuilder/data

# Restore from backup
sudo tar -xzf vpsbuilder-backup-YYYYMMDD.tar.gz -C /
```

---

## Security Best Practices

1. **Enable Authentication:**
   - Always set a strong `VPSBUILDER_TOKEN` in production
   - Share the token securely with authorized users

2. **Use HTTPS:**
   - Never expose the application over plain HTTP in production
   - Let's Encrypt SSL certificates are free and auto-renew

3. **Restrict Access:**
   - Use IP whitelisting in NGINX if possible
   - Consider adding HTTP basic auth for additional security
   - Use a VPN for remote access to sensitive instances

4. **Regular Updates:**
   - Keep the system updated: `sudo apt update && sudo apt upgrade`
   - Update Python dependencies periodically
   - Monitor security advisories for FastAPI and dependencies

5. **File Permissions:**
   - Keep `/opt/vpsbuilder/.env` readable only by the service user
   - Ensure project data directories have appropriate permissions
   - Review deployed site permissions regularly

6. **Monitoring:**
   - Set up log rotation to prevent disk filling
   - Monitor system resources (CPU, RAM, disk)
   - Consider setting up alerts for service failures

---

## Troubleshooting

### Service won't start
```bash
# Check logs for errors
sudo journalctl -u vpsbuilder -n 50

# Verify Python dependencies
sudo -u vpsbuilder /opt/vpsbuilder/venv/bin/pip list

# Test manually
cd /opt/vpsbuilder/backend
sudo -u vpsbuilder /opt/vpsbuilder/venv/bin/python main.py
```

### NGINX 502 Bad Gateway
```bash
# Ensure service is running
sudo systemctl status vpsbuilder

# Check if port is listening
sudo netstat -tlnp | grep 8765

# Verify NGINX proxy settings
sudo nginx -t
```

### Builds failing
```bash
# Ensure build tools are installed (npm, node, etc.)
which npm node

# Check build user has proper PATH
sudo -u vpsbuilder env | grep PATH

# Verify file permissions in project directory
ls -la /opt/vpsbuilder/data/projects/
```

### Deploy directory permission denied
```bash
# Fix permissions on live directory
sudo chown -R vpsbuilder:www-data /var/www/live
sudo chmod -R 775 /var/www/live
```

---

## Additional Configuration

### Multiple AI Providers

You can switch between AI providers without restarting:

```bash
# Use stub (no AI)
AI_PROVIDER=stub

# Use OpenAI
AI_PROVIDER=openai
OPENAI_API_KEY=sk-...

# Use local Ollama
AI_PROVIDER=ollama
# Make sure Ollama is running: systemctl status ollama
```

### Custom Build Tools

If your projects need specific build tools (Node.js, Go, etc.):

```bash
# Install Node.js
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs

# Install Go
wget https://go.dev/dl/go1.21.linux-amd64.tar.gz
sudo tar -C /usr/local -xzf go1.21.linux-amd64.tar.gz
echo 'export PATH=$PATH:/usr/local/go/bin' | sudo tee -a /etc/profile

# The build service will inherit the system PATH
```

---

**Questions or issues?** Open an issue on GitHub or check the main README.md
