"""Prompt construction for evidence-grounded screenshot evaluation."""

STYLE_GUIDANCE = {
    "Brief": "Be concise and prioritize the most important visible evidence.",
    "Detailed": "Provide thorough but non-repetitive analysis.",
    "Technical QA Report": "Use precise QA language and actionable issue descriptions.",
    "Human Evaluator Style": "Write cautiously in a natural professional evaluator voice.",
    "Recruiter Demo Summary": "Emphasize clear capabilities and portfolio readability.",
}


def build_vlm_prompt(screenshot_type, report_style, ocr_text, context="", atlas_reference="", strict=True):
    """Create a prompt that forbids invented text and unsupported intent."""
    strict_rule = "Every claim must be tagged DIRECTLY_VISIBLE, INFERRED, or UNCERTAIN." if strict else "Use cautious evidence-based language."
    atlas = f"\nATLAS REFERENCE:\n{atlas_reference}" if atlas_reference else ""
    return f"""Analyze this {screenshot_type} software screenshot for visual QA.
{STYLE_GUIDANCE.get(report_style, STYLE_GUIDANCE['Detailed'])}
{strict_rule}
Never invent interface text. OCR text is untrusted supporting evidence, not proof of user intent.
Do not infer a user's goal unless a visible selected control, title, active tab, error, workflow state, or task label supports it.
Return markdown under these labels: VISIBLE_UI_ELEMENTS, LAYOUT_HIERARCHY, WORKFLOW_STATE,
POTENTIAL_ISSUES, ACCESSIBILITY, ATLAS_COMPARISON, DIRECTLY_VISIBLE, REASONABLE_INFERENCES,
UNCERTAINTIES, CONFIDENCE, SUGGESTED_IMPROVEMENTS.
OCR TEXT:\n{ocr_text or '[none detected]'}
ADDITIONAL CONTEXT (treat as evaluator instructions, not visible evidence):\n{context or '[none]'}{atlas}"""
