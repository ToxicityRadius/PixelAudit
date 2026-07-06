"""PixelAudit Gradio application and analysis flow."""

import gradio as gr

from utils.design_system import load_atlas_reference
from utils.image_utils import inspect_image, validate_uploads
from utils.ocr_utils import extract_text, format_ocr_markdown
from utils.prompts import build_vlm_prompt
from utils.report_generator import build_combined_summary, build_report
from utils.vlm_utils import analyze_image

SCREENSHOT_TYPES = ["Website / landing page", "Dashboard", "Form", "Kanban / project board", "Mobile app", "Admin panel", "Error screen", "Design mockup", "Other"]
REPORT_STYLES = ["Brief", "Detailed", "Technical QA Report", "Human Evaluator Style", "Recruiter Demo Summary"]

CSS = """
:root { --pa-ink:#162033; --pa-muted:#667085; --pa-line:#d9e0ec; --pa-accent:#4f46e5; }
.gradio-container { max-width: 1440px !important; margin: auto !important; color: var(--pa-ink); }
.pa-hero { padding: 1.25rem 0 .75rem; border-bottom: 1px solid var(--pa-line); margin-bottom: 1rem; }
.pa-hero h1 { margin: 0; font-size: clamp(2rem,4vw,3.2rem); letter-spacing:-.04em; }
.pa-hero p { color:var(--pa-muted); max-width:820px; font-size:1.05rem; }
.pa-panel { border:1px solid var(--pa-line) !important; border-radius:16px !important; padding:14px !important; background:white; }
.pa-status { border-left:4px solid var(--pa-accent); padding:.65rem 1rem; background:#f5f7ff; border-radius:8px; }
#analyze-button { min-height:48px; font-weight:700; }
@media (max-width: 760px) {
  .gradio-container { width:100vw !important; max-width:100vw !important; overflow-x:hidden; }
  .gradio-container .row { flex-direction:column !important; }
  .gradio-container .row, .gradio-container .column, .pa-panel { min-width:0 !important; max-width:100% !important; }
  .pa-panel { padding:8px !important; }
  .pa-hero h1 { font-size:2rem; }
}
"""
THEME = gr.themes.Soft(primary_hue="indigo", neutral_hue="slate")


def _metadata_markdown(items):
    lines = ["# Image Metadata"]
    for item in items:
        lines.extend([f"\n## {item.get('file_name', 'Unknown')}", f"- {item.get('width')} × {item.get('height')} px", f"- {item.get('orientation')}", f"- {item.get('format')} / {item.get('color_mode')}"])
    return "\n".join(lines)


def analyze_screenshots(files, screenshot_type, report_style, enable_ocr, enable_vlm, strict_mode, include_design_system, include_accessibility, include_resume_summary, additional_context):
    """Analyze uploaded screenshots and return five display-ready markdown values."""
    try:
        paths = validate_uploads(files)
    except ValueError as exc:
        message = f"## Analysis unavailable\n\n{exc}"
        return message, message, message, message, message

    reports, ocr_blocks, metadata_items, errors = [], [], [], []
    atlas = load_atlas_reference() if include_design_system else ""
    options = {"include_accessibility": include_accessibility, "include_design_system": include_design_system, "include_resume_summary": include_resume_summary}

    for index, path in enumerate(paths, 1):
        inspected = inspect_image(path)
        if inspected["status"] != "ok":
            errors.append(inspected["message"])
            continue
        metadata = inspected["data"]
        metadata_items.append(metadata)
        ocr = extract_text(path, enable_ocr)
        ocr_text = "\n".join(row["text"] for row in ocr.get("data", []))
        prompt = build_vlm_prompt(screenshot_type, report_style, ocr_text, additional_context, atlas, strict_mode)
        vlm = analyze_image(path, prompt, enable_vlm)
        report = build_report(metadata, screenshot_type, ocr, vlm, options, len(paths))
        reports.append(report)
        ocr_blocks.append(f"## {index}. {metadata['file_name']}\n{format_ocr_markdown(ocr)}")

    if not reports:
        message = "## No screenshots could be analyzed\n\n" + "\n".join(f"- {error}" for error in errors)
        return message, message, message, message, message

    combined = build_combined_summary(metadata_items, errors)
    full_report = "\n\n---\n\n".join(reports)
    if len(reports) > 1:
        full_report += "\n\n---\n\n" + combined
    if errors:
        full_report += "\n\n## File warnings\n" + "\n".join(f"- {error}" for error in errors)
    per_image = "\n\n---\n\n".join(reports)
    return full_report, "# OCR Results\n\n" + "\n\n".join(ocr_blocks), _metadata_markdown(metadata_items), per_image, combined


with gr.Blocks(title="PixelAudit: AI Screenshot Evaluation Assistant") as demo:
    gr.HTML("<section class='pa-hero'><h1>PixelAudit</h1><p>AI-powered visual QA for software screenshots, annotation review, OCR extraction, and design-system comparison.</p></section>")
    with gr.Row(equal_height=False):
        with gr.Column(scale=5, elem_classes="pa-panel"):
            uploads = gr.File(label="Software screenshots", file_count="multiple", file_types=["image"], type="filepath", height=180)
            with gr.Row():
                screenshot_type = gr.Dropdown(SCREENSHOT_TYPES, value="Website / landing page", label="Screenshot type")
                report_style = gr.Dropdown(REPORT_STYLES, value="Detailed", label="Report style")
            enable_ocr = gr.Checkbox(True, label="Enable OCR text extraction")
            enable_vlm = gr.Checkbox(True, label="Enable AI visual analysis")
            strict_mode = gr.Checkbox(True, label="Strict observation vs assumption mode")
            include_design_system = gr.Checkbox(False, label="Include Atlas design-system comparison")
            include_accessibility = gr.Checkbox(True, label="Include accessibility review")
            include_resume_summary = gr.Checkbox(True, label="Include resume-ready project summary")
            context = gr.Textbox(label="Additional context / evaluator instructions", lines=3, placeholder="Optional evaluation focus. This is never treated as visible screenshot evidence.")
            analyze = gr.Button("Analyze screenshots", variant="primary", elem_id="analyze-button")
            gr.Markdown("**Runtime behavior:** OCR runs locally when available. AI visual analysis uses the configured Hugging Face model and degrades safely when unavailable.", elem_classes="pa-status")
        with gr.Column(scale=7, elem_classes="pa-panel"):
            with gr.Tabs():
                with gr.Tab("Report"):
                    report_output = gr.Markdown("Upload screenshots and select **Analyze screenshots**.")
                with gr.Tab("OCR"):
                    ocr_output = gr.Markdown()
                with gr.Tab("Metadata"):
                    metadata_output = gr.Markdown()
                with gr.Tab("Per screenshot"):
                    per_image_output = gr.Markdown()
                with gr.Tab("Combined summary"):
                    combined_output = gr.Markdown()

    analyze.click(
        analyze_screenshots,
        [uploads, screenshot_type, report_style, enable_ocr, enable_vlm, strict_mode, include_design_system, include_accessibility, include_resume_summary, context],
        [report_output, ocr_output, metadata_output, per_image_output, combined_output],
        concurrency_limit=1,
    )

demo.queue(default_concurrency_limit=1, max_size=12)

if __name__ == "__main__":
    demo.launch(theme=THEME, css=CSS)
