#!/usr/bin/env bash
# Upgrade the legacy invoice API with OpenRewrite, one reviewable commit per step. Run inside invoice-api/ (a git repo).
set -euo pipefail
PLUGIN=org.openrewrite.maven:rewrite-maven-plugin:6.46.1
git diff --quiet || { echo "commit or stash your changes first"; exit 1; }

echo "== 1. Spring Boot 2.7 -> 3.5 (javax -> jakarta, JUnit 4 -> 5, Java 17)"
mvn -B $PLUGIN:run -Drewrite.recipeArtifactCoordinates=org.openrewrite.recipe:rewrite-spring:6.37.1 \
    -Drewrite.activeRecipes=org.openrewrite.java.spring.boot3.UpgradeSpringBoot_3_5 -Drewrite.exportDatatables=false
mvn -B verify && git commit -qam "OpenRewrite: Spring Boot 3.5"

echo "== 2. Java 17 -> 21"
mvn -B $PLUGIN:run -Drewrite.recipeArtifactCoordinates=org.openrewrite.recipe:rewrite-migrate-java:3.42.1 \
    -Drewrite.activeRecipes=org.openrewrite.java.migrate.UpgradeToJava21 -Drewrite.exportDatatables=false
mvn -B verify && git commit -qam "OpenRewrite: Java 21"

echo "== 3. Spring Boot 3.5 -> 4.0 (3.5 open-source support ended 2026-06-30)"
mvn -B $PLUGIN:run -Drewrite.recipeArtifactCoordinates=org.openrewrite.recipe:rewrite-spring:6.37.1 \
    -Drewrite.activeRecipes=org.openrewrite.java.spring.boot4.UpgradeSpringBoot_4_0 -Drewrite.exportDatatables=false
mvn -B verify || echo "Build or tests fail: fix them (by hand or with your AI agent), then commit"
