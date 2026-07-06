"""Remote-first Hugging Face vision-language analysis with safe fallbacks."""

import base64
import mimetypes
import os
from functools import lru_cache

from .image_utils import load_rgb


def _enabled(value):
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


def _data_url(path):
    mime = mimetypes.guess_type(str(path))[0] or "image/png"
    with open(path, "rb") as image_file:
        payload = base64.b64encode(image_file.read()).decode("ascii")
    return f"data:{mime};base64,{payload}"


@lru_cache(maxsize=1)
def _local_pipeline(model_id):
    from transformers import pipeline

    return pipeline("image-text-to-text", model=model_id, device=-1)


def analyze_image(path, prompt, requested=True):
    """Run configured remote or local VLM inference and never crash the app."""
    if not requested:
        return {"status": "disabled", "data": {}, "message": "AI visual analysis was disabled."}
    model_id = os.getenv("VLM_MODEL_ID", "").strip()
    if not model_id:
        return {"status": "unavailable", "data": {}, "message": "VLM unavailable: set VLM_MODEL_ID and HF_TOKEN, or enable a local model."}
    try:
        if _enabled(os.getenv("ENABLE_LOCAL_VLM", "false")):
            output = _local_pipeline(model_id)(images=load_rgb(path), text=prompt, max_new_tokens=900)
            text = output[0].get("generated_text", "") if output else ""
        else:
            token = os.getenv("HF_TOKEN", "").strip()
            if not token:
                return {"status": "unavailable", "data": {}, "message": "VLM unavailable: HF_TOKEN is not configured."}
            from huggingface_hub import InferenceClient

            client = InferenceClient(model=model_id, token=token, timeout=120)
            response = client.chat_completion(
                messages=[{"role": "user", "content": [{"type": "text", "text": prompt}, {"type": "image_url", "image_url": {"url": _data_url(path)}}]}],
                max_tokens=1000,
                temperature=0.1,
            )
            text = response.choices[0].message.content
        return {"status": "ok", "data": {"analysis": str(text).strip()}, "message": ""}
    except Exception as exc:  # Inference providers expose several backend-specific exception types.
        return {"status": "unavailable", "data": {}, "message": f"VLM unavailable: {exc}"}
