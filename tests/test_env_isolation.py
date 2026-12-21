import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

import tests  # noqa: F401  (isolates the environment)

ROOT = Path(__file__).resolve().parent.parent


class EnvIsolationTest(unittest.TestCase):
    def test_shell_gvig_vars_do_not_reach_the_tests(self):
        env = dict(os.environ, GIMG_DATA_HOME="/tmp/old", GVIG_CONFIG_HOME="/tmp/x-config", GVIG_DATA_HOME="/tmp/x-data",
                   GVIG_ENGINE="sdcpp", GVIG_AUTOSTART="1")
        code = ("import os, tests; "
                "print(sorted((n, v) for n, v in os.environ.items() if n.startswith(('GVIG_', 'GIMG_'))))")
        out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env,
                             capture_output=True, text=True, check=True).stdout.strip()
        self.assertEqual(out, "[('GVIG_AUTOSTART', '0')]")

    def test_every_test_file_imports_the_tests_package(self):
        # The pre-push runs each file on its own (`unittest discover -s tests -p <file>`): nobody else imports `tests`
        # then, and a test would see the machine's environment and wait for its GPU (2026-12-17).
        bad = [p.name for p in sorted((ROOT / "tests").glob("test_*.py"))
               if not re.search(r"^(import tests\b|from tests\b)", p.read_text(encoding="utf-8"), re.M)]
        self.assertEqual(bad, [], "missing `import tests` (isolates the environment): " + ", ".join(bad))


if __name__ == "__main__":
    unittest.main()
