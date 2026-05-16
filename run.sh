#!/bin/bash

# --- Video Summarizer Execution Script (Simplified) ---

# 1. Check and activate the virtual environment
if [ ! -d "venv" ]; then
    echo "⚠️ Virtual environment 'venv' not found."
    echo "Please create it first: python3 -m venv venv"
    exit 1
fi

echo "💻 Activating virtual environment..."
source venv/bin/activate

# 2. Execute the Python script, which now handles the input prompt
echo "🚀 Starting video summary process..."
python video_summary.py

# 3. Deactivate the virtual environment
echo "✅ Process finished. Deactivating environment."
deactivate