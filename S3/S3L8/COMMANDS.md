# Build a Python System Utility CLI: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run

```bash
python sysutil.py disk .
python sysutil.py largest . -n 3
python sysutil.py dupes .
python sysutil.py --json env
```

## 2. Print the last exit code

PowerShell:

```powershell
$LASTEXITCODE
```

bash:

```bash
echo $?
```

## 3. Set both variables and run again

PowerShell:

```powershell
$env:SN_INSTANCE_URL = "https://example.com"
$env:SN_USER = "paddy"
python sysutil.py --json env
$LASTEXITCODE
```

bash:

```bash
export SN_INSTANCE_URL="https://example.com"
export SN_USER="paddy"
python sysutil.py --json env
echo $?
```

## 4. Tests

```bash
pytest -q
```
