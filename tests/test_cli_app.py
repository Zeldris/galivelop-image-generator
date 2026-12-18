"""0.12.0 step 2: `gimg app install|update|uninstall|status` and the installation line of `gimg doctor`.
Fake network (the default fetch is patched), HOME and the data folders in a temporary folder."""
import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gimg import appinstall, cli, doctor
from tests.test_appinstall import FakeNet


class AppCli(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.data = self.tmp / "data"
        env = {"HOME": str(self.home), "GIMG_DATA_HOME": str(self.data), "GIMG_CONFIG_HOME": str(self.tmp / "config"),
               "GIMG_MODELS_HOME": str(self.tmp / "models")}
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop("XDG_DATA_HOME", None)
        self.net = FakeNet()
        fetch = mock.patch("gimg.appinstall.fetch_url", side_effect=self.net)
        fetch.start()
        self.addCleanup(fetch.stop)

    def run_cli(self, *argv, tty=False, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        fake_in = io.StringIO(stdin)
        fake_in.isatty = lambda: tty
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), mock.patch("sys.stdin", fake_in):
            code = cli.main(list(argv) + ["--lang", "en"])
        return code, out.getvalue(), err.getvalue()

    def installed(self, version="0.12.0"):
        self.net.add(version)
        code, _, err = self.run_cli("app", "install")
        self.assertEqual((code, err), (0, ""))


class Status(AppCli):
    def test_not_installed_offline_says_so_without_failing(self):
        self.net.offline = True
        code, out, err = self.run_cli("app", "status")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("app not installed", out)
        self.assertIn("unknown (no network)", out)

    def test_json_is_the_status_dict_with_published_null_offline(self):
        self.net.offline = True
        code, out, _ = self.run_cli("app", "status", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out), {"installed": False, "version": None, "installedAt": None,
                                           "published": None, "upToDate": None})

    def test_installed_and_up_to_date(self):
        self.installed()
        _, out, _ = self.run_cli("app", "status")
        self.assertIn("version 0.12.0", out)
        self.assertIn("published version: 0.12.0", out)
        self.assertIn("up to date", out)

    def test_outdated_points_to_update(self):
        self.installed()
        self.net.add("0.12.1")
        _, out, _ = self.run_cli("app", "status")
        self.assertIn("published version: 0.12.1", out)
        self.assertIn("gimg app update", out)
        self.assertEqual(json.loads(self.run_cli("app", "status", "--json")[1])["upToDate"], False)


class InstallUpdate(AppCli):
    def test_install_prints_version_folder_and_launcher(self):
        self.net.add("0.12.0")
        code, out, err = self.run_cli("app", "install")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("app 0.12.0 installed in %s" % (self.data / "app"), out)
        self.assertIn("launcher: %s" % (self.home / ".local" / "bin" / "gimg"), out)
        self.assertTrue((self.home / ".local" / "bin" / "gimg").is_file())

    def test_install_a_given_version_json(self):
        self.net.add("0.12.0")
        self.net.add("0.11.9", latest=False)
        code, out, _ = self.run_cli("app", "install", "--version", "0.11.9", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["version"], "0.11.9")

    def test_foreign_launcher_is_reported(self):
        launcher = self.home / ".local" / "bin" / "gimg"
        launcher.parent.mkdir(parents=True)
        launcher.write_text("#!/bin/sh\necho mine\n")
        self.net.add("0.12.0")
        _, out, _ = self.run_cli("app", "install")
        self.assertIn("was not written", out)
        self.assertIn("runs the app directly, without that launcher", out)  # review M6
        self.assertEqual(launcher.read_text(), "#!/bin/sh\necho mine\n")
        self.net.add("0.12.0")
        self.assertTrue(json.loads(self.run_cli("app", "install", "--json")[1])["launcherSkipped"])

    def test_update_to_the_published_one_and_then_nothing_to_do(self):
        self.installed()
        self.net.add("0.12.1")
        _, out, _ = self.run_cli("app", "update")
        self.assertIn("app updated: 0.12.0 -> 0.12.1", out)
        _, out, _ = self.run_cli("app", "update")
        self.assertIn("already up to date (0.12.1)", out)
        self.assertEqual(json.loads(self.run_cli("app", "update", "--json")[1]),
                         {"updated": False, "version": "0.12.1", "previous": None})

    def test_a_running_service_is_asked_to_restart(self):
        # review M9
        self.installed()
        self.net.add("0.12.1")
        with mock.patch("gimg.appinstall.versions_in_use", return_value={"0.12.0"}):
            _, out, _ = self.run_cli("app", "update")
            self.assertIn('stop it ("gimg serve --stop") when the queue is empty so it uses 0.12.1', out)
            self.net.add("0.12.2")
            self.assertTrue(json.loads(self.run_cli("app", "update", "--json")[1])["restartService"])
        self.net.add("0.12.3")
        _, out, _ = self.run_cli("app", "update")
        self.assertNotIn("gimg serve --stop", out)

    def test_install_error_is_the_translated_message_and_exit_1(self):
        self.net.offline = True
        code, out, err = self.run_cli("app", "install")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("could not download", err)
        self.assertIn("offline", err)
        self.assertFalse((self.home / ".local" / "bin" / "gimg").exists())

    def test_error_message_follows_the_language(self):
        self.net.offline = True
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(["app", "install", "--lang", "es"])
        self.assertEqual(code, 1)
        self.assertIn("no se pudo descargar", err.getvalue())

    def test_bad_version_is_app_bad_version(self):
        code, _, err = self.run_cli("app", "install", "--version", "nope")
        self.assertEqual(code, 1)
        self.assertIn('invalid version: "nope"', err)


