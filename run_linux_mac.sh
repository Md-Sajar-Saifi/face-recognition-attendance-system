#!/usr/bin/env bash
set -e

echo "============================================================"
echo "  Face Recognition Attendance System - Auto Setup & Runner  "
echo "============================================================"
echo ""

cd "$(dirname "$0")"

# 1. Check and install Python 3 if missing
if ! command -v python3 >/dev/null 2>&1; then
    echo "[INFO] Python 3 not found. Attempting automatic installation..."
    if command -v apt-get >/dev/null 2>&1; then
        sudo apt-get update
        sudo apt-get install -y python3 python3-pip python3-venv
    elif command -v brew >/dev/null 2>&1; then
        brew install python
    else
        echo "[ERROR] Please install Python 3 from https://www.python.org/downloads/ and re-run this script."
        exit 1
    fi
fi

echo "[OK] Python 3 detected: $(python3 --version)"

# 2. Create virtual environment if it does not exist
if [ ! -d "venv" ]; then
    echo "[INFO] Creating virtual environment..."
    if ! python3 -m venv venv; then
        if command -v apt-get >/dev/null 2>&1; then
            echo "[INFO] Installing python3-venv package..."
            sudo apt-get update
            sudo apt-get install -y python3-venv python3-pip
            rm -rf venv
            python3 -m venv venv
        else
            echo "[ERROR] Failed to create virtual environment."
            exit 1
        fi
    fi
fi

# 3. Activate virtual environment & install dependencies
source venv/bin/activate
echo "[INFO] Installing / verifying required Python libraries..."
pip install --upgrade pip --quiet
pip install -r requirements.txt

echo ""
echo "[OK] Setup complete! Launching application at http://127.0.0.1:5000 ..."
echo "(Keep this terminal open while using the application. Press Ctrl+C to stop.)"
echo ""

# 4. Open browser after 3 seconds in background
(
    sleep 3
    if command -v xdg-open >/dev/null 2>&1; then
        xdg-open "http://127.0.0.1:5000" >/dev/null 2>&1 || true
    elif command -v open >/dev/null 2>&1; then
        open "http://127.0.0.1:5000" >/dev/null 2>&1 || true
    fi
) &

# 5. Start Flask server
python app.py
