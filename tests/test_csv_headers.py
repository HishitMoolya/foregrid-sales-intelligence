import tempfile
import unittest
from pathlib import Path

from app.ingestion import _read_frame


class HeaderTest(unittest.TestCase):
    def test_repeated_columns_before_suffixing(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sales.csv"
            path.write_text('\ufeff\nDate,"Units","Units"\n2025-01-01,3,5\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate column"):
                _read_frame(path)
            path.write_text('Date,"Units, net",Units\n2025-01-01,3,5\n', encoding="utf-8")
            self.assertEqual(list(_read_frame(path)), ["Date", "Units, net", "Units"])
