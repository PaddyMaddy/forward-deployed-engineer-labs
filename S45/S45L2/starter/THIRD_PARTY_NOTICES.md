# Third-party software used in these exercises

## Spring PetClinic (the legacy application)
- Source: https://github.com/spring-projects/spring-petclinic, commit 9ecdc1111e3da388a750ace41a125287d9620534 (25 Oct 2022,
  Spring Boot 2.7.3, Java 8), the last version of PetClinic that targeted Java 8.
- Copyright the original author or authors. Licensed under the Apache License, Version 2.0
  (https://www.apache.org/licenses/LICENSE-2.0). The full license text is `petclinic/LICENSE.txt` after the download.
- Not included in these files: `get_petclinic.py` downloads it from the official repository and checks every file.
  The upgrade steps change your local copy only; if you redistribute a changed copy, the Apache License 2.0 terms apply
  (keep the license and notices, and state that you changed the files).
- golden/legacy-java8.json holds what the running application showed on its pages (text and JSON), recorded by us as
  test data.

## Our own files
Everything else in this folder (scripts, recipes, tests, vets-service, gateway and lab files) was written for this course
by PaddyMaddy.
