# Changelog

All notable changes to VPS Builder will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-12-XX

### Initial Release 🎉

The first complete version of VPS Builder - a web-based platform for building and deploying projects on your VPS.

### Added

#### Core Features
- **Project Management**
  - Create, read, update, and delete projects
  - Project metadata tracking (name, description, build command, output directory)
  - Isolated project workspaces with file trees

- **File Management**
  - Full file tree navigation
  - Create, edit, and delete files and folders
  - Monaco code editor with syntax highlighting for 20+ languages
  - Auto-save with Ctrl/Cmd+S
  - Path traversal protection for security

- **AI Assistant**
  - Pluggable AI backend supporting:
    - Stub mode (testing)
    - OpenAI / ChatGPT
    - Ollama (local AI)
    - Any OpenAI-compatible API
  - Context-aware code assistance
  - Automatic file modifications based on AI suggestions
  - Markdown rendering for AI responses

- **Build System**
  - Custom build command execution per project
  - Build history tracking
  - Detailed build logs with syntax highlighting
  - Build status monitoring (running, success, failed)
  - 300-second timeout for long builds

- **Deployment**
  - One-click deployment to live directory
  - Automatic file copying from build output
  - Deploy validation (only successful builds)
  - Deployment logging

#### User Interface
- Modern dark theme optimized for developers
- Responsive layout with sidebar, editor, and chat panel
- Toast notifications for user feedback
- Modal dialogs for project/file creation and settings
- Monaco editor integration with VS Code features
- File tree with expand/collapse functionality
- Collapsible chat panel

#### Backend (FastAPI)
- RESTful API design
- Pydantic models for request/response validation
- CORS middleware for local development
- Optional bearer token authentication
- Organized router and service architecture
- Comprehensive error handling
- File operation safety with path validation

#### Frontend (Vanilla JavaScript)
- No framework dependencies - pure JavaScript
- Modular architecture (api, app, projects, editor, chat, builds)
- Monaco Editor for professional code editing
- Marked.js for markdown rendering
- Clean separation of concerns

#### Deployment & Operations
- systemd service file for production
- NGINX configuration example with SSL support
- Automated installation script
- Comprehensive deployment documentation
- Environment variable configuration
- Directory structure for data isolation

#### Documentation
- Comprehensive README with feature overview
- Quick start guide for rapid setup
- Detailed deployment guide with security best practices
- Contributing guidelines for open source contributors
- Example configuration file with comments
- MIT License

#### Security Features
- Path traversal protection on file operations
- Optional API token authentication
- NGINX reverse proxy support
- CORS configuration
- Secure file permissions guidance
- Security hardening in systemd service

### Technical Stack
- **Backend**: FastAPI, Python 3.10+, Pydantic, httpx
- **Frontend**: Monaco Editor, Marked.js, vanilla JavaScript
- **AI**: OpenAI API, Ollama support
- **Deployment**: systemd, NGINX, Let's Encrypt

### Known Limitations
- Single-user application (no multi-user auth)
- No real-time collaboration
- No Git integration
- No built-in file search
- AI responses limited by provider quotas
- Build commands run with server user permissions

### Credits
- Monaco Editor by Microsoft
- FastAPI by Sebastián Ramírez
- Marked.js by Christopher Jeffrey
- All contributors and testers

---

## [Unreleased]

Features and improvements in development:

- Multi-user support with authentication
- Git integration for version control
- Project templates (React, Vue, static sites)
- File search across projects
- Terminal access within projects
- Real-time build status updates
- Project sharing and collaboration
- Activity logs and audit trail
- Mobile-responsive improvements
- Dark/light theme toggle
- Additional keyboard shortcuts

---

**Note**: This is the initial release. Future versions will follow semantic versioning.
