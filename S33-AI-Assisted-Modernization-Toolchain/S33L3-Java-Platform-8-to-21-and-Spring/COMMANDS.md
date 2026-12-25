# Java 8 to Java 21 and Spring Boot 3 with OpenRewrite: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files, in Windows PowerShell.
Quote every -D argument: PowerShell otherwise splits it at the first dot.

## 1. Prepare

```powershell
Copy-Item -Recurse starter\invoice-api work-invoice-api; cd work-invoice-api
git init; git add -A; git commit -m "legacy: Java 8, Spring Boot 2.7"
mvn -B verify
```

## 2. Upgrade, one commit per recipe (or run ../rewrite.sh in Git Bash)

```powershell
mvn -B org.openrewrite.maven:rewrite-maven-plugin:6.46.1:run "-Drewrite.recipeArtifactCoordinates=org.openrewrite.recipe:rewrite-spring:6.37.1" "-Drewrite.activeRecipes=org.openrewrite.java.spring.boot3.UpgradeSpringBoot_3_5" "-Drewrite.exportDatatables=false"
mvn -B verify
git commit -am "OpenRewrite: Spring Boot 3.5"
mvn -B org.openrewrite.maven:rewrite-maven-plugin:6.46.1:run "-Drewrite.recipeArtifactCoordinates=org.openrewrite.recipe:rewrite-migrate-java:3.42.1" "-Drewrite.activeRecipes=org.openrewrite.java.migrate.UpgradeToJava21" "-Drewrite.exportDatatables=false"
mvn -B verify
git commit -am "OpenRewrite: Java 21"
mvn -B org.openrewrite.maven:rewrite-maven-plugin:6.46.1:run "-Drewrite.recipeArtifactCoordinates=org.openrewrite.recipe:rewrite-spring:6.37.1" "-Drewrite.activeRecipes=org.openrewrite.java.spring.boot4.UpgradeSpringBoot_4_0" "-Drewrite.exportDatatables=false"
mvn -B verify
```

## 3. Fix and commit

```powershell
python ../apply_agent_fix.py pom.xml
mvn -B verify
git commit -am "Spring Boot 4.0 + test dependency fix"
git log --oneline
```
