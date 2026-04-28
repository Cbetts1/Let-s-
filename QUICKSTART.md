# VPS Builder - Quick Start Guide

Get VPS Builder running in 5 minutes!

## Prerequisites

- Linux VPS (Ubuntu/Debian recommended)
- Python 3.10+
- Basic terminal knowledge

---

## Option 1: Automated Installation (Recommended)

Run the automated installer:

```bash
# Download and run the installer
curl -fsSL https://raw.githubusercontent.com/Cbetts1/Let-s-.git/main/deployment/install.sh | bash
```

Or clone and run manually:

```bash
# Clone the repository
git clone https://github.com/Cbetts1/Let-s-.git
cd Let-s-.git

# Run installer
sudo bash deployment/install.sh
```

The installer will:
- Install dependencies (Python, git, etc.)
- Create required directories
- Set up Python virtual environment
- Generate API token
- Install and start systemd service

After installation, VPS Builder runs on `http://127.0.0.1:8765`

---

## Option 2: Manual Installation

### 1. Install Python and Git

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv git
```

### 2. Clone Repository

```bash
git clone https://github.com/Cbetts1/Let-s-.git
cd Let-s-
```

### 3. Install Backend Dependencies

```bash
cd backend
pip3 install -r requirements.txt
```

### 4. Create Data Directories

```bash
mkdir -p /tmp/vpsbuilder/data/projects
mkdir -p /tmp/vpsbuilder/live
```

### 5. Configure Environment

```bash
# Copy example config
cp .env.example .env

# Edit configuration
nano .env
```

Minimal configuration:
```bash
VPSBUILDER_BASE=/tmp/vpsbuilder
VPSBUILDER_DATA=/tmp/vpsbuilder/data
VPSBUILDER_LIVE=/tmp/vpsbuilder/live
VPSBUILDER_HOST=127.0.0.1
VPSBUILDER_PORT=8765
AI_PROVIDER=stub
```

### 6. Start the Server

```bash
cd backend
python3 main.py
```

Open your browser to `http://127.0.0.1:8765` 🎉

---

## First Steps

### 1. Create Your First Project

1. Click **"+ New Project"**
2. Enter project name (e.g., `my-website`)
3. Add description (optional)
4. Set build command (e.g., `npm run build` or leave empty)
5. Click **"Create"**

### 2. Add Files

Click the **📄+** button to create files:
- `index.html` - Your main HTML file
- `style.css` - Stylesheet
- `script.js` - JavaScript code

Or create folders with **📁+** button.

### 3. Edit Code

- Click any file in the tree to open it
- Edit in the Monaco editor
- Press **Ctrl+S** (or Cmd+S) to save

### 4. Try the AI Assistant (Optional)

1. Click **"+ Add file"** to add current file to context
2. Type a request like: "Add a header to this HTML file"
3. Press **Enter** or click **"Send"**

*Note: AI requires configuration - see [AI Setup](#ai-setup) below*

### 5. Build and Deploy

If you have a build command:
1. Click **🔨 Build** to run it
2. Check the build log
3. Click **🚀 Deploy** to copy to live directory

---

## AI Setup

VPS Builder supports multiple AI providers:

### Stub Mode (Default)
No setup needed - returns test responses

### OpenAI / ChatGPT

1. Get API key from https://platform.openai.com/
2. Edit `.env`:
   ```bash
   AI_PROVIDER=openai
   OPENAI_API_KEY=sk-your-key-here
   OPENAI_MODEL=gpt-4o-mini
   ```
3. Restart the server

### Ollama (Local AI)

1. Install Ollama: https://ollama.ai/
2. Pull a model:
   ```bash
   ollama pull llama3
   ```
3. Edit `.env`:
   ```bash
   AI_PROVIDER=ollama
   OLLAMA_MODEL=llama3
   ```
4. Restart the server

---

## Production Setup

For production use:

### 1. Install as System Service

```bash
sudo cp deployment/vpsbuilder.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable vpsbuilder
sudo systemctl start vpsbuilder
```

### 2. Setup NGINX Reverse Proxy

```bash
sudo apt install nginx
sudo cp deployment/nginx.conf /etc/nginx/sites-available/vpsbuilder
sudo ln -s /etc/nginx/sites-available/vpsbuilder /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 3. Get SSL Certificate

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d builder.yourdomain.com
```

See [DEPLOYMENT.md](deployment/DEPLOYMENT.md) for complete production guide.

---

## Troubleshooting

### "Module not found" error
```bash
pip3 install -r backend/requirements.txt
```

### Port already in use
Change port in `.env`:
```bash
VPSBUILDER_PORT=8766
```

### Can't save files
Check directory permissions:
```bash
chmod -R 755 /tmp/vpsbuilder/data
```

### AI not working
1. Verify `AI_PROVIDER` is set correctly
2. Check API key is valid
3. Look for errors in console/logs

---

## Keyboard Shortcuts

- **Ctrl+S / Cmd+S** - Save current file
- **Ctrl+/** - Toggle comment (in editor)
- **Ctrl+F / Cmd+F** - Find in file
- **Enter** (in chat) - Send message

---

## Next Steps

- Read the [full README](README.md) for detailed documentation
- Check [CONTRIBUTING.md](CONTRIBUTING.md) to contribute
- See [deployment/DEPLOYMENT.md](deployment/DEPLOYMENT.md) for production setup
- Explore the API at `http://localhost:8765/api/docs`

---

## Getting Help

- 📖 [Full Documentation](README.md)
- 🚀 [Deployment Guide](deployment/DEPLOYMENT.md)
- 🐛 [Report Issues](https://github.com/Cbetts1/Let-s-/issues)
- 💬 [Discussions](https://github.com/Cbetts1/Let-s-/discussions)

---

**Happy Building! 🎉**
