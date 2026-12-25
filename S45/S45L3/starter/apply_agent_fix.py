"""The one leftover the recipes did not finish: PetClinic has a second build (build.gradle) that OpenRewrite, run from
Maven, only half upgraded (sourceCompatibility 21 but still the Spring Boot 2.7.3 plugin, spring-boot-starter-web and
mysql-connector-java). In the demo the AI agent spots the drift between pom.xml and build.gradle and proposes this
change; we review it like any pull request and apply it with this script, so the result is the same every time.
Idempotent.

    python apply_agent_fix.py petclinic/build.gradle
"""
import re
import sys
from pathlib import Path

PLUGINS = """plugins {
  id 'org.springframework.boot' version '4.2.0'
  id 'io.spring.dependency-management' version '1.1.7'
  id 'java'
}"""
JAVA = """java {
  toolchain {
    languageVersion = JavaLanguageVersion.of(21)
  }
}"""
SWAPS = {
    "implementation 'org.springframework.boot:spring-boot-starter-web'": "implementation 'org.springframework.boot:spring-boot-starter-webmvc'",
    "runtimeOnly 'mysql:mysql-connector-java'": "runtimeOnly 'com.mysql:mysql-connector-j'",
    "testImplementation 'org.springframework.boot:spring-boot-starter-test'":
        "testImplementation 'org.springframework.boot:spring-boot-starter-test'\n"
        "  testImplementation 'org.springframework.boot:spring-boot-starter-webmvc-test'\n"
        "  testImplementation 'org.springframework.boot:spring-boot-starter-data-jpa-test'\n"
        "  testImplementation 'org.springframework.boot:spring-boot-starter-restclient'",
}
ADD_AFTER = ("  implementation 'org.springframework.boot:spring-boot-starter-validation'\n",
             "  implementation 'jakarta.xml.bind:jakarta.xml.bind-api'\n")

path = Path(sys.argv[1] if len(sys.argv) > 1 else "petclinic/build.gradle")
text = path.read_text()
if "version '4.2.0'" in text:
    sys.exit(print("already applied") or 0)
text = re.sub(r"plugins \{.*?\n\}", PLUGINS, text, count=1, flags=re.S)
text = re.sub(r"sourceCompatibility = '\d+'", JAVA, text)
for old, new in SWAPS.items():
    if old not in text:
        sys.exit(f"not found: {old}")
    text = text.replace(old, new)
text = text.replace(ADD_AFTER[0], ADD_AFTER[0] + ADD_AFTER[1])
path.write_text(text)
print(f"{path}: Spring Boot plugin 4.2.0, Java 21 toolchain, webmvc starter, mysql-connector-j, jakarta.xml.bind, Boot 4 test starters")
