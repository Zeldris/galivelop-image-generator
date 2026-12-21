"""The gimg -> gvig folder move (0.15.0, gvig/migrate.py) and the fallback of `paths` to the old folders."""
import fcntl
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import tests  # noqa: F401  (isolates the environment)
from gvig import doctor, migrate, paths

ROOT = Path(__file__).resolve().parent.parent


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.share, self.conf = self.home / ".local" / "share", self.home / ".config"
        env = {k: "" for k in ("GVIG_CONFIG_HOME", "GVIG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME")}
        env["HOME"] = str(self.home)
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.refresh = mock.patch("gvig.appinstall.refresh_user_files", return_value=None)
        self.refreshed = self.refresh.start()
        self.addCleanup(self.refresh.stop)

    def old_data(self, entries=()):
        old = self.share / "gimg"
        (old / "projects" / "p").mkdir(parents=True)
        (old / "projects" / "p" / "a.png").write_bytes(b"png")
        (old / "queue.json").write_text(json.dumps({"nextId": 9, "entries": list(entries)}))
        return old

    def old_config(self):
        old = self.conf / "gimg"
        old.mkdir(parents=True)
        (old / "config.json").write_text("{}")
        return old

    def status(self, report, folder):
        return [(i["status"], i["reason"]) for i in report if i["folder"] == folder][0]

    def hold(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(str(path), os.O_RDWR | os.O_CREAT, 0o600)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)


class PathsFallbackTests(Base):
    def test_new_defaults_are_gvig(self):
        self.assertEqual(paths.data_dir(), self.share / "gvig")
        self.assertEqual(paths.config_dir(), self.conf / "gvig")

    def test_the_old_folder_is_used_until_migrated(self):
        self.old_data()
        self.old_config()
        self.assertEqual(paths.data_dir(), self.share / "gimg")
        self.assertEqual(paths.config_dir(), self.conf / "gimg")
        (self.share / "gvig").mkdir()
        self.assertEqual(paths.data_dir(), self.share / "gvig")

    def test_xdg_base_is_honoured_for_both_names(self):
        os.environ["XDG_DATA_HOME"] = str(self.home / "x")
        (self.home / "x" / "gimg").mkdir(parents=True)
        self.assertEqual(paths.data_dir(), self.home / "x" / "gimg")


