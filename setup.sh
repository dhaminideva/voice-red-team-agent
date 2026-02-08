#!/bin/bash

# Voice Red Team Agent - Setup Script
# Automates installation of all dependencies

set -e  # Exit on error

echo "================================================"
echo "Voice Red Team Agent - Setup"
echo "================================================"
echo ""

# Check OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
    echo "✓ Detected Linux"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="mac"
    echo "✓ Detected macOS"
else
    echo "⚠️  Unsupported OS: $OSTYPE"
    echo "This script supports Linux and macOS"
    exit 1
fi

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.10+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✓ Found Python $PYTHON_VERSION"

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
echo ""
echo "📦 Upgrading pip..."
pip install --upgrade pip

# Install Python dependencies
echo ""
echo "📦 Installing Python packages..."
pip install -r requirements.txt

# Install system dependencies
echo ""
echo "📦 Installing system audio libraries..."

if [[ "$OS" == "linux" ]]; then
    echo "Running: sudo apt-get install portaudio19-dev python3-pyaudio ffmpeg"
    sudo apt-get update
    sudo apt-get install -y portaudio19-dev python3-pyaudio ffmpeg build-essential cmake
elif [[ "$OS" == "mac" ]]; then
    echo "Running: brew install portaudio ffmpeg"
    brew install portaudio ffmpeg
fi

# Setup Whisper.cpp
echo ""
echo "🎤 Setting up Whisper.cpp (Speech-to-Text)..."

if [ ! -d "whisper.cpp" ]; then
    echo "Cloning Whisper.cpp..."
    git clone https://github.com/ggerganov/whisper.cpp.git
    
    cd whisper.cpp
    echo "Building Whisper.cpp..."
    make
    
    echo "Downloading base model (155MB)..."
    bash ./models/download-ggml-model.sh base
    
    cd ..
else
    echo "✓ Whisper.cpp already exists"
fi

# Setup Piper TTS
echo ""
echo "🔊 Setting up Piper TTS (Text-to-Speech)..."

if [ ! -d "piper" ]; then
    mkdir -p piper
    cd piper
    
    echo "Downloading Piper..."
    if [[ "$OS" == "linux" ]]; then
        wget https://github.com/rhasspy/piper/releases/download/v1.2.0/piper_amd64.tar.gz
        tar -xzf piper_amd64.tar.gz
        rm piper_amd64.tar.gz
    elif [[ "$OS" == "mac" ]]; then
        wget https://github.com/rhasspy/piper/releases/download/v1.2.0/piper_macos_x64.tar.gz
        tar -xzf piper_macos_x64.tar.gz
        rm piper_macos_x64.tar.gz
    fi
    
    cd ..
else
    echo "✓ Piper already exists"
fi

# Download voice model
echo ""
echo "🗣️  Downloading voice model..."

mkdir -p models

if [ ! -f "models/en_US-lessac-medium.onnx" ]; then
    echo "Downloading en_US-lessac-medium voice (40MB)..."
    cd models
    wget https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx
    wget https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json
    cd ..
else
    echo "✓ Voice model already exists"
fi

# Create .gitignore
echo ""
echo "📝 Creating .gitignore..."
cat > .gitignore << 'EOF'
# Virtual environment
venv/
__pycache__/
*.pyc
*.pyo

# Models and binaries
whisper.cpp/
piper/
models/*.onnx
models/*.json

# Logs
logs/session_logs/*.json
logs/session_logs/*.txt

# Temporary files
/tmp/
*.wav
*.mp3
.DS_Store
EOF

# Setup complete
echo ""
echo "================================================"
echo "✅ Setup Complete!"
echo "================================================"
echo ""
echo "Next steps:"
echo "1. Activate virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Test the setup:"
echo "   python tests/test_target_agent.py  # Terminal 1"
echo "   python main.py --turns 3           # Terminal 2"
echo ""
echo "3. Read the guide:"
echo "   Open voice_red_team_agent_guide.md for full docs"
echo ""
echo "Happy hacking! 🔴"
