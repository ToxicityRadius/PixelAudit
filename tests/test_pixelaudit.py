import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from utils.image_utils import inspect_image, validate_uploads
from utils.ocr_utils import format_ocr_markdown
from utils import ocr_utils
from utils.report_generator import build_combined_summary, build_report, parse_analysis


class PixelAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.image_path = Path(self.temp_dir.name) / "dashboard.png"
        Image.new("RGB", (1200, 800), "white").save(self.image_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_image_metadata_reports_orientation(self):
        metadata = inspect_image(self.image_path)
        self.assertEqual(metadata["status"], "ok")
        self.assertEqual(metadata["data"]["orientation"], "Landscape")
        self.assertEqual(metadata["data"]["width"], 1200)

    def test_corrupt_image_returns_error(self):
        bad = Path(self.temp_dir.name) / "bad.png"
        bad.write_text("not an image", encoding="utf-8")
        self.assertEqual(inspect_image(bad)["status"], "error")

    def test_upload_limit_is_six(self):
        with self.assertRaisesRegex(ValueError, "up to 6"):
            validate_uploads([str(self.image_path)] * 7)

    def test_ocr_markdown_labels_low_confidence(self):
        result = {"status": "ok", "data": [{"text": "Submit", "confidence": 0.42}]}
        self.assertIn("low confidence", format_ocr_markdown(result).lower())

    def test_easyocr_reader_disables_console_progress(self):
        ocr_utils._reader.cache_clear()
        with patch.dict("sys.modules", {"easyocr": type("FakeEasyOCR", (), {"Reader": unittest.mock.Mock(return_value=object())})}):
            ocr_utils._reader()
            __import__("sys").modules["easyocr"].Reader.assert_called_once_with(["en"], gpu=False, verbose=False)
        ocr_utils._reader.cache_clear()

    def test_report_has_required_sections_and_uncertainty(self):
        report = build_report(
            metadata={"file_name": "dashboard.png", "width": 1200, "height": 800, "orientation": "Landscape"},
            screenshot_type="Dashboard",
            ocr_result={"status": "unavailable", "data": [], "message": "OCR unavailable"},
            vlm_result={"status": "unavailable", "data": {}, "message": "VLM unavailable"},
            options={"include_accessibility": True, "include_design_system": False, "include_resume_summary": True},
        )
        for heading in range(1, 13):
            self.assertIn(f"## {heading}.", report)
        self.assertIn("VLM unavailable", report)

    def test_combined_summary_does_not_assume_shared_workflow(self):
        summary = build_combined_summary([{"file_name": "one.png"}, {"file_name": "two.png"}], [])
        self.assertIn("not assumed", summary.lower())

    def test_vlm_sections_are_split_without_inventing_missing_content(self):
        parsed = parse_analysis("VISIBLE_UI_ELEMENTS:\n- Search bar\nUNCERTAINTIES:\n- Button state unclear")
        self.assertEqual(parsed["VISIBLE_UI_ELEMENTS"], "- Search bar")
        self.assertEqual(parsed["UNCERTAINTIES"], "- Button state unclear")
        self.assertNotIn("WORKFLOW_STATE", parsed)


if __name__ == "__main__":
    unittest.main()
