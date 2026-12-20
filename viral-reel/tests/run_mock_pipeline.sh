#!/usr/bin/env bash
# Runs the WHOLE local pipeline against the fake Ollama server (tests/mock_ollama.py): no GPU/model needed.
# usage: tests/run_mock_pipeline.sh "topic" [facts]   (env: MOCK_FLAKY=1 to inject model failures, REVISION_ROUNDS, PREVIEW_FRAMES, NO_PREVIEW=1)
set -euo pipefail
cd "$(dirname "$0")/.."
export OLLAMA_HOST="http://127.0.0.1:${MOCK_PORT:-11500}"
python3 tests/mock_ollama.py & MOCK=$!
trap 'kill $MOCK 2>/dev/null || true' EXIT
sleep 1.5
python3 gen.py "$1" ${2:+--facts "$2"} "${@:3}"
