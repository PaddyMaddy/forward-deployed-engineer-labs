# Assessing and Upgrading the Java 8 App with OpenRewrite and AI: Commands

Every command shown in the video, in order. Run them in bash from the `final/` folder (or your copy of `starter/` with the other files of `final/` added): `assess.py`, `characterize.py`, `upgrade.sh` and the tests live there.

On Windows use Git Bash (it comes with Git for Windows) with JDK 21, Maven, Python and Docker Desktop installed on Windows. Two Git Bash notes:
- Git for Windows converts line endings by default and prints a `LF will be replaced by CRLF` warning for every file. For this exercise, turn that off in the shell you work in: `export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.autocrlf GIT_CONFIG_VALUE_0=false`.
- PetClinic's build checks the code format with spring-javaformat, which expects Windows line endings on Windows while the download has Unix ones. Set once in the shell: `export MAVEN_OPTS="-Dspring-javaformat.lineSeparator=LF"` (otherwise `mvn package` and `upgrade.sh` stop with `Run spring-javaformat:apply to fix`).
- Git Bash rewrites arguments that look like paths before Docker sees them, so the `docker run` line below has a Git Bash form.

## 1. Download and assess

```bash
python get_petclinic.py
python assess.py petclinic
```

## 2. Golden master of the legacy app on Java 8

```bash
cd petclinic && mvn -B -DskipTests package && cd ..
docker run --rm -d --name legacy -p 9901:8080 -v "$PWD/petclinic/target:/app" eclipse-temurin:8-jre java -jar /app/spring-petclinic-2.7.3.jar
docker logs legacy 2>&1 | grep -E "Starting|Started"
python characterize.py record http://127.0.0.1:9901 golden/legacy-java8.json
docker stop legacy
```

In Git Bash on Windows, the `docker run` line is:

```bash
MSYS_NO_PATHCONV=1 docker run --rm -d --name legacy -p 9901:8080 -v "$(pwd -W)/petclinic/target:/app" eclipse-temurin:8-jre java -jar /app/spring-petclinic-2.7.3.jar
```

`docker run -d` prints only the container ID. Wait about 20 seconds, then `docker logs` shows `Starting PetClinicApplication ... using Java 1.8.0_...` and `Started PetClinicApplication`. Record only after that line appears.

## 3. Upgrade with OpenRewrite, one commit per step

The recipes look up versions on Maven Central. Behind a proxy, set it (or your mirror) in Maven's settings.xml first; if a lookup is blocked, the parent can stay on the old version and the next build fails.
The build may print `[ERROR] Failed to perform fetch ... Invalid remote: origin`. That is harmless: your local repository has no remote.

```bash
bash upgrade.sh 1
bash upgrade.sh 2
bash upgrade.sh 3
```

## 4. The leftover: the Gradle build

```bash
(cd petclinic && ./gradlew compileJava)
python apply_agent_fix.py petclinic/build.gradle
cd petclinic && ./gradlew test
git add -A && git commit -m "Align the Gradle build with Maven (agent proposal, reviewed)" && git log --oneline && cd ..
```

The first command fails on purpose (`package jakarta.persistence does not exist`). It runs in a subshell, so you stay in this folder for the next command.
Gradle prints no test counts: the counts (41 tests, 0 failures, 1 ignored) are in `petclinic/build/reports/tests/test/index.html`.

## 5. Prove nothing changed (two terminals)

In the first terminal (it keeps running; stop it with Ctrl+C at the end):

```bash
java -jar petclinic/target/spring-petclinic-2.7.3.jar --server.port=9902
```

In a second terminal, in the same folder:

```bash
python characterize.py check http://127.0.0.1:9902 golden/legacy-java8.json
python -m pytest -q
```
