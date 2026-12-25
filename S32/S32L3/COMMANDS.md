# Running CardDemo Batch Programs with GnuCOBOL and Tracing Data: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Once

```bash
bash install_gnucobol.sh
python get_carddemo.py
```

## 2. Build and prepare

```bash
bash build.sh
python setup_data.py
```

## 3. Run the job

```bash
python run_jcl.py carddemo/app/jcl/POSTTRAN.jcl
```

## 4. Trace

```bash
python trace_data.py
python trace_run.py 3
```

## 5. Tests

```bash
pytest -q
```

## 6. Everything

```bash
bash run_demo.sh
```
