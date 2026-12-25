# Loading and Chunking PDF, Word, Excel and Web Documents: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
pip install -r requirements.txt
```

## 2. Run

```bash
python make_samples.py
python chunking.py
pytest -q
```

## 3. LangChain's own PDF loader

```bash
python -c "from langchain_community.document_loaders import PyPDFLoader; d = PyPDFLoader('data/it_policy.pdf').load(); print(len(d), d[0].metadata)"
```

## 4. Optional: Unstructured

```bash
pip install "unstructured[pdf,docx,xlsx]" unstructured-inference
python unstructured_option.py
```
