"""Optional, lazily loaded local OCR support."""

import os
from functools import lru_cache

from .image_utils import preprocess_for_ocr


def _enabled(value):
    return str(value).strip().lower() not in {"0", "false", "no", "off"}


@lru_cache(maxsize=1)
def _reader():
    import easyocr

    return easyocr.Reader(["en"], gpu=False, verbose=False)


def extract_text(path, requested=True):
    """Extract English text and confidence without making OCR mandatory."""
    if not requested or not _enabled(os.getenv("ENABLE_OCR", "true")):
        return {"status": "disabled", "data": [], "message": "OCR was disabled."}
    try:
        rows = _reader().readtext(preprocess_for_ocr(path), detail=1, paragraph=False)
        data = [{"text": text.strip(), "confidence": round(float(confidence), 3)} for _, text, confidence in rows if text.strip()]
        return {"status": "ok", "data": data, "message": "" if data else "No text was detected."}
    except Exception as exc:  # OCR backends may raise library-specific decode/model errors.
        return {"status": "unavailable", "data": [], "message": f"OCR unavailable: {exc}"}


def format_ocr_markdown(result):
    """Render OCR results without altering detected text."""
    rows = result.get("data") or []
    if not rows:
        return result.get("message") or "No text was detected."
    lines = []
    for row in rows:
        confidence = float(row.get("confidence", 0))
        label = "low confidence" if confidence < 0.6 else "confidence"
        lines.append(f'- `{row.get("text", "")}` — {label}: {confidence:.0%}')
    return "\n".join(lines)
