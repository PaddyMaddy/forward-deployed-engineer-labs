# Changes to these exercise files

- `COMMANDS.md`: `Run them from the top folder of these exercise files.` is now `Run them in bash from the final/ folder (or your copy of starter/ with the other files of final/ added).`. Assess.py, characterize.py, upgrade.sh, rewrite.yml, cases.json and tests/ exist only in final/, not in the exercise root or starter/.
- `get_petclinic.py`: `for p in sorted(x for x in root.rglob("*") if x.is_file() and ".git" not in x.relative_to(root).parts):` is now `files = (...same...); for p in sorted(files, key=lambda x: x.relative_to(root).as_posix()):`.
- `get_petclinic.py`: `shutil.rmtree(DEST / ".git")` is now `shutil.rmtree(DEST / ".git", onerror=lambda f, p, e: (os.chmod(p, stat.S_IWRITE), f(p)))`.
- `COMMANDS.md`: corrected; the corrected file is in this folder.
- `COMMANDS.md`: `(no command shows the app's log)` is now `docker logs legacy 2>&1 | grep -E "Starting|Started"`.
- `COMMANDS.md`: `cd petclinic && ./gradlew compileJava && cd ..` is now `(cd petclinic && ./gradlew compileJava)`. The build fails on purpose here (package jakarta.persistence does not exist), so '&& cd ..' never runs and the shell stays in petclinic/; the next command, python apply_agent_fix.py petclinic/build.gradle, then fails (no such file).
- `COMMANDS.md`: `cd petclinic && ./gradlew test` is now `unchanged; note added: Gradle prints no test counts, the counts are in petclinic/build/reports/tests/test/index.html`.
- `COMMANDS.md`: `(no Windows note)` is now `Git Bash note: export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.autocrlf GIT_CONFIG_VALUE_0=false`. Git for Windows defaults to core.autocrlf=true: get_petclinic.py's git add -A and every upgrade step print one 'LF will be replaced by CRLF' warning per file.
- `COMMANDS.md`: `cd petclinic && mvn -B -DskipTests package && cd .. (and every mvn run inside upgrade.sh)` is now `Windows note, set once in the shell: export MAVEN_OPTS="-Dspring-javaformat.lineSeparator=LF" (commands unchanged)`.
- `COMMANDS.md`: `docker logs legacy 2>&1 | grep -E "Starting|Started" (run right after docker run)` is now `wait about a minute after docker run, then run it; repeat until the 'Started PetClinicApplication' line shows, before characterize.py record`.
