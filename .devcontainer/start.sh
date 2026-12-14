#!/usr/bin/env bash
# Runs every time the codespace starts: Ollama, then the web app on port 8501.
cd "$(dirname "$0")/.."
pgrep -x ollama >/dev/null || (setsid nohup ollama serve > /tmp/ollama.log 2>&1 &)
for i in $(seq 1 30); do curl -s localhost:11434/api/tags >/dev/null && break; sleep 1; done
pkill -f "streamlit run" 2>/dev/null
# XSRF/CORS off: the Codespaces proxy otherwise blocks PDF uploads.
setsid nohup python -m streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0 \
  --server.headless true --server.enableCORS false --server.enableXsrfProtection false \
  --browser.gatherUsageStats false > /tmp/streamlit.log 2>&1 &
echo "Web app starting on port 8501 (see the Ports tab)."
