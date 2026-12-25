"""Answer a question about a screenshot.
python image_qa.py                       OCR + rules (local): read the error, look up the fix in the knowledge base
python image_qa.py --provider anthropic  send the screenshot and prompts/qa.txt to a vision model (key needed)"""
import re
import sys
from pathlib import Path

import baseline_classifier
import vision_requests as vr

HERE = Path(__file__).parent
SHOT = HERE / "data" / "images" / "error_809_screenshot.png"
KB = {"809": "Your network blocks the VPN port: switch PaddyMaddy Connect to the TLS fallback profile "
             "(Settings > Profile > PaddyMaddy-TLS) and connect again. [KB-IT-001]"}


def local_answer(path=SHOT) -> str:
    text, conf = baseline_classifier.ocr(path)
    code = re.search(r"Error (\d{3,4})", text)
    profile = re.search(r"Profile:\s*(\S+)", text)
    if not code:
        return "I cannot read an error code in this screenshot."
    seen = " ".join(l.strip() for l in text.splitlines() if "network connection" in l or "could not be established" in l)
    return (f"The screenshot shows PaddyMaddy Connect with Error {code.group(1)}: \"{seen}\" (profile {profile.group(1) if profile else 'not shown'}, "
            f"OCR confidence {conf:.2f}). Next step: {KB.get(code.group(1), 'check the error code in the knowledge base.')}")


if __name__ == "__main__":
    if "--provider" in sys.argv:
        p = sys.argv[sys.argv.index("--provider") + 1]
        b64, mime, _ = vr.prepare_image(SHOT)
        body = getattr(vr, f"build_{p}")(b64, mime, (HERE / "prompts" / "qa.txt").read_text())
        body.pop("text", None)
        body.pop("response_format", None)
        print("Sending the screenshot to", vr.MODELS[p], "...")
        if p == "anthropic":
            import anthropic
            body["messages"][0]["content"][1]["text"] = (HERE / "prompts" / "qa.txt").read_text()
            print(anthropic.Anthropic().messages.create(**body).content[0].text)
        elif p == "openai":
            from openai import OpenAI
            print(OpenAI().responses.create(**body).output_text)
        elif p == "gemini":
            from google import genai                            # pip install google-genai; GEMINI_API_KEY
            print(genai.Client().interactions.create(**body).output_text)
    else:
        print(local_answer())
