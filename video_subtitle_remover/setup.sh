#!/bin/bash

# Setup script for Video Subtitle Remover
# This script helps install all dependencies and set up the environment

set -e

echo "🎬 Video Subtitle Remover - Setup Script"
echo "=========================================="
echo ""

# Check Python version
echo "📋 Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.10 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
REQUIRED_VERSION="3.10"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Python 3.10+ required, but found $PYTHON_VERSION"
    exit 1
fi

echo "✅ Python $PYTHON_VERSION detected"
echo ""

# Check FFmpeg
echo "📋 Checking FFmpeg..."
if ! command -v ffmpeg &> /dev/null; then
    echo "⚠️  FFmpeg is not installed."
    echo ""
    echo "To install FFmpeg:"
    echo "  Ubuntu/Debian: sudo apt-get install ffmpeg"
    echo "  macOS:         brew install ffmpeg"
    echo "  Windows:       Download from https://ffmpeg.org/download.html"
    echo ""
    read -p "Continue without FFmpeg? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    FFMPEG_VERSION=$(ffmpeg -version | head -n1)
    echo "✅ $FFMPEG_VERSION"
fi
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
if [ -d "venv" ]; then
    echo "⚠️  Virtual environment already exists"
    read -p "Remove and recreate? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf venv
        python3 -m venv venv
    fi
else
    python3 -m venv venv
fi
echo "✅ Virtual environment created"
echo ""

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip setuptools wheel
echo ""

# Install dependencies
echo "📦 Installing Python dependencies..."
echo "This may take a few minutes..."
pip install -r requirements.txt
echo "✅ Dependencies installed"
echo ""

# Download EasyOCR models (optional)
echo "📥 EasyOCR Model Setup"
echo "EasyOCR will download language models on first use."
read -p "Pre-download Italian and English models now? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Downloading models..."
    python3 -c "import easyocr; reader = easyocr.Reader(['it', 'en']); print('✅ Models downloaded')"
fi
echo ""

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p uploads outputs temp models
touch uploads/.gitkeep outputs/.gitkeep temp/.gitkeep models/.gitkeep
echo "✅ Directories created"
echo ""

# Test installation
echo "🧪 Testing installation..."
python3 -c "
import sys
try:
    import cv2
    import numpy
    import easyocr
    import streamlit
    print('✅ All core modules imported successfully')
except ImportError as e:
    print(f'❌ Import error: {e}')
    sys.exit(1)
"
echo ""

# Success message
echo "=========================================="
echo "✅ Setup completed successfully!"
echo ""
echo "🚀 To start using the application:"
echo ""
echo "   1. Activate the virtual environment:"
echo "      source venv/bin/activate"
echo ""
echo "   2. Run the web interface:"
echo "      streamlit run app.py"
echo ""
echo "   Or use the CLI:"
echo "      python cli.py --help"
echo ""
echo "📖 For more information, see README.md"
echo "=========================================="
