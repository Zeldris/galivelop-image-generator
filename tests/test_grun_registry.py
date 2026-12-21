"""GR.3: the service registers itself in the machine registry and `gvig doctor` checks `grun`.

Cases: registry present with the real port while serving, absent after a normal stop and after the second signal
(`os._exit`); a state folder that cannot be written does not stop the service; doctor with the GPU free, held by a
process with a record, held without one, a broken ``resources.json`` and a diagnosis that raises."""
import tests  # noqa: F401  (isolates the environment)

import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request
from pathlib import Path
from unittest import mock

from gvig import doctor, paths
from gvig._vendor.grun import errors as grun_errors
from gvig._vendor.grun import machine_lock
from gvig._vendor.grun import paths as grun_paths
from gvig._vendor.grun import registry

ROOT = Path(__file__).resolve().parent.parent
HOLD = ("import sys, time\n"
        "from gvig._vendor.grun import machine_lock\n"
        "with machine_lock.hold(app='other', entry=7):\n"
        "    print('held', flush=True); time.sleep(60)\n")
HOLD_QUIET = ("import fcntl, os, sys, time\n"
              "fd = os.open(sys.argv[1], os.O_RDWR | os.O_CREAT, 0o600)\n"
              "fcntl.flock(fd, fcntl.LOCK_EX)\n"
              "print('held', flush=True); time.sleep(60)\n")


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.env = dict(os.environ, GVIG_CONFIG_HOME=str(self.tmp / "config"), GVIG_DATA_HOME=str(self.tmp / "data"),
                        GALIVELOP_STATE_HOME=str(self.tmp / "state"),
                        GVIG_ENGINE="fake", GVIG_SERVE_IDLE_S="0", GVIG_AUTOSTART="0", PYTHONPATH=str(ROOT))
        patcher = mock.patch.dict(os.environ, {k: self.env[k] for k in ("GVIG_CONFIG_HOME", "GVIG_DATA_HOME", "GALIVELOP_STATE_HOME")})
        patcher.start()
        self.addCleanup(patcher.stop)

    def spawn(self, args, env=None, **kw):
        proc = subprocess.Popen(args, cwd=ROOT, env=env or self.env, stdout=subprocess.PIPE, text=True, **kw)
        self.addCleanup(proc.stdout.close)
        self.addCleanup(lambda: (proc.poll() is None) and (proc.kill(), proc.wait()))
        return proc

    def serve(self, env=None):
        proc = self.spawn([sys.executable, "-m", "gvig", "--lang", "en", "serve", "--port", "0"], env)
        line = proc.stdout.readline()
        self.assertIn("Service at http://127.0.0.1:", line)
        return proc, int(line.rsplit(":", 1)[1].split()[0].strip("/"))


class ServiceRegistryTests(Base):
    def record(self, pid):
        path = registry.apps_dir() / ("gvig-%d.json" % pid)
        return json.loads(path.read_text()) if path.exists() else None

    def test_registered_with_the_bound_port_while_serving_and_gone_after_stopping(self):
        proc, port = self.serve()
        self.assertTrue(port > 0)
        record = self.record(proc.pid)
        self.assertEqual((record["app"], record["port"], record["roles"]), ("gvig", port, ["server"]))
        self.assertEqual(record.get("data"), str(paths.data_dir()))
        proc.send_signal(signal.SIGTERM)
        self.assertEqual(proc.wait(timeout=15), 0)
        self.assertIsNone(self.record(proc.pid))

    def test_the_second_signal_removes_the_record_before_leaving(self):
        proc, _ = self.serve()
        self.assertIsNotNone(self.record(proc.pid))
        os.kill(proc.pid, signal.SIGSTOP)  # both signals wait for the process and arrive together
        os.kill(proc.pid, signal.SIGTERM)
        os.kill(proc.pid, signal.SIGINT)
        os.kill(proc.pid, signal.SIGCONT)
        self.assertEqual(proc.wait(timeout=15), 130)
        self.assertIsNone(self.record(proc.pid))

    def test_a_state_folder_that_cannot_be_written_does_not_stop_the_service(self):
        blocker = self.tmp / "state-is-a-file"
        blocker.write_text("x")
        proc, port = self.serve(dict(self.env, GALIVELOP_STATE_HOME=str(blocker)))
        with urllib.request.urlopen("http://127.0.0.1:%d/api/health" % port, timeout=5) as resp:
            self.assertTrue(json.loads(resp.read())["ok"])
        proc.send_signal(signal.SIGTERM)
        self.assertEqual(proc.wait(timeout=15), 0)


