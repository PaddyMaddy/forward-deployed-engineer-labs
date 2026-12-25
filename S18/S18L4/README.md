# Loading and Chunking PDF, Word, Excel and Web Documents: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match LangChain, LlamaIndex, unstructured parsers as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Load PDF, Word, Excel and web content into clean chunks with metadata, and choose a chunking strategy per document type.

## What's inside
| Folder / file | What it is |
|---|---|
| `make_samples.py` | Creates the PDF, Word and Excel samples |
| `data/` | Sample web page with menus and footer |
| `loaders.py` | PDF, Word, Excel and web loaders -> Documents with metadata |
| `chunking.py` | Chunking strategies compared; local web server |
| `unstructured_option.py` | Optional: the same with Unstructured |
| `test_chunking.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Document Ingestion: Loaders, Parsing, Chunking and Metadata" (ingestion theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Run `python make_samples.py` first: it creates the PDF, Word and Excel files in data/.

## Steps (same order as the video)
1. Create the samples.
2. Run `python chunking.py` and compare the table.
3. Open outputs/chunks.jsonl.
4. Run the tests.
5. Optional: try Unstructured.

## Expected output
```
source / strategy                docs chunks avg chars
pdf (recursive 400/60)              2      5       273
docx (headers + recursive)          1      5       144
xlsx (one record per row)           6      6       130
web (main content, recursive)       1      2       236
pdf (LlamaIndex 96 tokens/16)       2      5       280
```

## Troubleshooting
- Port already in use -> Run `python -c "import chunking; chunking.main(port=9440)"` with another free port
- PDF text is empty -> The PDF is scanned images: it needs OCR (Unstructured hi_res or a cloud document AI service)

## Try it yourself
- Change chunk size to 200 and 800 and compare.
- Load a real public web page (with permission) and check what the cleaner keeps.
- Add a CSV loader with the row-record rule.

## What this lab covers
Load PDF, Word, Excel and web content into clean chunks with metadata, and choose a chunking strategy per document type.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Run
3. LangChain's own PDF loader
4. Optional: Unstructured

See `CHANGES.md` for what was corrected compared with the first version of these files.
