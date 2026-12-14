#!/usr/bin/env bash
# Runs when the codespace starts or is opened: Ollama, then the web app on port 8501.
cd "$(dirname "$0")/.."
pgrep -x ollama >/dev/null || (ollama serve > /tmp/ollama.log 2>&1 &)
for i in $(seq 1 30); do curl -s localhost:11434/api/tags >/dev/null && break; sleep 1; done
if curl -s localhost:8501/_stcore/health | grep -q ok; then
  echo "Web app already running on port 8501."; exit 0
fi
# XSRF/CORS off: the Codespaces proxy otherwise blocks PDF uploads.
(nohup python3 -m streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0 \
  --server.headless true --server.enableCORS false --server.enableXsrfProtection false \
  --browser.gatherUsageStats false > /tmp/streamlit.log 2>&1 &)
for i in $(seq 1 30); do curl -s localhost:8501/_stcore/health | grep -q ok && break; sleep 1; done
echo "Web app running on port 8501 (see the Ports tab)."
