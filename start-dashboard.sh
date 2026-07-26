#!/bin/bash

# ============================================
# DevOps AI Coach - Proper Streamlit Launcher
# ============================================
# This ensures Streamlit runs with the correct Python environment

cd ~/devops-ai-coach-mac || exit 1

echo "🚀 Starting DevOps AI Coach Dashboard..."
echo "=========================================="
echo ""

# Activate virtual environment
if [ -d "central-server/venv" ]; then
    echo "✅ Activating virtual environment..."
    source central-server/venv/bin/activate
else
    echo "❌ Virtual environment not found at central-server/venv"
    exit 1
fi

# Verify we're using venv python
PYTHON_PATH=$(which python)
echo "🐍 Using Python: $PYTHON_PATH"
echo ""

# Check if streamlit is installed
if ! command -v streamlit &> /dev/null; then
    echo "❌ Streamlit not found in venv. Installing..."
    pip install streamlit
fi

# Kill any existing Streamlit processes
echo "🔄 Stopping any existing Streamlit processes..."
pkill -f "streamlit run" 2>/dev/null || true
sleep 2

# Start Streamlit with proper configuration
echo "🎯 Starting Streamlit on http://localhost:8501"
echo ""

streamlit run dashboard/app.py \
    --server.port 8501 \
    --server.address localhost \
    --browser.gatherUsageStats false \
    --server.headless true \
    2>&1 | tee streamlit.log

# Keep script running
wait
