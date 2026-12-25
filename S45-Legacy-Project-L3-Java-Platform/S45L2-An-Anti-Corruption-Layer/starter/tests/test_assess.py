"""assess.py on a small made-up Maven project (no network, no JDK needed)."""
from pathlib import Path

import assess

POM = """<?xml version="1.0"?>
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <parent><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-parent</artifactId><version>2.7.3</version></parent>
  <properties><java.version>1.8</java.version><jacoco.version>0.8.7</jacoco.version></properties>
  <dependencies><dependency><groupId>mysql</groupId><artifactId>mysql-connector-java</artifactId></dependency></dependencies>
  <build><plugins><plugin><artifactId>jacoco-maven-plugin</artifactId><version>${jacoco.version}</version></plugin></plugins></build>
</project>"""


def make(tmp: Path) -> Path:
    root = tmp / "legacy-app"
    (root / "src/main/java/x").mkdir(parents=True)
    (root / "pom.xml").write_text(POM)
    (root / "src/main/java/x/Owner.java").write_text("import javax.persistence.Entity;\nimport javax.persistence.Id;\nclass Owner {}\n")
    (root / "src/main/java/x/Cache.java").write_text("import javax.cache.Caching;\nclass Cache {}\n")
    (root / "src/main/java/x/OldTest.java").write_text("import org.junit.Test;\nclass OldTest {}\n")
    (root / "docker-compose.yml").write_text("services:\n  db:\n    image: mysql:5.7\n")
    return root


def test_findings(tmp_path):
    report, facts = assess.assess(make(tmp_path), today="2026-12-01")
    assert facts["out_of_support"] and facts["oss_end"] == "2023-06-30"
    assert facts["javax_to_move"] == 2 and facts["javax_files"] == 1          # javax.cache stays
    assert facts["junit4_files"] == 1 and facts["renamed"] == ["mysql:mysql-connector-java"]
    assert "| jacoco-maven-plugin | 0.8.7 |" in report
    assert "`mysql:5.7` | end of life 2023-10-25" in report


def test_spring_boot_4_0_is_still_supported_today_but_not_next_year(tmp_path):
    root = make(tmp_path)
    (root / "pom.xml").write_text(POM.replace("2.7.3", "4.0.10"))
    assert not assess.assess(root, today="2026-12-01")[1]["out_of_support"]
    assert assess.assess(root, today="2027-01-05")[1]["out_of_support"]
