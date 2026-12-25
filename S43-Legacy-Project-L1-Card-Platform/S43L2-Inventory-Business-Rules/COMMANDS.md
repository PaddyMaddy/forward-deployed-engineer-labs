# Inventory, Business Rules and the Modernization Strategy: Commands

Every command shown in the video, in order. Run them inside the `final/` folder of these exercise files
(the top folder has no `tools/`, and `starter/` does not have `tools/inventory.py` yet; it is the file this lecture adds).

## 0. Setup (once)

Windows (PowerShell):

```powershell
cd final
uv venv; .venv\Scripts\activate
uv pip install -r requirements.txt
```

macOS / Linux:

```bash
cd final
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

## 1. Inventory

```bash
python tools/get_carddemo.py
python tools/inventory.py vendor/carddemo/app --out docs/05-inventory.md --focus CBACT04C
```

On Windows the download prints `vendor\carddemo`. Keep the project in a short folder path: the download unpacks into a
long folder name first, and Windows refuses paths longer than 260 characters unless long paths are turned on.

## 2. Tests

```bash
pytest -q
```
