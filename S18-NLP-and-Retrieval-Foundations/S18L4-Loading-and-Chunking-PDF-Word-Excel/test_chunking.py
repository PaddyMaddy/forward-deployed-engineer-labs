import subprocess
import sys
from pathlib import Path

import httpx
import pytest

HERE = Path(__file__).parent


@pytest.fixture(scope="module", autouse=True)
def samples():
    subprocess.run([sys.executable, "make_samples.py"], cwd=HERE, check=True, capture_output=True)


def test_pdf_pages_and_text():
    from loaders import load_pdf
    pages = load_pdf(HERE / "data" / "it_policy.pdf")
    assert len(pages) == 2 and "at least 14 characters" in pages[0].page_content and pages[1].metadata["page"] == 2


def test_docx_becomes_markdown_with_table():
    from loaders import load_docx
    md = load_docx(HERE / "data" / "onboarding_guide.docx")[0].page_content
    assert md.startswith("# New joiner onboarding guide") and "### Requesting access" in md and "| IT problem |" in md


def test_xlsx_rows_are_records():
    from loaders import load_xlsx
    rows = load_xlsx(HERE / "data" / "asset_register.xlsx")
    assert len(rows) == 6 and rows[1].page_content.startswith("asset_id: PM-LT-0102; type: laptop") and rows[-1].metadata["sheet"] == "Contacts"


def test_web_cleaning():
    from loaders import load_web
    html = (HERE / "data" / "status_page.html").read_text()
    t = httpx.MockTransport(lambda req: httpx.Response(200, text=html, headers={"content-type": "text/html"}))
    doc = load_web("https://status.example.com/", transport=t)[0]
    assert doc.page_content.startswith("IT service status") and "Cookies" not in doc.page_content and "analytics" not in doc.page_content


def test_chunking_keeps_metadata_and_size():
    import chunking
    plan = chunking.main(port=9432)
    docx_chunks = plan["docx (headers + recursive)"]
    assert all(len(c.page_content) <= 400 for chunks in plan.values() for c in chunks)
    assert any(c.metadata.get("section") == "Accounts" for c in docx_chunks)
    assert len(chunking.llamaindex_nodes(chunking.load_pdf(HERE / "data" / "it_policy.pdf"))) >= 3
