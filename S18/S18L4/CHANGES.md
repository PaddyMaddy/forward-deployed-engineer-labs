# Changes to these exercise files

- `COMMANDS.md`: `uv pip install -r requirements.txt` is now `pip install -r requirements.txt`.
- `COMMANDS.md`: `uv pip install "unstructured[pdf,docx,xlsx]"` is now `pip install "unstructured[pdf,docx,xlsx]" unstructured-inference`. Uv not installed; the PDF partitioner also needs unstructured-inference.
