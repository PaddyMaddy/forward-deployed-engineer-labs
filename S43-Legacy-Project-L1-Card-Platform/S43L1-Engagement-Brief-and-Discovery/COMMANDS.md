# Engagement Brief and Discovery with the Card-Operations Team: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

macOS / Linux:

```bash
cd final
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

Windows PowerShell:

```powershell
cd final
uv venv; .venv\Scripts\activate
uv pip install -r requirements.txt
```

## 2. Fetch and scan CardDemo

```bash
python tools/get_carddemo.py
python tools/quick_scan.py vendor/carddemo/app
```

On Windows the script prints `vendor\carddemo`. Keep the project in a short folder path (for example `C:\Demos\card-ops-discovery`): the download unpacks into a long folder name first, and Windows refuses paths longer than 260 characters unless long paths are turned on.

## 3. Tests

```bash
pytest -q
```
