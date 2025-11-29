#!/bin/bash
# Quick installer script for Arch Package Installer GUI

echo "=================================="
echo " Arch Package Installer - Setup"
echo "=================================="

# Check if running on Arch-based system
if ! command -v pacman &> /dev/null; then
    echo "❌ This script is designed for Arch Linux."
    echo "   pacman package manager not found."
    exit 1
fi

echo ""
echo "Installing dependencies..."

# Install Python and PyQt5
sudo pacman -S --needed --noconfirm python python-pyqt5

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Dependencies installed successfully!"
    echo ""
    echo "Starting the Package Installer GUI..."
    echo ""
    
    # Make the main script executable
    chmod +x arch_package_installer.py
    
    # Run the GUI
    python arch_package_installer.py
else
    echo ""
    echo "⚠️ Failed to install PyQt5, trying with Tkinter..."
    sudo pacman -S --needed --noconfirm python tk
    
    chmod +x arch_package_installer.py
    python arch_package_installer.py
fi
