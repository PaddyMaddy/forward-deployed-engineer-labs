#!/usr/bin/env bash
# Mini-lab: upgrade the legacy invoice API and prove nothing changed for its clients.
# Needs: JDK 21, Maven 3.9, git, Python 3.13 with httpx; Docker for the CVE scans (optional).
set -euo pipefail
cd "$(dirname "$0")"
rm -rf work && mkdir work && cp -r starter/invoice-api work/ && cd work/invoice-api
git init -q && git config user.name Paddy && git config user.email paddy@paddymaddy.com && git add -A && git -c user.name=Paddy -c user.email=paddy@paddymaddy.com commit -qm "legacy: Java 8, Spring Boot 2.7"
cd ../..
echo "== 1. golden master of the legacy API"
mvn -B -q -f work/invoice-api/pom.xml -DskipTests package && cp work/invoice-api/target/invoice-api-1.0.0.jar work/legacy.jar
java -jar work/legacy.jar --server.port=8080 > work/legacy.out 2>&1 & L=$!
sleep 20; python golden_http.py record http://127.0.0.1:8080; kill $L
echo "== 2. OpenRewrite"
(cd work/invoice-api && bash ../../rewrite.sh) || true
echo "== 3. agent fix + build"
python apply_agent_fix.py work/invoice-api/pom.xml
mvn -B -q -f work/invoice-api/pom.xml verify && (cd work/invoice-api && git -c user.name=Paddy -c user.email=paddy@paddymaddy.com commit -qam "Spring Boot 4.0 + test dependency fix")
echo "== 4. prove nothing changed"
java -jar work/invoice-api/target/invoice-api-1.0.0.jar --server.port=8081 > work/new.out 2>&1 & N=$!
sleep 20; python golden_http.py check http://127.0.0.1:8081 || true; kill $N
echo "== 5. CVE scan before/after (Docker)"
if command -v docker >/dev/null; then
  for v in legacy new; do mkdir -p work/scan/$v; done
  cp work/legacy.jar work/scan/legacy/ && cp work/invoice-api/target/invoice-api-1.0.0.jar work/scan/new/
  # Git Bash on Windows: docker.exe needs drive paths (C:/...), and MSYS must not rewrite /scan or /root paths
  HOSTDIR=$(pwd -W 2>/dev/null || pwd); CACHE=$(cd "$HOME" && (pwd -W 2>/dev/null || pwd))/.cache/trivy; mkdir -p "$HOME/.cache/trivy"
  for v in legacy new; do MSYS_NO_PATHCONV=1 docker run --rm -v "$HOSTDIR/work/scan/$v:/scan" -v "$CACHE:/root/.cache/trivy" aquasec/trivy:0.76.2@sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb \
      rootfs --scanners vuln --severity HIGH,CRITICAL --format json --output /scan/report.json /scan >/dev/null 2>&1 || echo "scan of $v failed (network or Docker)"; done
  python scan_compare.py work/scan/legacy/report.json work/scan/new/report.json || true
fi
(cd work/invoice-api && git log --oneline)
