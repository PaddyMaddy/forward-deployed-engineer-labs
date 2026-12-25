# Upgrade assessment: petclinic

Assessed 2026-12-01. Support dates from support.json (checked 2026-12-01).

## Summary
| Item | Finding |
|---|---|
| Build files | pom.xml, build.gradle (two builds to keep in step: upgrade both or drop one) |
| Java target | 1.8 (LTS, old: Spring Boot 3 and 4 need 17+) |
| Spring Boot | 2.7.3: open-source support ENDED 2023-06-30 |
| Java files | 34 |
| javax imports to move to jakarta | 50 in 18 files (javax.persistence 38, javax.validation 9, javax.xml 3) |
| javax imports that stay | javax.cache 1 (not part of the jakarta rename) |
| JUnit 4 test files | 0 |
| Maven wrapper / Gradle wrapper | 3.8.2 / 7.5.1 |
| Renamed artifact | `mysql:mysql-connector-java` is now `com.mysql:mysql-connector-j` |
| Container image `mysql:5.7` | end of life 2023-10-25 |
| Container image `postgres:14.1` | end of life 2026-11-12 (final release) |

## Build plugins with pinned versions
| Plugin | Version |
|---|---|
| spring-javaformat-maven-plugin | 0.0.31 |
| maven-checkstyle-plugin | 3.1.2 |
| jacoco-maven-plugin | 0.8.7 |

## Recommended path (one reviewable commit per step)
| Step | How | Proof |
|---|---|---|
| 0. Golden master of today's behavior | characterize.py record against the legacy build | golden/legacy-java8.json |
| 1. Spring Boot 3.5 (Java 17, javax to jakarta, JUnit 5) | OpenRewrite UpgradeSpringBoot_3_5 | mvn verify + characterize.py check |
| 2. Java 21 | OpenRewrite UpgradeToJava21 | mvn verify + characterize.py check |
| 3. Spring Boot 4.x (4.0 ends 2026-12-31) | OpenRewrite UpgradeSpringBoot_4_0, then newest 4.x parent | mvn verify + characterize.py check |
| 4. What recipes cannot do | AI agent (GitHub Copilot modernization or a coding agent) for the leftovers, reviewed as a pull request | same checks |

Sources: https://spring.io/projects/spring-boot#support (api.spring.io/projects/spring-boot/generations); https://adoptium.net/support/ (Eclipse Temurin release roadmap); https://www.postgresql.org/support/versioning/; https://www.mysql.com/support/eol-notice.html
