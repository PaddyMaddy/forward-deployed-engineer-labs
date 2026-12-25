#!/usr/bin/env bash
# Build both versions, run the equivalence test, scan both jars and the image, build the image. Needs JDK 21, Maven,
# Python with httpx, Docker.
set -euo pipefail
cd "$(dirname "$0")"
mvn -B -q -f legacy/invoice-api/pom.xml -DskipTests package
mvn -B -q -f invoice-api/pom.xml verify
java -jar legacy/invoice-api/target/invoice-api-1.0.0.jar --server.port=8080 > legacy.out 2>&1 & L=$!
java -jar invoice-api/target/invoice-api-1.0.0.jar --server.port=8081 > new.out 2>&1 & N=$!
trap 'kill $L $N 2>/dev/null' EXIT
sleep 20
python equivalence_test.py http://127.0.0.1:8080 http://127.0.0.1:8081
mkdir -p scan/legacy scan/new
cp legacy/invoice-api/target/invoice-api-1.0.0.jar scan/legacy/ && cp invoice-api/target/invoice-api-1.0.0.jar scan/new/
# Git Bash on Windows: docker.exe needs drive paths (C:/...), and MSYS must not rewrite /scan or /root paths
HOSTDIR=$(pwd -W 2>/dev/null || pwd); CACHE=$(cd "$HOME" && (pwd -W 2>/dev/null || pwd))/.cache/trivy; mkdir -p "$HOME/.cache/trivy"
for v in legacy new; do
  MSYS_NO_PATHCONV=1 docker run --rm -v "$HOSTDIR/scan/$v:/scan" -v "$CACHE:/root/.cache/trivy" aquasec/trivy:0.76.2@sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb \
     rootfs --scanners vuln --severity HIGH,CRITICAL --format json --output /scan/report.json /scan
done
python scan_compare.py scan/legacy/report.json scan/new/report.json || true
docker build -t paddymaddy/invoice-api:2.0.0 invoice-api
