"""Optional: the same job with the Unstructured library, which detects element types (Title, NarrativeText, ListItem,
Table) in many formats and chunks by title. Install: uv pip install "unstructured[pdf,docx,xlsx]" (large: it brings
PDF and OCR dependencies; supports Python 3.11-3.13)."""
from unstructured.chunking.title import chunk_by_title
from unstructured.partition.auto import partition

for name in ("data/it_policy.pdf", "data/onboarding_guide.docx", "data/asset_register.xlsx"):
    elements = partition(filename=name)
    chunks = chunk_by_title(elements, max_characters=500, combine_text_under_n_chars=100)
    print(f"{name}: {len(elements)} elements {sorted({type(e).__name__ for e in elements})} -> {len(chunks)} chunks")
    print("   first chunk:", chunks[0].text[:90].replace("\n", " "), "| page", chunks[0].metadata.page_number)
