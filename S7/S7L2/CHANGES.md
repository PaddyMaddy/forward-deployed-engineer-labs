# Changes to these exercise files

- `pgtemp.py`: `psql_path() checks for 'psql' without .exe` is now `checks 'psql.exe' on Windows (corrected copy in exercise_fixed)`. On Windows it printed just "psql" instead of the bundled client's full path, so students without psql on PATH cannot use the printed command.
