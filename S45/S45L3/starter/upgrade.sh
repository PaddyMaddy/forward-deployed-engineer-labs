#!/usr/bin/env bash
# Upgrade the downloaded PetClinic with OpenRewrite, one commit per step, and prove each step with the build.
# Run from this folder after:  python get_petclinic.py   (it creates petclinic/ as a git repo with one "legacy" commit)
#   bash upgrade.sh            all three steps
#   bash upgrade.sh 1          only step 1 (then 2, then 3: review the diff between steps)
set -euo pipefail
PLUGIN=org.openrewrite.maven:rewrite-maven-plugin:6.46.1
RECIPES=org.openrewrite.recipe:rewrite-spring:6.37.1,org.openrewrite.recipe:rewrite-migrate-java:3.42.1
CONFIG="$(cd "$(dirname "$0")" && pwd)/rewrite.yml"
cd "$(dirname "$0")/petclinic"
git diff --quiet || { echo "petclinic/ has uncommitted changes: commit or stash them first"; exit 1; }

step() {  # step <n> <recipe> <commit message>
  echo "== step $1: $2"
  mvn -B -ntp -q $PLUGIN:run -Drewrite.configLocation="$CONFIG" -Drewrite.recipeArtifactCoordinates=$RECIPES \
      -Drewrite.activeRecipes="$2" -Drewrite.exportDatatables=false
  git --no-pager diff --stat | tail -1
  mvn -B -ntp -q spring-javaformat:apply >/dev/null    # the project enforces Spring's code format in its build
  if mvn -B -ntp verify > ../step$1-build.txt 2>&1; then
    grep -E "Tests run:.*Fail" ../step$1-build.txt | tail -1
    git add -A && git -c user.name=Paddy -c user.email=paddy@paddymaddy.com commit -qm "$3" && echo "committed: $3"
  else
    grep -E "Tests run:|ERROR\]" ../step$1-build.txt | head -12
    echo "step $1: build or tests fail. Read ../step$1-build.txt, fix (by hand or with your AI agent), commit, run the next step."
    exit 2
  fi
}

ONLY=${1:-all}
[[ $ONLY == all || $ONLY == 1 ]] && step 1 com.paddymaddy.petclinic.Step1SpringBoot35 "OpenRewrite step 1: Spring Boot 3.5, Java 17, jakarta, JUnit 5"
[[ $ONLY == all || $ONLY == 2 ]] && step 2 com.paddymaddy.petclinic.Step2Java21 "OpenRewrite step 2: Java 21"
[[ $ONLY == all || $ONLY == 3 ]] && step 3 com.paddymaddy.petclinic.Step3SpringBoot4 "OpenRewrite step 3: Spring Boot 4"
git --no-pager log --oneline
