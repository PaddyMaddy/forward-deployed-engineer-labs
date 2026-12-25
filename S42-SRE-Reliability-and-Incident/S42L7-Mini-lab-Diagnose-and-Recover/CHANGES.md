# Changes to these exercise files

- `final/tests/test_recovery.py`: `env = doctor.read_env(STARTER / "service.env")  (test_starter_settings_are_flagged reads the starter's live settings file)` is now `the test writes its own copy of the as-found settings (STARTER_AS_FOUND, the pack's starter/service.env text) to tmp_path and checks that`.
- `COMMANDS.md`: `## 3. Prove (two terminals, both in the final folder): cd ../final / python run_service.py --port 9951 / k6 run k6/smoke.js` is now `first terminal: cd ../final; python run_service.py --port 9951. Second terminal: cd final; k6 run k6/smoke.js`. A new terminal opens in the top folder of the exercise files (VS Code opens it in the workspace root), where 'cd ../final' fails (Set-Location: cannot find path).