class Uninstall(AppCli):
    def setUp(self):
        super().setUp()
        self.installed()
        (self.data / "projects" / "p").mkdir(parents=True)
        (self.tmp / "models").mkdir()
        (self.tmp / "models" / "m.gguf").write_text("m")

    def test_without_purge_keeps_data_and_says_so(self):
        code, out, err = self.run_cli("app", "uninstall")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("are kept", out)
        self.assertFalse((self.home / ".local" / "bin" / "gimg").exists())
        self.assertFalse((self.data / "app").exists())
        self.assertTrue((self.data / "projects" / "p").is_dir())
        self.assertTrue((self.tmp / "models" / "m.gguf").is_file())

    def test_purge_without_tty_and_without_yes_is_refused_and_nothing_changes(self):
        code, out, err = self.run_cli("app", "uninstall", "--purge")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("needs explicit confirmation", err)
        self.assertTrue((self.home / ".local" / "bin" / "gimg").is_file())
        self.assertTrue((self.data / "projects" / "p").is_dir())

    def test_purge_with_yes_deletes_the_data_and_only_catalog_files_of_outside_models(self):
        code, out, _ = self.run_cli("app", "uninstall", "--purge", "--yes")
        self.assertEqual(code, 0)
        self.assertIn("deleted", out)
        self.assertFalse(self.data.exists())
        self.assertTrue((self.tmp / "models" / "m.gguf").is_file())  # review G1: not a catalog file

    def test_unsafe_purge_is_refused_with_its_message(self):
        with mock.patch.dict(os.environ, {"GIMG_DATA_HOME": str(self.home / ".local" / "share")}):
            code, out, err = self.run_cli("app", "uninstall", "--purge", "--yes")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("is not deleted, and nothing was", err)
        self.assertTrue((self.home / ".local" / "bin" / "gimg").is_file())

    def test_purge_asks_in_a_terminal_and_the_word_confirms(self):
        with mock.patch("builtins.input", return_value="purge") as ask:
            code, out, err = self.run_cli("app", "uninstall", "--purge", tty=True)
        self.assertEqual(code, 0)
        self.assertIn('Type "purge"', err)  # the prompt goes to stderr, stdout stays for the result
        self.assertNotIn('Type "purge"', out)
        self.assertEqual(ask.call_args[0], ())
        self.assertFalse(self.data.exists())

    def test_json_purge_without_yes_never_asks(self):
        with mock.patch("builtins.input", side_effect=AssertionError("asked")):
            code, out, err = self.run_cli("app", "uninstall", "--purge", "--json", tty=True)
        self.assertEqual(code, 1)
        self.assertIn("needs explicit confirmation", err + out)
        self.assertTrue(self.data.exists())

    def test_purge_in_a_terminal_with_another_answer_is_refused(self):
        with mock.patch("builtins.input", return_value="yes"):
            code, _, err = self.run_cli("app", "uninstall", "--purge", tty=True)
        self.assertEqual(code, 1)
        self.assertIn("needs explicit confirmation", err)
        self.assertTrue((self.data / "projects" / "p").is_dir())

    def test_a_failed_service_probe_shows_its_cause(self):
        with mock.patch.object(appinstall, "versions_in_use", side_effect=OSError(13, "Permission denied", "/run/x")):
            code, out, _ = self.run_cli("app", "uninstall")
        self.assertEqual(code, 0)
        self.assertIn("probe failed: [Errno 13] Permission denied", out)

    def test_json(self):
        code, out, _ = self.run_cli("app", "uninstall", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(sorted(json.loads(out)), ["kept", "removed"])


class DoctorLine(AppCli):
    def check(self):
        return {c.id: c for c in [doctor._installation()]}["install"]

    def test_repository_then_installed(self):
        c = self.check()
        self.assertEqual((c.status, c.key), ("ok", "doctor.install.repo"))
        self.assertIn("from the repository", c.message("en"))
        self.installed()
        c = self.check()
        self.assertEqual((c.status, c.params), ("ok", {"version": "0.12.0"}))
        self.assertIn("app installed, version 0.12.0", c.message("en"))

    def test_it_is_part_of_run_and_never_fails(self):
        with mock.patch.object(doctor, "_launcher", return_value=doctor.Check("launcher", "ok", "doctor.launcher.ok", {"path": "x"})):
            found = {c.id: c for c in doctor.run()}
        self.assertEqual(found["install"].status, "ok")


if __name__ == "__main__":
    unittest.main()
