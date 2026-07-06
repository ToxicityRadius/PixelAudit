# PixelAudit Sample Outputs

These abbreviated examples demonstrate report shape and fallback language. They are documentation samples, not claims about an uploaded image.

## Example 1: Single dashboard screenshot

# PixelAudit Report

## 1. Screenshot Overview
- **File:** `sales-dashboard.png`
- **Dimensions:** 1440 × 900
- **Orientation:** Landscape
- **Screenshots analyzed:** 1
- **Selected type:** Dashboard

## 2. OCR-Detected Text
- `Revenue` — confidence: 98%
- `Export` — confidence: 94%
- `Q4` — low confidence: 57%

## 3. Visible UI Elements
Directly visible: a left navigation rail, a page heading, metric cards, a chart region, and an Export button.

## 4. Layout and Visual Hierarchy
The page heading and primary metrics have stronger visual emphasis than supporting labels. Exact spacing values require manual measurement.

## 5. Workflow / State Analysis
The `Q4` label may indicate a selected period only if its control is visibly highlighted; OCR text alone does not prove selection.

## 6. Potential UI / UX Issues
One chart legend appears small relative to surrounding body text. Confirm at the source viewport before treating this as a defect.

## 7. Accessibility Review
Small chart labels may be difficult to read. Keyboard behavior, semantic labels, and exact contrast ratios cannot be verified from a screenshot.

## 8. Atlas UI Design System Comparison
- **Possible match:** primary action is visually distinct.
- **Possible mismatch:** some supporting text may fall below the Atlas 12px–14px caption range.
- **Uncertain:** measured spacing and contrast ratios.

## 9. Observation vs Assumption

### Directly Visible
A navigation rail, metric cards, chart area, and labelled Export control are visible.

### AI-Inferred but Reasonable
The screen appears to summarize business metrics because multiple labelled values are grouped above a chart.

### Assumptions / Uncertainties
The user’s goal, live data state, interaction behavior, and selected period are unconfirmed.

## 10. Confidence Notes
High confidence in image dimensions and clear OCR detections. Smaller text and inferred component purpose require verification.

## 11. Suggested Improvements
Increase small chart-label size and verify text contrast with source design tokens.

## 12. Resume Project Summary
Built PixelAudit to combine OCR and vision-language analysis for evidence-grounded screenshot QA reporting.

## Example 2: Multiple screenshots

# Combined Screenshot Summary

Compared: `board-a.png`, `board-b.png`, and `board-c.png`.

The screenshots are **not assumed** to belong to the same workflow without visible supporting evidence.

## Repeated findings
- Similar navigation placement is visible in all three images.
- Small secondary labels appear repeatedly; exact size and contrast require source inspection.

## Consistency
Card geometry appears broadly consistent. Different active-state colors may reflect distinct states rather than a design inconsistency.

## Fallback examples

- **OCR unavailable:** `OCR unavailable: EasyOCR could not be imported. Image metadata and configured VLM analysis remain available.`
- **No text:** `No text was detected.`
- **VLM unconfigured:** `VLM unavailable: set VLM_MODEL_ID and HF_TOKEN, or enable a local model.`
- **VLM failure:** `VLM unavailable: the configured provider timed out. OCR and metadata results are still shown.`
