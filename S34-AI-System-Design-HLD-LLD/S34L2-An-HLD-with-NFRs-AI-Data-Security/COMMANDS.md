# An HLD with NFRs, AI, Data, Security and Observability Layers: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Check the template (shows what is missing)

```bash
python tools/check_hld.py starter/hld/HLD_template.md
```

## 2. Build the draw.io file and check the HLD

```bash
python tools/make_drawio.py diagrams/hld_layout.json diagrams/claimpilot_hld.drawio
python tools/check_hld.py hld/ClaimPilot_HLD.md diagrams/claimpilot_hld.drawio
```

## 3. Run the tests

```bash
pytest -q
```