class DoctorGrunTests(Base):
    def holder(self, script, *args):
        proc = self.spawn([sys.executable, "-c", script, *args])
        self.assertEqual(proc.stdout.readline().strip(), "held")
        return proc

    def test_free_gpu_is_ok(self):
        found = doctor._grun(doctor.FAIL)
        self.assertEqual([(c.id, c.status, c.key) for c in found], [("grun", doctor.OK, "doctor.grun.free")])

    def test_gpu_held_by_another_process_with_a_record_is_ok_and_names_it(self):
        proc = self.holder(HOLD)
        found = doctor._grun(doctor.FAIL)
        self.assertEqual([(c.id, c.status) for c in found], [("grun", doctor.OK)])
        text = found[0].message("en")
        self.assertIn("other", text)
        self.assertIn("entry 7", text)
        self.assertIn("pid %d" % proc.pid, text)

    def test_gpu_held_without_a_record_is_a_warning_and_has_no_ok_line(self):
        grun_paths.state_dir().mkdir(parents=True, exist_ok=True)
        self.holder(HOLD_QUIET, str(grun_paths.machine_lock_path()))
        found = doctor._grun(doctor.FAIL)
        self.assertEqual([(c.id, c.status) for c in found], [("grun:doctor.machine_holder_unknown", doctor.WARN)])
        self.assertIn("no", found[0].message("en"))

    def blocked(self, path, key="doctor.grun.lock_denied"):
        """`doctor` says the lock cannot be opened because of `path`, agrees with `grun` and creates nothing."""
        before = sorted(self.tmp.rglob("*"))
        for bad in (doctor.FAIL, doctor.WARN):
            found = doctor._grun(bad)
            self.assertEqual([(c.id, c.status, c.key) for c in found], [("grun:lock", bad, key)])
        self.assertEqual(sorted(self.tmp.rglob("*")), before)
        for lang in ("es", "en"):
            self.assertIn(str(path), found[0].message(lang))
            self.assertIn(str(path), found[0].fix(lang))
        with self.assertRaises(grun_errors.GrunError) as caught, machine_lock.hold():
            pass
        self.assertEqual(caught.exception.code, "machine_lock.unavailable")

    def deny(self, path, mode):
        path.chmod(mode)
        self.addCleanup(path.chmod, 0o700)
        if os.access(path, os.W_OK):
            self.skipTest("permissions are not enforced (root)")

    def test_a_state_folder_without_write_permission_is_bad(self):
        grun_paths.state_dir().mkdir()
        self.deny(grun_paths.state_dir(), 0o500)
        self.blocked(grun_paths.state_dir())

    def test_a_state_folder_that_cannot_be_entered_is_bad(self):
        grun_paths.state_dir().mkdir()
        grun_paths.machine_lock_path().touch()
        self.deny(grun_paths.state_dir(), 0o000)
        with mock.patch.object(doctor.grun_doctor, "diagnose", return_value={
                "machine": {"busy": None, "holder": None}, "warnings": [],
                "problems": [{"code": "doctor.machine_busy_undetermined", "params": {"path": "x"}}]}):
            found = doctor._grun(doctor.FAIL)
        self.assertEqual([(c.id, c.params["path"]) for c in found], [("grun:lock", str(grun_paths.state_dir()))])

    def test_a_missing_state_folder_that_cannot_be_created_is_bad(self):
        parent = self.tmp / "ro dir"
        parent.mkdir()
        self.deny(parent, 0o500)
        with mock.patch.dict(os.environ, {"GALIVELOP_STATE_HOME": str(parent / "a" / "state")}):
            self.blocked(parent)

    def test_a_lock_without_permission_is_bad(self):
        grun_paths.state_dir().mkdir()
        grun_paths.machine_lock_path().touch()
        self.deny(grun_paths.machine_lock_path(), 0o400)
        self.blocked(grun_paths.machine_lock_path())

    def test_a_file_where_the_state_folder_goes_is_bad(self):
        grun_paths.state_dir().write_text("x")
        self.assertEqual([(c.id, c.status, c.key) for c in doctor._grun(doctor.FAIL) if c.id == "grun:lock"],
                         [("grun:lock", doctor.FAIL, "doctor.grun.lock_kind")])

    def test_a_folder_where_the_lock_goes_is_bad(self):
        grun_paths.machine_lock_path().mkdir(parents=True)
        self.blocked(grun_paths.machine_lock_path(), "doctor.grun.lock_kind")

    def test_a_broken_link_to_a_folder_that_does_not_exist_is_bad(self):
        grun_paths.state_dir().mkdir()
        grun_paths.machine_lock_path().symlink_to(self.tmp / "nodir" / "x")
        self.assertFalse((self.tmp / "nodir").exists())
        self.assertEqual([(c.id, c.status, c.key) for c in doctor._grun(doctor.FAIL) if c.id == "grun:lock"],
                         [("grun:lock", doctor.FAIL, "doctor.grun.lock_kind")])
        self.assertFalse((self.tmp / "nodir").exists())  # it only looks

    def test_a_broken_link_whose_destination_can_be_created_is_free(self):
        grun_paths.state_dir().mkdir()
        (self.tmp / "target").mkdir()
        grun_paths.machine_lock_path().symlink_to(self.tmp / "target" / "x")
        self.assertEqual([c.key for c in doctor._grun(doctor.FAIL)], ["doctor.grun.free"])
        self.assertFalse((self.tmp / "target" / "x").exists())

    def test_a_missing_state_folder_that_can_be_created_is_free_and_stays_missing(self):
        with mock.patch.dict(os.environ, {"GALIVELOP_STATE_HOME": str(self.tmp / "a" / "b")}):
            self.assertEqual([c.key for c in doctor._grun(doctor.FAIL)], ["doctor.grun.free"])
        self.assertFalse((self.tmp / "a").exists())

    def test_a_failure_of_the_lock_check_is_a_warning(self):
        with mock.patch.object(doctor, "_lock_blocker", side_effect=OSError("boom")):
            found = doctor._grun(doctor.FAIL)
        self.assertEqual([(c.status, c.key) for c in found], [(doctor.WARN, "doctor.grun.error")])
        self.assertIn("boom", found[0].message("en"))

    def test_broken_resources_json_is_bad_and_names_the_file(self):
        grun_paths.resources_path().parent.mkdir(parents=True, exist_ok=True)
        grun_paths.resources_path().write_text("{not json")
        for bad, status in ((doctor.FAIL, doctor.FAIL), (doctor.WARN, doctor.WARN)):
            found = [c for c in doctor._grun(bad) if c.id == "grun:doctor.bad_resources"]
            self.assertEqual([c.status for c in found], [status])
        self.assertIn(str(grun_paths.resources_path()), found[0].message("es"))
        self.assertIn(str(grun_paths.resources_path()), found[0].fix("es"))

    def test_a_dead_record_is_a_warning_in_the_language_of_gvig(self):
        registry.apps_dir().mkdir(parents=True, exist_ok=True)
        (registry.apps_dir() / "x-1.json").write_text("not json")
        found = [c for c in doctor._grun(doctor.FAIL) if c.id == "grun:doctor.dead_record"]
        self.assertEqual([c.status for c in found], [doctor.WARN])
        self.assertIn("dead record", found[0].message("en").lower())
        self.assertIn("registro muerto", found[0].message("es"))

    def test_the_queue_codes_of_a_data_folder_that_cannot_be_opened_are_dropped(self):
        (self.tmp / "data").mkdir()
        (self.tmp / "data").chmod(0o000)
        self.addCleanup((self.tmp / "data").chmod, 0o700)
        if os.access(self.tmp / "data" / "x", os.R_OK):
            self.skipTest("permissions are not enforced (root)")
        codes = {c.id for c in doctor._grun(doctor.FAIL)}
        self.assertEqual(codes, {"grun"})

    def test_what_other_programs_wrote_is_printable_in_text_and_json(self):
        registry.apps_dir().mkdir(parents=True, exist_ok=True)
        os.close(os.open(os.fsencode(str(registry.apps_dir())) + b"/x-\xff.json", os.O_WRONLY | os.O_CREAT, 0o600))
        for extra in ((), ("--json",)):
            env = dict(self.env, PYTHONIOENCODING="utf-8", GVIG_ENGINE="fake")
            done = subprocess.run([sys.executable, "-m", "gvig", "--lang", "en", "doctor", *extra], cwd=ROOT, env=env,
                                  capture_output=True)
            err = done.stderr.decode("utf-8", "replace")
            self.assertNotIn("Traceback", err)
            self.assertNotIn("Error", err)
            out = done.stdout.decode("utf-8")
            self.assertIn("grun", out)
            self.assertNotIn("\x1b", out)
            self.assertIn("udcff", out)

    def test_escape_sequences_from_the_registry_do_not_reach_the_terminal(self):
        registry.apps_dir().mkdir(parents=True, exist_ok=True)
        (registry.apps_dir() / "x-1.json").write_text(json.dumps({"app": "a\x1b[31mred", "pid": 2 ** 22 + 1}))
        text = " ".join(c.message("en") for c in doctor._grun(doctor.FAIL))
        self.assertIn("dead record", text.lower())
        self.assertNotIn("\x1b", text)
        self.assertIn("\\x1b", text)

    def test_a_diagnosis_that_raises_is_a_warning_not_a_crash(self):
        for exc in (RuntimeError("boom"), grun_errors.GrunError("machine.bad_resources", path="p", field="f")):
            with mock.patch.object(doctor.grun_doctor, "diagnose", side_effect=exc):
                found = doctor.run()
            grun = [c for c in found if c.id == "grun"]
            self.assertEqual([(c.status, c.key) for c in grun], [(doctor.WARN, "doctor.grun.error")])
            self.assertTrue(grun[0].message("en"))


if __name__ == "__main__":
    unittest.main()
