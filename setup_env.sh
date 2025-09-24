#!/bin/bash

# Car Finder Agent Network - Environment Setup Script

echo "🚗 Car Finder Agent Network - Environment Setup"
echo "================================================"
echo

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "❌ Python not found. Please install Python first."
        exit 1
    else
        PYTHON_CMD="python"
    fi
else
    PYTHON_CMD="python3"
fi

echo "✅ Python found. Running setup script..."
echo

# Make the script executable and run it
chmod +x setup_env.py
$PYTHON_CMD setup_env.py

echo
echo "Setup complete!"
