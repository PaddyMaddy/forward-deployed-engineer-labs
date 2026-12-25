# Upgrade a Legacy App with an AI Agent, Prove Nothing Changed: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.
On Windows, run the bash scripts with Git Bash: in Windows PowerShell, `bash` starts WSL, which has no JDK or Maven.

## 1. Everything

```bash
bash upgrade_and_prove.sh
```

In Windows PowerShell:

```powershell
& "C:\Program Files\Git\bin\bash.exe" upgrade_and_prove.sh
```

## 2. Golden master by hand

```bash
python golden_http.py record http://127.0.0.1:8080
python golden_http.py check http://127.0.0.1:8081
```
