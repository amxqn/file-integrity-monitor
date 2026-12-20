import tempfile
import unittest
from pathlib import Path
from fim import build_baseline, check_integrity


class TestFileIntegrityMonitor(unittest.TestCase):
    def test_detects_added_modified_deleted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = root / "a.txt"
            b = root / "b.txt"
            a.write_text("original", encoding="utf-8")
            b.write_text("remove me", encoding="utf-8")

            baseline = build_baseline(root)
            a.write_text("tampered", encoding="utf-8")
            b.unlink()
            (root / "c.txt").write_text("new file", encoding="utf-8")

            diff = check_integrity(root, baseline)
            self.assertEqual(diff["modified"], ["a.txt"])
            self.assertEqual(diff["deleted"], ["b.txt"])
            self.assertEqual(diff["added"], ["c.txt"])


if __name__ == "__main__":
    unittest.main()