class MigrateTests(Base):
    def test_moves_and_leaves_a_working_link(self):
        old_data, old_conf = self.old_data(), self.old_config()
        report = migrate.run()
        self.assertEqual(self.status(report, "data"), ("migrated", None))
        self.assertEqual(self.status(report, "config"), ("migrated", None))
        new = self.share / "gvig"
        self.assertTrue(new.is_dir() and not new.is_symlink())
        self.assertTrue(old_data.is_symlink())
        self.assertEqual(os.readlink(old_data), str(new))
        self.assertEqual((old_data / "projects" / "p" / "a.png").read_bytes(), b"png")  # through the old name
        self.assertTrue((old_conf / "config.json").is_file())
        self.assertFalse((new / migrate.MARKER).exists())
        self.assertEqual(paths.data_dir(), new)
        self.assertEqual(paths.config_dir(), self.conf / "gvig")
        self.refreshed.assert_called_once_with(None)

    def test_repeat_does_nothing(self):
        self.old_data()
        migrate.run()
        self.refreshed.reset_mock()
        report = migrate.run()
        self.assertEqual([i["status"] for i in report], ["already", "already"])
        self.refreshed.assert_not_called()

    def test_never_overwrites_an_existing_new_folder(self):
        old = self.old_data()
        new = self.share / "gvig"
        new.mkdir()
        (new / "mine.txt").write_text("keep")
        self.assertEqual(self.status(migrate.run(), "data"), ("conflict", None))
        self.assertEqual((new / "mine.txt").read_text(), "keep")
        self.assertTrue(old.is_dir() and not old.is_symlink())
        self.assertTrue((old / "projects" / "p" / "a.png").is_file())

    def test_not_with_a_running_entry(self):
        old = self.old_data([{"id": 1, "state": "running"}])
        self.assertEqual(self.status(migrate.run(), "data"), ("busy", "running"))
        self.assertEqual(self.status(migrate.run(), "config"), ("already", None))  # no config folder
        self.assertTrue(old.is_dir() and not old.is_symlink())
        self.assertFalse((self.share / "gvig").exists())
        self.assertFalse((old / migrate.MARKER).exists())

    def test_not_with_a_live_worker(self):
        old = self.old_data()
        self.old_config()
        self.hold(old / "worker.lock")
        report = migrate.run()
        self.assertEqual(self.status(report, "data"), ("busy", "worker"))
        self.assertEqual(self.status(report, "config"), ("busy", "worker"))  # config waits with data
        self.assertFalse((self.share / "gvig").exists() or (self.conf / "gvig").exists())

    def test_not_with_a_live_service(self):
        old = self.old_data()
        self.hold(old / "serve.lock")
        self.assertEqual(self.status(migrate.run(), "data"), ("busy", "service"))
        self.assertTrue(old.is_dir() and not old.is_symlink())

    def test_an_unreadable_state_counts_as_busy(self):
        old = self.old_data()
        (old / "worker.lock").mkdir()
        self.assertEqual(self.status(migrate.run(), "data"), ("busy", "unknown"))
        (old / "worker.lock").rmdir()
        (old / "queue.json").write_text("{not json")
        self.assertEqual(self.status(migrate.run(), "data"), ("busy", "unknown"))

    def test_explicit_folder_is_never_touched(self):
        old = self.old_data()
        os.environ["GVIG_DATA_HOME"] = str(old)
        self.assertEqual([i["folder"] for i in migrate.run()], ["config"])
        self.assertTrue(old.is_dir() and not old.is_symlink())
        self.assertEqual(paths.data_dir(), old)

    def test_a_failed_rename_changes_nothing(self):
        old = self.old_data()
        with mock.patch("os.rename", side_effect=OSError(18, "Invalid cross-device link")):
            status, reason = self.status(migrate.run(), "data")
        self.assertEqual(status, "failed")
        self.assertIn("cross-device", reason)
        self.assertTrue(old.is_dir() and not old.is_symlink())
        self.assertFalse((old / migrate.MARKER).exists())
        self.refreshed.assert_not_called()

    def test_crash_between_rename_and_link_is_recovered_only_with_the_marker(self):
        old = self.old_data()
        with mock.patch("os.symlink", side_effect=OSError(5, "crash")):
            self.assertEqual(self.status(migrate.run(), "data")[0], "failed")
        new = self.share / "gvig"
        self.assertTrue((new / migrate.MARKER).is_file() and not os.path.lexists(old))
        self.assertEqual(self.status(migrate.run(), "data"), ("migrated", None))
        self.assertTrue(old.is_symlink() and not (new / migrate.MARKER).exists())
        # without the marker an absent old name is left alone (the person removed the link)
        old.unlink()
        self.assertEqual(self.status(migrate.run(), "data"), ("already", None))
        self.assertFalse(os.path.lexists(old))

    def test_a_refresh_error_is_reported_not_raised(self):
        self.old_data()
        self.refreshed.side_effect = OSError("no launcher")
        item = [i for i in migrate.run() if i["folder"] == "data"][0]
        self.assertEqual((item["status"], item["refresh"]), ("migrated", "no launcher"))

    def sd_link(self):
        self.share.mkdir(parents=True)
        old = self.share / "gimg"
        os.symlink(str(self.home / "sdcard" / "gimg"), str(old))  # the card is not mounted
        return old

    def test_an_old_link_to_an_unmounted_card_is_kept_and_nothing_is_created(self):
        old = self.sd_link()
        self.assertEqual(paths.data_dir(), old)  # fails on it as 0.14 did, never an empty gvig
        status, reason = self.status(migrate.run(), "data")
        self.assertEqual(status, "failed")
        self.assertIn("is not there", reason)
        self.assertIn(str(self.home / "sdcard" / "gimg"), reason)
        self.assertFalse(os.path.lexists(self.share / "gvig"))
        self.assertTrue(old.is_symlink())
        self.assertEqual([i["state"] for i in migrate.plan() if i["folder"] == "data"], ["unavailable"])

    def test_a_folder_recreated_during_the_move_is_kept_with_the_marker(self):
        old = self.old_data()
        real = os.symlink

        def racing(src, dst):
            os.mkdir(dst)  # a `queue add` that resolved the old path before the move
            (Path(dst) / "queue.json").write_text("{}")
            return real(src, dst)

        with mock.patch("os.symlink", side_effect=racing):
            status, reason = self.status(migrate.run(), "data")
        new = self.share / "gvig"
        self.assertEqual(status, "failed")
        self.assertIn("created during the move", reason)
        self.assertIn(str(old), reason)
        self.assertIn(str(new), reason)
        self.assertTrue(old.is_dir() and not old.is_symlink())
        self.assertEqual((old / "queue.json").read_text(), "{}")
        self.assertTrue((new / "projects" / "p" / "a.png").is_file())
        self.assertTrue((new / migrate.MARKER).is_file())
        self.refreshed.assert_not_called()


