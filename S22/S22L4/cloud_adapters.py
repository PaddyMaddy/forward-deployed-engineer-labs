"""The same invoice through managed document-AI services, mapped to this pipeline's field names so the review step
does not change. Keys and accounts needed (Azure Document Intelligence in Foundry Tools, Amazon Textract); not run offline."""
from pathlib import Path

FIELD_MAP_AZURE = {"InvoiceId": "invoice_number", "InvoiceDate": "invoice_date", "PurchaseOrder": "po_number",
                   "SubTotal": "subtotal", "TotalTax": "tax", "InvoiceTotal": "total"}
FIELD_MAP_TEXTRACT = {"INVOICE_RECEIPT_ID": "invoice_number", "INVOICE_RECEIPT_DATE": "invoice_date", "PO_NUMBER": "po_number",
                      "SUBTOTAL": "subtotal", "TAX": "tax", "TOTAL": "total"}


def azure_invoice(path: str) -> dict:
    """pip install azure-ai-documentintelligence; env AZURE_DI_ENDPOINT and AZURE_DI_KEY."""
    import os
    from azure.ai.documentintelligence import DocumentIntelligenceClient
    from azure.core.credentials import AzureKeyCredential
    client = DocumentIntelligenceClient(os.environ["AZURE_DI_ENDPOINT"], AzureKeyCredential(os.environ["AZURE_DI_KEY"]))
    poller = client.begin_analyze_document("prebuilt-invoice", body=Path(path).read_bytes(), content_type="application/octet-stream")
    doc = poller.result().documents[0]
    return {ours: {"value": doc.fields[theirs].content, "conf": doc.fields[theirs].confidence}
            for theirs, ours in FIELD_MAP_AZURE.items() if theirs in doc.fields}


def textract_invoice(path: str) -> dict:
    """pip install boto3; AWS credentials with textract:AnalyzeExpense."""
    import boto3
    r = boto3.client("textract").analyze_expense(Document={"Bytes": Path(path).read_bytes()})
    out = {}
    for f in r["ExpenseDocuments"][0]["SummaryFields"]:
        ours = FIELD_MAP_TEXTRACT.get(f["Type"]["Text"])
        if ours:
            out[ours] = {"value": f["ValueDetection"]["Text"], "conf": f["ValueDetection"]["Confidence"] / 100}
    return out
