#!/bin/bash
set -euo pipefail
docker build -t digitvision:t3 .
id=$(docker run -d -p 127.0.0.1:8003:8000 digitvision:t3)
cleanup() {
    status=$?
    if [ "$status" -ne 0 ]; then
        docker logs --tail 80 "$id" >&2 || true
    fi
    docker stop "$id" >/dev/null || true
    exit "$status"
}
trap cleanup EXIT
echo "Esperando a que DigitVision responda en /health..."
python -m scripts.check docker http://127.0.0.1:8003
