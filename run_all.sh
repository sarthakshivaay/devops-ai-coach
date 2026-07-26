#!/usr/bin/env bash
# DevOps AI Coach - start server + agent + dashboard

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

VENV="$PROJECT_ROOT/central-server/venv/bin/activate"

if [ ! -f "$VENV" ]; then
  echo "❌ venv not found at $VENV"
  echo "Create it, then install requirements:"
  echo "  cd central-server && python3 -m venv venv"
  echo "  source venv/bin/activate && pip install -r ../requirements.txt"
  exit 1
fi

echo "✅ Using venv: $VENV"

# Start central API server
echo "▶ Starting API server on :8000"
bash -c "source '$VENV' && cd '$PROJECT_ROOT/central-server' && python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload" &
SERVER_PID=$!

# Start agent (continuous mode)
echo "▶ Starting agent (continuous)"
bash -c "source '$VENV' && cd '$PROJECT_ROOT' && python agent/agent.py continuous" &
AGENT_PID=$!

# Start dashboard on :8501
echo "▶ Starting dashboard on :8501"
bash -c "source '$VENV' && cd '$PROJECT_ROOT' && streamlit run dashboard/app.py --server.port 8501 --server.address 0.0.0.0" &
DASH_PID=$!

echo ""
echo "✅ All services started:"
echo "  Server    PID: $SERVER_PID  → http://localhost:8000/docs"
echo "  Agent     PID: $AGENT_PID"
echo "  Dashboard PID: $DASH_PID    → http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop all."

trap "echo; echo '⏹ Stopping...'; kill $SERVER_PID $AGENT_PID $DASH_PID 2>/dev/null || true; exit 0" INT

while true; do sleep 5; done
