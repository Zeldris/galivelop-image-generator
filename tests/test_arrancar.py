"""arrancar.sh: which folder variables reach gvig (a stub ``python3`` first on PATH prints them)."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import tests  # noqa: F401  (isolates the environment)

ROOT = Path(__file__).resolve().parent.parent
NAMES = ("GVIG_DATA_HOME", "GVIG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CONFIG_HOME")
STUB = "#!/bin/sh\n" + "".join('echo "%s=${%s-unset}"\n' % (n, n) for n in NAMES)


class ArrancarTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = tmp.name
        stub = Path(tmp.name) / "bin" / "python3"
        stub.parent.mkdir()
        stub.write_text(STUB)
        stub.chmod(0o755)
        self.path = "%s:/usr/bin:/bin" % stub.parent

    def run_with(self, **extra):
        env = {"PATH": self.path, "HOME": self.home}
        env.update(extra)
        proc = subprocess.run(["bash", str(ROOT / "arrancar.sh")], env=env, capture_output=True, text=True,
                              timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return dict(line.split("=", 1) for line in proc.stdout.splitlines())

    def test_nothing_set_passes_nothing(self):
        self.assertEqual(self.run_with(), {n: "unset" for n in NAMES})

    def test_gimg_data_home_becomes_gvig_data_home(self):
        got = self.run_with(GIMG_DATA_HOME="/sd/gimg")
        self.assertEqual((got["GVIG_DATA_HOME"], got["GVIG_CONFIG_HOME"]), ("/sd/gimg", "unset"))

    def test_gvig_data_home_is_kept(self):
        got = self.run_with(GVIG_DATA_HOME="/sd/gvig", GIMG_DATA_HOME="/sd/gimg")
        self.assertEqual(got["GVIG_DATA_HOME"], "/sd/gvig")

    def test_flatpak_xdg_goes_back_to_the_home_bases(self):
        got = self.run_with(XDG_DATA_HOME=self.home + "/.var/app/com.visualstudio.code/data",
                            XDG_CONFIG_HOME=self.home + "/.var/app/com.visualstudio.code/config")
        self.assertEqual(got["XDG_DATA_HOME"], self.home + "/.local/share")
        self.assertEqual(got["XDG_CONFIG_HOME"], self.home + "/.config")
        self.assertEqual((got["GVIG_DATA_HOME"], got["GVIG_CONFIG_HOME"]), ("unset", "unset"))

    def test_flatpak_xdg_is_left_alone_with_an_explicit_folder(self):
        flat = self.home + "/.var/app/x/data"
        got = self.run_with(XDG_DATA_HOME=flat, GVIG_DATA_HOME="/sd/gvig")
        self.assertEqual((got["XDG_DATA_HOME"], got["GVIG_DATA_HOME"]), (flat, "/sd/gvig"))


if __name__ == "__main__":
    unittest.main()
