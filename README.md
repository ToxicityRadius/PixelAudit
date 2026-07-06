---
title: PixelAudit
emoji: 🔎
colorFrom: indigo
colorTo: blue
sdk: gradio
sdk_version: 6.19.0
app_file: app.py
python_version: 3.10
pinned: false
---

# PixelAudit: AI Screenshot Evaluation Assistant

PixelAudit is an evidence-grounded visual QA tool for software screenshots. It combines local OCR with optional Hugging Face vision-language inference, then produces structured reports that separate visible observations from inferences and uncertainty.

> GitHub description: AI-powered screenshot evaluation with Gradio, EasyOCR, and Hugging Face vision-language models for visual QA, UI analysis, and evidence-grounded reporting.

## Key features

- Upload and compare up to six website, dashboard, form, mobile, admin, error, mockup, or other screenshots.
- Extract visible English text locally with EasyOCR and confidence labels.
- Analyze layout, hierarchy, workflow signals, UI issues, and accessibility with an optional VLM.
- Generate brief, detailed, technical QA, human evaluator, or recruiter-demo reports.
- Keep directly visible evidence, OCR text, reasonable inferences, and uncertainties distinct.
- Compare screenshots with the included sample Atlas UI Design System Reference.
- Continue with metadata and OCR when AI inference is not configured or fails.

## Screenshots

Add deployed application screenshots here after publishing the Space.

<!-- ![PixelAudit QA Workbench](docs/pixelaudit-workbench.png) -->

## Tech stack

Python, Gradio, Pillow, OpenCV, NumPy, EasyOCR, PyTorch, Transformers, and `huggingface_hub`.

## Architecture

```text
Gradio upload
  → image validation and metadata
  → local OCR (optional)
  → Hugging Face VLM: remote first, local opt-in (optional)
  → deterministic report generator
  → per-image reports and combined comparison
```

`app.py` owns the interface and orchestration. The `utils` package isolates image handling, OCR, VLM inference, prompts, Atlas loading, and report generation. Heavy models are loaded lazily and cached once per process.

## OCR

EasyOCR runs locally on CPU by default. PixelAudit contrast-normalizes screenshots before extraction, preserves detected text unchanged, and marks detections below 60% confidence as low confidence. Set `ENABLE_OCR=false` to disable OCR globally, or clear the OCR checkbox for one analysis.

## Vision-language analysis

The default path uses Hugging Face Inference Providers through `InferenceClient`. Set `HF_TOKEN` and `VLM_MODEL_ID`, then leave `ENABLE_LOCAL_VLM=false`. The selected model must support multimodal chat/image input.

To load a compatible model inside the Space instead, set `ENABLE_LOCAL_VLM=true`. Local inference is intended for upgraded hardware because model downloads and memory use can exceed free CPU Space limits. Any authentication, import, load, timeout, or inference failure is shown as a limitation and does not stop OCR or metadata reporting.

## Atlas comparison

When selected, `atlas_design_system.md` is included as evaluation context. It defines sample typography, spacing, button, form, table, card, alert, accessibility, and layout rules. Comparison is qualitative; PixelAudit does not claim pixel-perfect measurement.

## Run locally

Python 3.10 is the deployment target.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

Open the local URL printed by Gradio. With no VLM environment variables, the interface still runs and explains that VLM analysis is unavailable.

## Environment variables

| Variable | Default | Purpose |
|---|---:|---|
| `HF_TOKEN` | unset | Hugging Face token for hosted inference. Store it as a Space secret. |
| `VLM_MODEL_ID` | unset | Multimodal model ID used by remote or local inference. |
| `ENABLE_LOCAL_VLM` | `false` | Load the configured model locally with Transformers. |
| `ENABLE_OCR` | `true` | Globally enable local EasyOCR. |

Never commit tokens or `.env` files.

## Deploy to Hugging Face Spaces

1. Create a new Space and choose **Gradio**.
2. Push this repository to the Space Git remote.
3. In **Settings → Variables and secrets**, add `VLM_MODEL_ID` as a variable and `HF_TOKEN` as a secret.
4. Keep `ENABLE_LOCAL_VLM=false` for hosted inference. Only enable it after choosing hardware that can load the model.
5. Wait for the Space build, then test OCR-only and VLM-enabled flows.

The YAML block at the top of this README supplies the Space title, SDK, Python version, and entry point.

## Verification

```powershell
python -m unittest -v
python -m compileall app.py utils
```

## Limitations

- OCR may miss small, stylized, low-contrast, or blurry text.
- VLM output may be incorrect and requires human verification.
- PixelAudit does not guarantee WCAG compliance.
- Atlas is a sample design reference, not a real company’s internal design system.
- Evidence separation reduces unsupported claims but cannot fully replace human QA review.
- A screenshot cannot prove hidden interaction behavior, keyboard behavior, semantics, or user intent.
- Remote inference availability, cost, latency, and model support depend on the configured provider and account.

## Future improvements

- Add OCR language selection when multilingual evaluation is needed.
- Add annotated bounding-box overlays when reviewers need spatial OCR evidence.
- Add export files and persistent audit history when the demo becomes a team workflow.
- Add benchmark screenshots and evaluator scoring for model comparison.

## Resume bullet

Built PixelAudit, an AI-powered screenshot evaluation assistant using Python, Gradio, EasyOCR, and Hugging Face vision-language models to extract visible UI text, separate observations from assumptions, identify usability and accessibility concerns, and generate structured visual QA reports.

See [sample_outputs.md](sample_outputs.md) for abbreviated examples.
