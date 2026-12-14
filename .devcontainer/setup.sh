#!/usr/bin/env bash
# One-time setup: Python packages, Ollama, the two models and the three small test PDFs.
set -e
cd "$(dirname "$0")/.."
pip install --quiet -r requirements.txt
sudo apt-get update -qq && sudo apt-get install -y -qq zstd >/dev/null
curl -fsSL https://ollama.com/install.sh | sh
(ollama serve > /tmp/ollama.log 2>&1 &) ; sleep 5
ollama pull llama3.2
ollama pull nomic-embed-text
curl -fsSL -o 1706.03762v7.pdf https://arxiv.org/pdf/1706.03762v7
curl -fsSL -o 2024ltr.pdf https://www.berkshirehathaway.com/letters/2024ltr.pdf
curl -fsSL -o NIST.AI.100-1.pdf https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf
echo "Setup done."
