#!/bin/bash
# Breast Cancer Genetic Risk Analyzer - Linux Installer

set -e

echo "=========================================="
echo "Breast Cancer Genetic Risk Analyzer"
echo "Installation Script"
echo "=========================================="
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "Please run this script as root or with sudo:"
    echo "  sudo ./install_linux.sh"
    exit 1
fi

# Check if executable exists
EXECUTABLE="dist/breast-cancer-risk-analyzer"
if [ ! -f "$EXECUTABLE" ]; then
    echo "Error: Executable not found at $EXECUTABLE"
    echo "Please build the application first."
    exit 1
fi

echo "Installing to /usr/local/bin..."
cp -v "$EXECUTABLE" /usr/local/bin/
chmod 755 /usr/local/bin/breast-cancer-risk-analyzer

echo ""
echo "✅ Installation complete!"
echo ""
echo "You can now run the application by typing:"
echo "  breast-cancer-risk-analyzer"
echo ""
echo "Or from the terminal:"
echo "  breast-cancer-risk-analyzer &"
echo ""
