#!/bin/sh
set -eu
docker build -t digitvision:sem2 .
id=$(docker run -d -p 127.0.0.1:8004:8000 digitvision:sem2)
trap 'docker rm -f "$id" >/dev/null' EXIT
result=$(python comprobar.py 8004)
printf '%s\n' "$result" | tee evidencias/docker.json
docker inspect --format '{{.Image}}' "$id" > evidencias/imagen.txt
