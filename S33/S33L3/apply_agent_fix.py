"""The one fix the build needed after the Spring Boot 4.0 recipe: TestRestTemplate moved to spring-boot-resttestclient,
and it needs RestTemplateBuilder from spring-boot-restclient at test time. (In the demo a coding agent proposes this
after reading the test failure 'ClassNotFoundException: org.springframework.boot.restclient.RestTemplateBuilder';
the change is reviewed like any pull request.) Idempotent.

    python apply_agent_fix.py invoice-api/pom.xml
"""
import re
import sys
from pathlib import Path

DEP = """    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-restclient</artifactId>
      <scope>test</scope>
    </dependency>
"""

pom = Path(sys.argv[1] if len(sys.argv) > 1 else "invoice-api/pom.xml")
text = pom.read_text()
# the recipe may or may not write an explicit <version> into the resttestclient dependency: match either form
m = re.search(r"<artifactId>spring-boot-resttestclient</artifactId>.*?</dependency>\n", text, re.S)
if "<artifactId>spring-boot-restclient</artifactId>" in text:
    print("already applied")
elif m:
    pom.write_text(text[:m.end()] + DEP + text[m.end():])
    print("added spring-boot-restclient (test scope)")
else:
    sys.exit("resttestclient dependency not found: run the Spring Boot 4.0 recipe first")
