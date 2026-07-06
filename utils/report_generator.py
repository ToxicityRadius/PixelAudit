"""Deterministic markdown report assembly."""

import re

from .ocr_utils import format_ocr_markdown

SECTIONS = [
    "Screenshot Overview", "OCR-Detected Text", "Visible UI Elements", "Layout and Visual Hierarchy",
    "Workflow / State Analysis", "Potential UI / UX Issues", "Accessibility Review",
    "Atlas UI Design System Comparison", "Observation vs Assumption", "Confidence Notes",
    "Suggested Improvements", "Resume Project Summary",
]


LABELS = ("VISIBLE_UI_ELEMENTS", "LAYOUT_HIERARCHY", "WORKFLOW_STATE", "POTENTIAL_ISSUES", "ACCESSIBILITY", "ATLAS_COMPARISON", "DIRECTLY_VISIBLE", "REASONABLE_INFERENCES", "UNCERTAINTIES", "CONFIDENCE", "SUGGESTED_IMPROVEMENTS")


def parse_analysis(text):
    """Split labelled VLM markdown without fabricating absent sections."""
    if not text:
        return {}
    pattern = rf"(?m)^\s*(?:#+\s*)?({'|'.join(LABELS)})\s*:\s*"
    matches = list(re.finditer(pattern, text))
    return {match.group(1): text[match.end(): matches[index + 1].start() if index + 1 < len(matches) else len(text)].strip() for index, match in enumerate(matches)}


def _section(parsed, label, fallback):
    return parsed.get(label) or fallback


def build_report(metadata, screenshot_type, ocr_result, vlm_result, options, screenshot_count=1):
    """Build all required report sections even when optional AI is unavailable."""
    name = metadata.get("file_name", "Unknown file")
    overview = (f"- **File:** {name}\n- **Dimensions:** {metadata.get('width', '?')} × {metadata.get('height', '?')}\n"
                f"- **Orientation:** {metadata.get('orientation', 'Unknown')}\n- **Screenshots analyzed:** {screenshot_count}\n"
                f"- **Selected type:** {screenshot_type}")
    raw_analysis = (vlm_result.get("data") or {}).get("analysis", "")
    parsed = parse_analysis(raw_analysis)
    fallback = vlm_result.get("message") or "The configured VLM returned no evidence for this section."
    accessibility = _section(parsed, "ACCESSIBILITY", fallback) if options.get("include_accessibility") else "Accessibility review was not requested."
    atlas = _section(parsed, "ATLAS_COMPARISON", fallback) if options.get("include_design_system") else "Atlas comparison was not requested."
    resume = ("Built PixelAudit, an AI-powered screenshot evaluation assistant using Python, Gradio, OCR, and vision-language models to extract visible text, separate observations from assumptions, identify UI issues, and generate structured visual QA reports." if options.get("include_resume_summary") else "Resume summary was not requested.")
    uncertainty = (f"### Directly Visible\n{_section(parsed, 'DIRECTLY_VISIBLE', fallback)}\n\n"
                   f"### AI-Inferred but Reasonable\n{_section(parsed, 'REASONABLE_INFERENCES', 'No reasonable inference was returned.')}\n\n"
                   f"### Assumptions / Uncertainties\n{_section(parsed, 'UNCERTAINTIES', 'Items not supported by visible evidence remain unconfirmed.')}")
    bodies = [overview, format_ocr_markdown(ocr_result), _section(parsed, "VISIBLE_UI_ELEMENTS", fallback),
              _section(parsed, "LAYOUT_HIERARCHY", fallback), _section(parsed, "WORKFLOW_STATE", fallback),
              _section(parsed, "POTENTIAL_ISSUES", fallback), accessibility, atlas, uncertainty,
              _section(parsed, "CONFIDENCE", "OCR confidence depends on text size and image quality. VLM findings require human verification."),
              _section(parsed, "SUGGESTED_IMPROVEMENTS", fallback), resume]
    return "# PixelAudit Report\n\n" + "\n\n".join(f"## {index}. {title}\n{body}" for index, (title, body) in enumerate(zip(SECTIONS, bodies), 1))


def build_combined_summary(metadata_items, issues):
    """Summarize multiple screenshots without asserting workflow continuity."""
    if len(metadata_items) < 2:
        return "A combined comparison requires at least two screenshots."
    names = ", ".join(item.get("file_name", "unnamed") for item in metadata_items)
    issue_text = "\n".join(f"- {issue}" for issue in sorted(set(issues))) if issues else "- No repeated issue was confirmed."
    return f"# Combined Screenshot Summary\n\nCompared: {names}.\n\nThe screenshots are **not assumed** to belong to the same workflow without visible supporting evidence.\n\n## Repeated findings\n{issue_text}\n\n## Consistency\nLayout consistency requires manual verification alongside the per-screenshot reports."
