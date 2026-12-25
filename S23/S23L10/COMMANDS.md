# Align a Chatbot and Run a Quantized Model Offline on CPU: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Laptop: smoke run

```bash
uv pip install -r requirements.txt
python chat_template_check.py
python align_pipeline.py --config config/lab_smoke.yaml
pytest -q
```

## 2. GPU pod: real run

```bash
uv pip install -r requirements-gpu.txt
python align_pipeline.py --config config/lab_gpu.yaml
```

## 3. Laptop: offline CPU

```bash
python cpu_fit.py --params 1.72e9 --ram-gb 16
# disconnect from every network, then:
bash offline/build_offline.sh
```
