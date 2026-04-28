# VPS Builder 🚀

**VPS Builder** is a modern web-based platform for building and deploying web projects directly on your VPS. It features:

- 📁 **File Management** – Create, edit, and organize project files through a Monaco-based code editor
- 🤖 **AI Assistant** – Get coding help with an integrated AI chat that can modify files and run builds
- 🔨 **Build System** – Run custom build commands and track build history
- 🚀 **One-Click Deploy** – Deploy successful builds to your live directory automatically
- 🎨 **Dark Theme UI** – Clean, modern interface optimized for development

---

## 📋 Features

### Project Management
- Create and manage multiple projects in isolated workspaces
- Configure custom build commands and output directories per project
- Track project metadata (creation date, last updated, etc.)

### Code Editor
- Full-featured Monaco editor (VS Code's editor) with:
  - Syntax highlighting for 20+ languages
  - Auto-completion and IntelliSense
  - Dark theme optimized for long coding sessions
  - Keyboard shortcuts (Ctrl/Cmd+S to save)

### AI-Powered Assistant
- Chat-based interface for coding assistance
- Context-aware help using selected files
- Can automatically write, modify, or delete files
- Trigger builds and deployments through natural language

### Build & Deploy Pipeline
- Run custom shell commands to build projects
- Track build history with detailed logs
- One-click deployment to live directories
- Color-coded build status (success/failure)

---

## 🛠️ Tech Stack

**Backend:**
- FastAPI (Python 3.10+)
- Pydantic for data validation
- httpx for AI provider integration
- Supports OpenAI, Ollama, or stub AI modes

**Frontend:**
- Pure JavaScript (no framework overhead)
- Monaco Editor for code editing
- Marked.js for markdown rendering
- Responsive CSS Grid layout

---

## 📦 Installation

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)
- A modern web browser

### 1. Clone the Repository
```bash
git clone https://github.com/Cbetts1/Let-s-.git
cd Let-s-.git
```

### 2. Install Backend Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a `.env` file in the `backend` directory or set environment variables:

```bash
# Directory Configuration
export VPSBUILDER_BASE="/opt/vpsbuilder"           # Base installation directory
export VPSBUILDER_DATA="/opt/vpsbuilder/data"      # Project data storage
export VPSBUILDER_LIVE="/var/www/live"             # Deploy destination

# Server Configuration
export VPSBUILDER_HOST="127.0.0.1"                 # Listen address
export VPSBUILDER_PORT="8765"                       # Listen port

# AI Provider (choose one: stub, openai, ollama)
export AI_PROVIDER="stub"                           # Start with stub (no AI)

# OpenAI Configuration (if using openai)
export OPENAI_API_KEY="sk-..."                      # Your OpenAI API key
export OPENAI_MODEL="gpt-4o-mini"                   # Model to use
export OPENAI_BASE_URL="https://api.openai.com/v1" # API endpoint

# Ollama Configuration (if using ollama)
export OLLAMA_BASE_URL="http://127.0.0.1:11434"    # Ollama server
export OLLAMA_MODEL="llama3"                        # Model name

# Security (optional)
export VPSBUILDER_TOKEN=""                          # API bearer token (empty = disabled)
```

### 4. Create Required Directories
```bash
sudo mkdir -p /opt/vpsbuilder/data/projects
sudo mkdir -p /var/www/live
sudo chown -R $USER:$USER /opt/vpsbuilder /var/www/live
```

### 5. Start the Server
```bash
cd backend
python main.py
```

The application will be available at `http://127.0.0.1:8765`

---

## 🚀 Production Deployment

### Using systemd (Recommended)

1. Copy the service file:
```bash
sudo cp deployment/vpsbuilder.service /etc/systemd/system/
```

2. Edit the service file to match your setup:
```bash
sudo nano /etc/systemd/system/vpsbuilder.service
```

3. Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable vpsbuilder
sudo systemctl start vpsbuilder
sudo systemctl status vpsbuilder
```

### NGINX Reverse Proxy

Example NGINX configuration:

```nginx
server {
    listen 80;
    server_name builder.yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8765;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## 🔒 Security Considerations

1. **Enable Authentication:** Set `VPSBUILDER_TOKEN` to a strong random value
2. **Use HTTPS:** Always use SSL/TLS in production (via NGINX + Let's Encrypt)
3. **Restrict Access:** Use firewall rules or NGINX auth to limit who can access
4. **File Permissions:** Ensure proper ownership of data and live directories
5. **Network Isolation:** Run on localhost and use NGINX as gateway

---

## 🤖 AI Provider Setup

### Stub Mode (Default)
No configuration needed. Returns canned responses for testing.

### OpenAI Mode
1. Get an API key from https://platform.openai.com/
2. Set `AI_PROVIDER=openai` and `OPENAI_API_KEY=sk-...`
3. Optionally change the model with `OPENAI_MODEL=gpt-4`

### Ollama Mode (Local AI)
1. Install Ollama from https://ollama.ai/
2. Pull a model: `ollama pull llama3`
3. Set `AI_PROVIDER=ollama` and `OLLAMA_MODEL=llama3`

### Custom OpenAI-Compatible API
Many services offer OpenAI-compatible APIs (LM Studio, Together AI, etc.):
1. Set `AI_PROVIDER=openai`
2. Set `OPENAI_BASE_URL` to your endpoint
3. Set `OPENAI_API_KEY` if required

---

## 📚 Usage Guide

### Creating a Project
1. Click **"+ New Project"** in the dashboard
2. Enter a project name (alphanumeric, dashes, underscores)
3. Optionally set a description, build command, and output directory
4. Click **"Create"**

### Editing Files
1. Click on a file in the tree to open it
2. Make your changes in the Monaco editor
3. Press **Ctrl+S** (or Cmd+S) or click **"💾 Save"**

### Using the AI Assistant
1. Click **"+ Add file"** to add the current file to context
2. Type your question or request in the chat input
3. Press **Enter** or click **"Send"**
4. The AI can write/modify files automatically

### Building & Deploying
1. Set your build command in **Project Settings** (⚙)
2. Click **"🔨 Build"** to run the build
3. Check the build log for errors
4. Click **"🚀 Deploy"** to copy files to the live directory

---

## 🛠️ Development

### Project Structure
```
.
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Configuration management
│   ├── models.py            # Pydantic models
│   ├── requirements.txt     # Python dependencies
│   ├── routers/             # API route handlers
│   │   ├── projects.py      # Project CRUD
│   │   ├── files.py         # File operations
│   │   ├── ai.py            # AI chat endpoint
│   │   └── builds.py        # Build & deploy
│   └── services/            # Business logic
│       ├── project_service.py
│       ├── file_service.py
│       ├── ai_service.py
│       └── build_service.py
└── frontend/
    ├── index.html           # Main HTML shell
    ├── css/
    │   └── app.css          # Dark theme styles
    └── js/
        ├── api.js           # API client wrapper
        ├── app.js           # Main app controller
        ├── projects.js      # Dashboard & project workspace
        ├── editor.js        # Monaco editor wrapper
        ├── chat.js          # AI chat panel
        └── builds.js        # Build & deploy logic
```

### API Endpoints

**Projects:**
- `GET /api/projects` – List all projects
- `POST /api/projects` – Create project
- `GET /api/projects/{id}` – Get project metadata
- `PATCH /api/projects/{id}` – Update project
- `DELETE /api/projects/{id}` – Delete project

**Files:**
- `GET /api/projects/{id}/files` – Get file tree
- `GET /api/projects/{id}/files/{path}` – Read file
- `PUT /api/projects/{id}/files/{path}` – Write file
- `DELETE /api/projects/{id}/files/{path}` – Delete file
- `POST /api/projects/{id}/mkdir/{path}` – Create folder

**AI:**
- `POST /api/projects/{id}/chat` – Chat with AI assistant

**Builds:**
- `GET /api/projects/{id}/builds` – List builds
- `GET /api/projects/{id}/builds/{build_id}` – Get build details
- `POST /api/projects/{id}/build` – Trigger build
- `POST /api/projects/{id}/deploy/{build_id}` – Deploy build

---

## 🐛 Troubleshooting

### "Module not found" errors
Make sure all Python dependencies are installed:
```bash
pip install -r requirements.txt
```

### Port already in use
Change the port in config.py or set `VPSBUILDER_PORT` env var

### Build command not found
Ensure the required build tools (npm, node, etc.) are installed and in PATH

### AI not responding
- Check that `AI_PROVIDER` is set correctly
- Verify API keys/endpoints are configured
- Check server logs for error messages

### Files not deploying
- Verify the output directory exists after build
- Check permissions on `VPSBUILDER_LIVE` directory
- Review build logs for errors

---

## 📄 License

MIT License - feel free to use this project however you like!

---

## 🙏 Acknowledgments

- **Monaco Editor** – The code editor that powers VS Code
- **FastAPI** – Modern, fast web framework for Python
- **Marked.js** – Markdown parser for AI responses

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

**Built with ❤️ for developers who want full control over their VPS**