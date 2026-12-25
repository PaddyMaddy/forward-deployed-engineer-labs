"""PII guardrail with Microsoft Presidio (spaCy NER + pattern recognizers), with a regex fallback if Presidio is missing.

Install: uv pip install presidio-analyzer presidio-anonymizer && python -m spacy download en_core_web_sm
"""
from __future__ import annotations

import re
from functools import lru_cache

ENTITIES = ["PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "CREDIT_CARD", "US_SSN", "IBAN_CODE", "IP_ADDRESS"]
ALLOW = ["Paddy", "Maddy", "PaddyMaddy"]          # staff names the copilot may use (allow list)


@lru_cache(maxsize=1)
def engines():
    try:
        from presidio_analyzer import AnalyzerEngine
        from presidio_analyzer.nlp_engine import NlpEngineProvider
        from presidio_anonymizer import AnonymizerEngine
    except ImportError:
        return None
    nlp = NlpEngineProvider(nlp_configuration={"nlp_engine_name": "spacy",
                                               "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}]}).create_engine()
    return AnalyzerEngine(nlp_engine=nlp, supported_languages=["en"]), AnonymizerEngine()


def redact(text: str) -> tuple[str, list[str]]:
    eng = engines()
    if eng is None:                                # fallback: structured PII only
        found = []
        for name, pat in (("EMAIL_ADDRESS", r"[\w.+-]+@[\w-]+\.[\w.]+"), ("PHONE_NUMBER", r"\+?\d[\d\s().-]{7,}\d")):
            if re.search(pat, text):
                found.append(name)
                text = re.sub(pat, f"<{name}>", text)
        return text, found
    analyzer, anonymizer = eng
    results = [r for r in analyzer.analyze(text=text, language="en", entities=ENTITIES, allow_list=ALLOW) if r.score >= 0.4]
    if not results:
        return text, []
    return anonymizer.anonymize(text=text, analyzer_results=results).text, sorted({r.entity_type for r in results})
