# PixelAudit UI Refinement Design

Approved visual reference: [`docs/design/pixelaudit-ui-approved.png`](../../design/pixelaudit-ui-approved.png)

## Goal

Refine PixelAudit into an authored, professional visual-QA workbench without changing its analysis pipeline, controls, outputs, or six-image limit.

## Visual Direction

- Use an editorial technical-instrument aesthetic: warm paper-white canvas, dark navy ink, steel-gray rules, cobalt action states, moss-green visible evidence, and burnt-amber uncertainty.
- Use a text-only `PixelAudit` wordmark. Do not add a logo, mascot, AI icon, gradient, glass effect, bento grid, fake metric, or decorative illustration.
- Prefer open sections separated by precise 1px rules over nested rounded cards. Use 4–6px radii and minimal shadow.
- Use a characterful humanist sans heading treatment and compact, highly legible UI text. Respect reduced-motion preferences.

## Desktop Layout

- Add a slim header with the text wordmark, subtitle `Evidence-grounded visual QA for software screenshots.`, and a quiet inline capability line for OCR, VLM configuration, and strict evidence mode.
- Use a 36/64 split: a left control rail and a larger right report workspace, separated by a vertical rule.
- Keep the upload area prominent but compact, and state `PNG, JPG, JPEG, WEBP · Maximum 6 files`.
- Keep the five existing report tabs on a clear baseline with a strong active state.
- Replace the empty report sentence with a text-led `No report yet` state and a compact evidence key for directly visible, OCR-detected, AI-inferred, and uncertain findings.

## Controls and Checkboxes

- Preserve all existing inputs, labels, defaults, and event behavior.
- Render analysis options as six 42–46px full-row click targets with aligned labels and muted descriptions.
- Use custom 18px square checkboxes with 4px radius. Checked state is cobalt with a white check; unchecked state is paper-white with a steel border.
- Use subtle hairlines between rows, an extremely light selected-row tint, and a 2px cobalt left indicator. Do not use toggle switches, pills, shadows, or a card per option.
- Provide a visible 2px keyboard focus ring and maintain native checkbox semantics.

## Responsive and Accessibility Behavior

- Preserve the two-column workbench on desktop and stack header utilities, controls, and report workspace below 760px.
- Prevent horizontal overflow at 390px, allow long option labels to wrap, and keep descriptions readable without collisions.
- Maintain accessible labels, minimum 42px interactive rows, clear focus styles, non-color text labels for status, and sufficient contrast.

## Implementation Boundaries

- Implement with existing Gradio Blocks, component classes/IDs, `gr.HTML`, and CSS in `app.py`; do not add React, JavaScript frameworks, icon packages, fonts, or image assets.
- Derive capability text from current environment configuration without loading OCR or VLM models during page render.
- Do not change OCR, VLM, report generation, upload validation, or public function signatures.

## Verification

- Run the existing Python 3.10 unit suite and application import checks.
- Browser-test upload, analysis, all output tabs, checkbox mouse and keyboard behavior, capability messaging, desktop layout, 390px mobile layout, horizontal overflow, and console errors.
- Compare the final desktop screenshot against the approved concept, checking header, palette, typography, layout proportions, checkbox treatment, tab hierarchy, empty state, and evidence key.
