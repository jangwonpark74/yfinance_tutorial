import contextlib
import io
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import check_python_style as style


class PythonStyleCheck(unittest.TestCase):
    def test_unchanged_debt_is_reported_but_changed_and_new_files_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copy(Path(style.__file__).with_name("pyproject.toml"), root)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            old = root / "old.py"
            old.write_text("import sys\nx=1\n", encoding="utf-8")
            subprocess.run(["git", "add", "old.py"], cwd=root, check=True)
            self.assertEqual(style.python_files(root), [Path("old.py")])
            issue = style.inspect(root, style.python_files(root))
            self.assertEqual(set(issue["old.py"]), {"ruff", "black"})
            baseline = {
                "old.py": {"sha256": style.file_digest(old), "tools": ["ruff", "black"]}
            }

            def counts(strict=False):
                with contextlib.redirect_stderr(io.StringIO()):
                    return style.report(root, issue, baseline, strict=strict)

            self.assertEqual(counts(), (1, 0))
            self.assertEqual(counts(strict=True), (0, 1))
            old.write_text("import sys\nx=2\n", encoding="utf-8")
            new = root / "new source.py"
            new.write_text("y=2\n", encoding="utf-8")
            issue = style.inspect(root, style.python_files(root))
            self.assertEqual(counts(), (0, 2))
            old.write_text("x = 2\n", encoding="utf-8")
            new.write_text("y = 2\n", encoding="utf-8")
            issue = style.inspect(root, style.python_files(root))
            self.assertEqual(counts(), (0, 0))


if __name__ == "__main__":
    unittest.main()
