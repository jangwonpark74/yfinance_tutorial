"""Unit checks for the source-side student ZIP release smoke test."""

from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from student_edition import smoke


class StudentSmoke(unittest.TestCase):
    def test_first_lab_checks_provenance_and_expected_result(self):
        header = "Range USD,Source mode,Scenario\n"
        original = "8,Original synthetic teaching data,classroom-v1\n"
        second = "7,Original synthetic teaching data,classroom-v1\n"
        with tempfile.TemporaryDirectory() as temp:
            check = Path(temp) / "first.csv"
            check.write_text(header + original + second)
            smoke.check_first_lab(check)
            check.write_text(header + original.replace("8,", "9,") + second)
            with self.assertRaisesRegex(ValueError, "range of"):
                smoke.check_first_lab(check)
            check.write_text(header + original + second.replace("classroom-v1", "old"))
            with self.assertRaisesRegex(ValueError, "synthetic classroom"):
                smoke.check_first_lab(check)

    def test_invalid_zip_fails_before_installing_or_running_anything(self):
        with tempfile.TemporaryDirectory() as temp:
            archive = Path(temp) / "invalid.zip"
            archive.write_bytes(b"not a ZIP")
            with patch.object(subprocess, "run") as launch:
                with self.assertRaises(smoke.BadZipFile):
                    smoke.smoke(archive)
                launch.assert_not_called()
