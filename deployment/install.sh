#!/bin/bash
# VPS Builder Quick Installation Script
# This script automates the basic setup of VPS Builder

set -e  # Exit on any error

echo "========================================="
echo "  VPS Builder Installation Script"
echo "========================================="
echo ""

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   echo "❌ This script should NOT be run as root"
   echo "Please run as a regular user with sudo privileges"
   exit 1
fi

# Variables
INSTALL_DIR="/opt/vpsbuilder"
DATA_DIR="/opt/vpsbuilder/data"
LIVE_DIR="/var/www/live"
SERVICE_USER="vpsbuilder"

echo "Installation Configuration:"
echo "  Install directory: $INSTALL_DIR"
echo "  Data directory: $DATA_DIR"
echo "  Live directory: $LIVE_DIR"
echo "  Service user: $SERVICE_USER"
echo ""
read -p "Continue with installation? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    exit 1
fi

# Update system
echo ""
echo "📦 Updating system packages..."
sudo apt update

# Install dependencies
echo ""
echo "📦 Installing required packages..."
sudo apt install -y python3 python3-pip python3-venv git

# Create service user
echo ""
echo "👤 Creating service user..."
if id "$SERVICE_USER" &>/dev/null; then
    echo "User $SERVICE_USER already exists"
else
    sudo useradd -r -s /bin/bash -d $INSTALL_DIR $SERVICE_USER
    echo "Created user $SERVICE_USER"
fi

# Create directories
echo ""
echo "📁 Creating application directories..."
sudo mkdir -p $INSTALL_DIR
sudo mkdir -p $DATA_DIR/projects
sudo mkdir -p $LIVE_DIR

# Clone repository
echo ""
echo "📥 Cloning VPS Builder repository..."
if [ -d "$INSTALL_DIR/.git" ]; then
    echo "Repository already exists, pulling latest changes..."
    cd $INSTALL_DIR
    # Note: Using sudo because $INSTALL_DIR is owned by root initially
    # Ownership is corrected in the next step
    sudo git pull
else
    # Note: Using sudo to write to /opt/vpsbuilder (system directory)
    # Ownership is corrected in the next step
    sudo git clone https://github.com/Cbetts1/Let-s-.git .
fi

# Set ownership (this corrects the ownership from sudo git operations above)
echo ""
echo "🔒 Setting file permissions..."
sudo chown -R $SERVICE_USER:$SERVICE_USER $INSTALL_DIR
sudo chown -R $SERVICE_USER:$SERVICE_USER $DATA_DIR
sudo chown -R $SERVICE_USER:www-data $LIVE_DIR
sudo chmod -R 775 $LIVE_DIR

# Create virtual environment
echo ""
echo "🐍 Creating Python virtual environment..."
sudo -u $SERVICE_USER python3 -m venv $INSTALL_DIR/venv

# Install Python dependencies
echo ""
echo "📦 Installing Python packages..."
sudo -u $SERVICE_USER $INSTALL_DIR/venv/bin/pip install --upgrade pip
sudo -u $SERVICE_USER $INSTALL_DIR/venv/bin/pip install -r $INSTALL_DIR/backend/requirements.txt

# Create configuration file
echo ""
echo "⚙️  Creating configuration file..."
if [ ! -f "$INSTALL_DIR/.env" ]; then
    sudo cp $INSTALL_DIR/.env.example $INSTALL_DIR/.env
    
    # Generate random token
    TOKEN=$(openssl rand -hex 32)
    sudo sed -i "s/^VPSBUILDER_TOKEN=.*/VPSBUILDER_TOKEN=$TOKEN/" $INSTALL_DIR/.env
    
    sudo chown $SERVICE_USER:$SERVICE_USER $INSTALL_DIR/.env
    sudo chmod 600 $INSTALL_DIR/.env
    
    echo "✅ Configuration file created at $INSTALL_DIR/.env"
    echo "🔑 Generated API token: $TOKEN"
    echo "   (Save this token - you'll need it to authenticate)"
else
    echo "Configuration file already exists, skipping..."
fi

# Install systemd service
echo ""
echo "🔧 Installing systemd service..."
sudo cp $INSTALL_DIR/deployment/vpsbuilder.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable vpsbuilder

# Start service
echo ""
echo "🚀 Starting VPS Builder service..."
sudo systemctl start vpsbuilder

# Check status
sleep 2
if sudo systemctl is-active --quiet vpsbuilder; then
    echo "✅ Service started successfully!"
else
    echo "❌ Service failed to start. Check logs with:"
    echo "   sudo journalctl -u vpsbuilder -n 50"
    exit 1
fi

# Summary
echo ""
echo "========================================="
echo "  Installation Complete! 🎉"
echo "========================================="
echo ""
echo "VPS Builder is now running on http://127.0.0.1:8765"
echo ""
echo "Next steps:"
echo "1. Configure NGINX reverse proxy (see deployment/nginx.conf)"
echo "2. Setup SSL with Let's Encrypt"
echo "3. Configure your AI provider in $INSTALL_DIR/.env"
echo ""
echo "Useful commands:"
echo "  sudo systemctl status vpsbuilder   - Check service status"
echo "  sudo systemctl restart vpsbuilder  - Restart service"
echo "  sudo journalctl -u vpsbuilder -f   - View live logs"
echo ""
echo "Documentation:"
echo "  README: $INSTALL_DIR/README.md"
echo "  Deployment guide: $INSTALL_DIR/deployment/DEPLOYMENT.md"
echo ""
