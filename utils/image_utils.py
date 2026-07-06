"""Image validation, metadata, and OCR preprocessing."""

from pathlib import Path

import numpy as np
from PIL import Image, UnidentifiedImageError

MAX_IMAGES = 6


def validate_uploads(files):
    """Return normalized upload paths or raise a user-facing validation error."""
    paths = [str(file) for file in (files or []) if file]
    if not paths:
        raise ValueError("Upload at least one screenshot.")
    if len(paths) > MAX_IMAGES:
        raise ValueError(f"Upload up to {MAX_IMAGES} screenshots per analysis.")
    return paths


def inspect_image(path):
    """Safely decode an image and return serializable metadata."""
    path = Path(path)
    try:
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            width, height = image.size
            mode = image.mode
            image_format = image.format or path.suffix.lstrip(".").upper()
        orientation = "Landscape" if width > height else "Portrait" if height > width else "Square"
        return {
            "status": "ok",
            "data": {
                "file_name": path.name,
                "width": width,
                "height": height,
                "orientation": orientation,
                "format": image_format,
                "color_mode": mode,
            },
            "message": "",
        }
    except (OSError, UnidentifiedImageError, ValueError) as exc:
        return {"status": "error", "data": {}, "message": f"Could not read {path.name}: {exc}"}


def load_rgb(path):
    """Load a screenshot as a detached RGB Pillow image."""
    with Image.open(path) as image:
        return image.convert("RGB")


def preprocess_for_ocr(path):
    """Return a contrast-normalized array; fall back to RGB if OpenCV is absent."""
    rgb = np.asarray(load_rgb(path))
    try:
        import cv2

        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        return cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)
    except ImportError:
        return rgb
