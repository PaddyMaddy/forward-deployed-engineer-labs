#!/usr/bin/env bash
# Build both jars, then the containers. Needs JDK 21+, Maven 3.9+, Docker. petclinic/ must be the upgraded monolith
# (python get_petclinic.py && bash upgrade.sh && python apply_agent_fix.py petclinic/build.gradle).
set -euo pipefail
cd "$(dirname "$0")"
grep -q "<version>4\." petclinic/pom.xml || { echo "petclinic/ is not upgraded yet: run upgrade.sh first"; exit 1; }
mvn -B -ntp -q -f petclinic/pom.xml -DskipTests package
mvn -B -ntp -q -f vets-service/pom.xml verify
ls -1 petclinic/target/*.jar vets-service/target/*.jar
mkdir -p gateway/logs reports
docker compose build -q
echo "built: docker compose up -d"
