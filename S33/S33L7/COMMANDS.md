# Build, CVE-Scan, Equivalence-Test and Deploy the Upgraded App: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Everything locally

```bash
bash run_checks.sh
```

On Windows, run it in Git Bash (in Windows PowerShell, `bash` starts WSL, which has no JDK or Maven).

## 2. Step by step

```bash
mvn -B -f legacy/invoice-api/pom.xml -DskipTests package
mvn -B -f invoice-api/pom.xml verify
java -jar legacy/invoice-api/target/invoice-api-1.0.0.jar --server.port=8080 &
java -jar invoice-api/target/invoice-api-1.0.0.jar --server.port=8081 &
python equivalence_test.py http://127.0.0.1:8080 http://127.0.0.1:8081
mkdir -p scan/legacy scan/new
cp legacy/invoice-api/target/invoice-api-1.0.0.jar scan/legacy/
cp invoice-api/target/invoice-api-1.0.0.jar scan/new/
for v in legacy new; do
  docker run --rm -v "$PWD/scan/$v:/scan" -v "$HOME/.cache/trivy:/root/.cache/trivy" aquasec/trivy:0.76.2@sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb \
     rootfs --scanners vuln --severity HIGH,CRITICAL --format json --output /scan/report.json /scan
done
python scan_compare.py scan/legacy/report.json scan/new/report.json
docker build -t paddymaddy/invoice-api:2.0.0 invoice-api
docker run -d --rm --name invoice-api -p 8082:8080 paddymaddy/invoice-api:2.0.0
python equivalence_test.py http://127.0.0.1:8080 http://127.0.0.1:8082
docker exec invoice-api id
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v "$HOME/.cache/trivy:/root/.cache/trivy" aquasec/trivy:0.76.2@sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb \
   image --scanners vuln --severity HIGH,CRITICAL paddymaddy/invoice-api:2.0.0
```

## 2b. Step by step in Windows PowerShell (as in the video)

A trailing `&` is not allowed in Windows PowerShell 5.1, so start each jar in its own terminal and leave it running.

```powershell
mvn -B -f legacy/invoice-api/pom.xml -DskipTests package
mvn -B -f invoice-api/pom.xml verify
# second terminal:
java -jar legacy/invoice-api/target/invoice-api-1.0.0.jar --server.port=8080
# third terminal:
java -jar invoice-api/target/invoice-api-1.0.0.jar --server.port=8081
# first terminal again:
python equivalence_test.py http://127.0.0.1:8080 http://127.0.0.1:8081
mkdir scan/legacy, scan/new
cp legacy/invoice-api/target/invoice-api-1.0.0.jar scan/legacy/
cp invoice-api/target/invoice-api-1.0.0.jar scan/new/
docker run --rm -v ${PWD}\scan\legacy:/scan -v $HOME\.cache\trivy:/root/.cache/trivy aquasec/trivy:0.76.2@sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb rootfs --scanners vuln --severity HIGH,CRITICAL --format json --output /scan/report.json /scan
docker run --rm -v ${PWD}\scan\new:/scan -v $HOME\.cache\trivy:/root/.cache/trivy aquasec/trivy:0.76.2@sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb rootfs --scanners vuln --severity HIGH,CRITICAL --format json --output /scan/report.json /scan
python scan_compare.py scan/legacy/report.json scan/new/report.json
docker build -t paddymaddy/invoice-api:2.0.0 invoice-api
docker run -d --rm --name invoice-api -p 8082:8080 paddymaddy/invoice-api:2.0.0
python equivalence_test.py http://127.0.0.1:8080 http://127.0.0.1:8082
docker exec invoice-api id
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v $HOME\.cache\trivy:/root/.cache/trivy aquasec/trivy:0.76.2@sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb image --scanners vuln --severity HIGH,CRITICAL paddymaddy/invoice-api:2.0.0
```

Stop the jars with Ctrl+C in their terminals, and the container with `docker stop invoice-api`.
