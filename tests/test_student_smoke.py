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

    def test_digest_binds_offline_replays_to_the_recorded_zip(self):
        from contextlib import redirect_stdout
        import hashlib
        import io
        import json
        from zipfile import ZipFile

        source = b"# Synthetic smoke fixture\n"
        screen = "Range USD,Source mode,Scenario\n8,Original synthetic teaching data,classroom-v1\n" \
                 "7,Original synthetic teaching data,classroom-v1\n"
        launch_steps = []

        def launch(command, *, cwd, env, check, timeout):
            launch_steps.append(command)
            self.assertEqual((cwd / "examples/01_first_bars.py").read_bytes(), source)
            if "--csv" in command:
                (cwd / command[-1]).write_text(screen)

        with tempfile.TemporaryDirectory() as temp:
            archive = Path(temp) / "candidate.zip"
            with ZipFile(archive, "w") as payload:
                payload.writestr("examples/01_first_bars.py", source)
                payload.writestr("CONTENTS.sha256.json", json.dumps({
                    "examples/01_first_bars.py": hashlib.sha256(source).hexdigest(),
                }))
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            with patch.object(subprocess, "run", side_effect=launch), redirect_stdout(io.StringIO()) as log:
                with self.assertRaisesRegex(ValueError, "does not match the expected digest"):
                    smoke.smoke(archive, expected_sha256="0" * 64)
                self.assertEqual(launch_steps, [])
                smoke.smoke(archive, offline_install=True, expected_sha256=digest)

        self.assertEqual(len(launch_steps), 4)
        self.assertIn("--offline", launch_steps[0])
        self.assertNotIn("--practice", launch_steps[2])
        self.assertIn("--practice", launch_steps[3])
        self.assertIn(f"ZIP SHA-256: {digest}", log.getvalue())