class DoctorTests(Base):
    def checks(self):
        return {c.id: c for c in doctor._migration()}

    def test_unavailable_and_raced_are_named(self):
        old = self.share / "gimg"
        self.share.mkdir(parents=True)
        os.symlink(str(self.home / "sdcard"), str(old))
        check = self.checks()["migration:data"]
        self.assertEqual((check.status, check.key), (doctor.WARN, "doctor.migration.unavailable"))
        self.assertIn(str(old), check.message("en"))
        old.unlink()
        new = self.share / "gvig"
        (new).mkdir()
        (new / migrate.MARKER).write_text("gimg -> gvig\n")
        old.mkdir()
        check = self.checks()["migration:data"]
        self.assertEqual(check.key, "doctor.migration.conflict_raced")
        self.assertIn("during the move", check.message("en"))

    def test_flatpak_advice_follows_the_folder_a_normal_terminal_uses(self):
        self.old_data()
        os.environ["XDG_DATA_HOME"] = str(self.home / ".var" / "app" / "x" / "data")

        def advice():
            return [c for c in doctor._folders() if c.id == "flatpak"][0].fix("en")
        self.assertIn('GVIG_DATA_HOME="$HOME/.local/share/gimg"', advice())  # not moved yet: never split the data
        (self.share / "gvig").mkdir()
        self.assertIn('GVIG_DATA_HOME="$HOME/.local/share/gvig"', advice())

    def test_pending_busy_and_conflict(self):
        old = self.old_data()
        check = self.checks()["migration:data"]
        self.assertEqual((check.status, check.key), (doctor.WARN, "doctor.migration.pending"))
        self.assertIn("gvig ui", check.fix("en"))
        self.hold(old / "worker.lock")
        check = self.checks()["migration:data"]
        self.assertEqual(check.key, "doctor.migration.busy_worker")
        self.assertIn("a worker is alive", check.message("en"))
        (self.share / "gvig").mkdir()
        check = self.checks()["migration:data"]
        self.assertEqual(check.key, "doctor.migration.conflict")
        self.assertIn(str(old), check.fix("en"))
        self.assertIn(str(self.share / "gvig"), check.fix("en"))
        self.assertTrue(old.is_dir() and not old.is_symlink())  # doctor changes nothing

    def test_nothing_to_say_when_nothing_to_move(self):
        self.assertEqual(self.checks(), {})


class CliTests(Base):
    def gvig(self, *args):
        return subprocess.run([sys.executable, "-m", "gvig", "--lang", "en", *args], cwd=str(ROOT),
                              capture_output=True, text=True, timeout=120)

    def test_ui_migrates_and_says_so_on_stderr(self):
        self.old_data()
        proc = self.gvig("ui", "--no-browser", "--json")  # no autostart in the tests: it fails after migrating
        self.assertTrue((self.share / "gimg").is_symlink())
        self.assertIn("folder moved:", proc.stderr)
        self.assertNotIn("folder moved", proc.stdout)

    def test_ui_with_work_in_progress_warns_and_keeps_the_old_folder(self):
        self.old_data([{"id": 1, "state": "running"}])
        proc = self.gvig("ui", "--no-browser")
        self.assertIn("the queue has a running entry", proc.stderr)
        self.assertFalse((self.share / "gvig").exists())

    def test_other_commands_never_migrate(self):
        old = self.old_data()
        self.gvig("serve", "--status")
        self.gvig("doctor")
        self.assertTrue(old.is_dir() and not old.is_symlink())
        self.assertFalse((self.share / "gvig").exists())


if __name__ == "__main__":
    unittest.main()
