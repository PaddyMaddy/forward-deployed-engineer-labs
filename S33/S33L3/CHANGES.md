# Changes to these exercise files

- `COMMANDS.md`: `cp -r starter/invoice-api work-invoice-api && cd work-invoice-api` is now `Copy-Item -Recurse starter\invoice-api work-invoice-api; cd work-invoice-api`. Bash; Windows PowerShell 5.1 has no && and no cp -r.
- `COMMANDS.md`: `git init && git add -A && git commit -m "legacy: Java 8, Spring Boot 2.7"` is now `git init; git add -A; git commit -m "legacy: Java 8, Spring Boot 2.7"`. Windows PowerShell 5.1 has no &&.
- `COMMANDS.md`: `mvn -B ...:run -Drewrite.recipeArtifactCoordinates=... -Drewrite.activeRecipes=... -Drewrite.exportDatatables=false` is now `mvn -B ...:run "-Drewrite.recipeArtifactCoordinates=..." "-Drewrite.activeRecipes=..." "-Drewrite.exportDatatables=false"`. PowerShell splits an unquoted -Dname.with.dots=value argument at the first dot, so Maven gets a broken property.
- `COMMANDS.md`: `mvn -B verify && git commit -am "OpenRewrite: Spring Boot 3.5 + Java 21" (one commit after both recipes)` is now `mvn -B verify; git commit -am "OpenRewrite: Spring Boot 3.5" after the first recipe, and the same with "OpenRewrite: Java 21" after the second`.
