"""The ``gpu`` resource of the machine (`grun`) while the real engine runs (GR.2). `sd-cli` is `tests/fake_sd_cli.py` and
the lock lives in a state folder of each test: the real GPU and its lock are never touched."""
import contextlib
import io
import json
import os
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path
from unittest import mock

import tests  # noqa: F401  (isolates the environment)
from gvig import cli, engine, engine_sdcpp, limits, models, queue, worker
from gvig._vendor.grun import slots
from gvig.engine_sdcpp import SdCppEngine
from gvig.errors import GvigError
from tests.test_engine_sdcpp import FAKE, MODEL, protections_off_env, wait_for_file
from tests.test_queue import QueueBase

ROOT = Path(__file__).resolve().parent.parent
HOLDER = ("import sys\nfrom gvig._vendor.grun import slots\n"
          "with slots.hold('gpu', app='other', entry='job-7'):\n    print('held', flush=True)\n    sys.stdin.read()\n")
WORKER = ("from gvig import worker\nfrom gvig.engine_sdcpp import SdCppEngine\n"
          "worker.run(engine=SdCppEngine(poll_s=0.05, kill_grace_s=2))\n")


def until(check, seconds=15):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        value = check()
        if value:
            return value
        time.sleep(0.02)
    raise AssertionError("it did not happen in %s s" % seconds)


def gpu_busy():
    return slots.probe("gpu", 0)[0]


class GpuFake(engine.FakeEngine):
    resources = ("gpu",)


class GpuBase(QueueBase):
    def setUp(self):
        super().setUp()
        self.state = self.tmp / "state"
        self.state.mkdir()
        env = mock.patch.dict(os.environ, {
            "GALIVELOP_STATE_HOME": str(self.state), "GVIG_MODELS_HOME": str(self.tmp / "models"),
            "GVIG_SD_CLI": str(FAKE), **protections_off_env(self.tmp)})
        env.start()
        self.addCleanup(env.stop)
        for var in [n for n in os.environ if n.startswith("FAKE_SD_")]:
            del os.environ[var]
        for kind, entry in models.load_catalog()["models"][MODEL]["files"].items():
            (self.tmp / "models" / kind).mkdir(parents=True, exist_ok=True)
            (self.tmp / "models" / kind / entry["name"]).touch()

    def env(self, **kw):
        patcher = mock.patch.dict(os.environ, kw)
        patcher.start()
        self.addCleanup(patcher.stop)

    def hold_gpu(self):
        """The GPU taken by another process; returns what lets it go."""
        proc = subprocess.Popen([sys.executable, "-c", HOLDER], cwd=str(ROOT), stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, text=True)

        def release():
            if proc.poll() is None:
                proc.stdin.close()
                proc.wait(10)
            proc.stdout.close()
        self.addCleanup(release)
        self.assertEqual(proc.stdout.readline().strip(), "held")
        self.holder_pid = proc.pid
        return release

    def sd(self, **kw):
        return SdCppEngine(poll_s=0.05, kill_grace_s=2, **kw)

    def start_worker(self, eng):
        thread = threading.Thread(target=worker.run, kwargs={"engine": eng}, daemon=True)
        thread.start()

        def stop():  # a failed test must not leave it waiting
            with contextlib.suppress(GvigError):
                queue.cancel(1)
            thread.join(15)
        self.addCleanup(stop)
        return thread

    def waiting(self):
        return until(lambda: queue.get(1).get("gpuWait"))

    def run_here(self, eng):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            worker.run(engine=eng, lang="en")
        return queue.get(1), err.getvalue()


class WorkerWaitTests(GpuBase):
    def test_waits_for_another_process_then_generates(self):
        self.push()
        release = self.hold_gpu()
        with mock.patch.object(worker, "GPU_WAIT_REFRESH_S", 0.2):
            thread = self.start_worker(self.sd())
            first = self.waiting()
            self.assertEqual(first, {"app": "other", "pid": self.holder_pid, "entry": "job-7", "sinceS": 0})
            until(lambda: queue.get(1)["gpuWait"]["sinceS"] >= 1)  # renewed, though `on_wait` is called once
            self.assertEqual(queue.get(1)["state"], "running")
            release()
            thread.join(20)
        entry = queue.get(1)
        self.assertEqual((entry["state"], entry["error"]), ("done", None))
        self.assertNotIn("gpuWait", entry)
        self.assertFalse(queue.is_paused())

    def test_gpu_wait_is_gone_and_the_holder_is_gvig_while_it_generates(self):
        self.push()
        seen = []

        class Eng(GpuFake):
            def generate(self, job, should_cancel):
                seen.append((queue.get(1).get("gpuWait"), slots.probe("gpu", 0)))
                return super().generate(job, should_cancel)
        release = self.hold_gpu()
        thread = self.start_worker(Eng())
        self.waiting()
        release()
        thread.join(15)
        wait, (busy, holder) = seen[0]
        self.assertIsNone(wait)
        self.assertEqual((busy, holder["app"], holder["pid"], holder["entry"]), (True, "gvig", os.getpid(), 1))
        self.assertFalse(gpu_busy())

    def test_cancel_while_waiting(self):
        self.push()
        self.hold_gpu()
        thread = self.start_worker(self.sd())
        self.waiting()
        queue.cancel(1)
        thread.join(10)
        entry = queue.get(1)
        self.assertEqual(entry["state"], "cancelled")
        self.assertNotIn("gpuWait", entry)

    def test_pause_while_waiting_returns_the_entry_to_its_place(self):
        self.push(count=2)
        self.hold_gpu()
        thread = self.start_worker(self.sd())
        self.waiting()
        queue.pause()
        thread.join(10)
        self.assertFalse(thread.is_alive())
        self.assertEqual([(e["id"], e["state"], e["error"]) for e in queue.list_entries()],
                         [(1, "queued", None), (2, "queued", None)])
        self.assertNotIn("gpuWait", queue.get(1))

    def let_go_after(self, ask):
        """The other program lets the GPU go right after `ask`, which nobody looks for until the GPU is taken."""
        self.push()
        release = self.hold_gpu()
        generated = []

        class Eng(GpuFake):
            def generate(self, job, should_cancel):
                generated.append(1)
                return super().generate(job, lambda: False)
        shown, looked = threading.Event(), threading.Event()
        real_paused, real_show = queue.is_paused, worker._show_gpu_wait

        def show(*args):
            real_show(*args)
            shown.set()

        def is_paused():
            value = real_paused()
            if shown.is_set():
                looked.set()
            return value
        with mock.patch.object(worker, "GPU_WAIT_CHECK_S", 3600), mock.patch.object(worker, "_show_gpu_wait", show), \
                mock.patch.object(queue, "is_paused", is_paused):
            thread = self.start_worker(Eng())
            self.assertTrue(looked.wait(15))  # the only look of the wait is over
            ask()
            release()
            thread.join(15)
        self.assertFalse(thread.is_alive())
        self.assertEqual(generated, [])
        self.assertFalse(gpu_busy())
        entry = queue.get(1)
        self.assertNotIn("gpuWait", entry)
        return entry["state"], entry["error"]

    def test_a_pause_just_before_the_gpu_is_let_go_generates_nothing(self):
        self.assertEqual(self.let_go_after(queue.pause), ("queued", None))

    def test_a_cancel_just_before_the_gpu_is_let_go_generates_nothing(self):
        self.assertEqual(self.let_go_after(lambda: queue.cancel(1)), ("cancelled", None))

    def test_an_error_looking_for_a_cancel_is_not_one_of_the_lock(self):
        self.push()
        self.hold_gpu()
        with mock.patch.object(queue, "is_cancel_requested", side_effect=OSError(24, "Too many open files")):
            entry, _ = self.run_here(GpuFake())
        self.assertEqual((entry["state"], entry["error"]["code"]), ("failed", "worker.unexpected"))
        self.assertIn("Too many open files", entry["error"]["params"]["message"])
        self.assertFalse(queue.is_paused())

    def test_the_fake_engine_never_waits(self):
        self.assertEqual((engine.FakeEngine().resources, self.sd().resources), ((), ("gpu",)))
        self.push()
        self.hold_gpu()
        thread = self.start_worker(engine.FakeEngine())
        thread.join(10)
        self.assertEqual(queue.get(1)["state"], "done")

    def test_a_failure_to_write_the_wait_does_not_break_the_generation(self):
        self.push()
        release = self.hold_gpu()
        called = threading.Event()

        def broken(*_):
            called.set()
            raise OSError("disk full")
        with mock.patch.object(queue, "set_gpu_wait", broken):
            thread = self.start_worker(GpuFake())
            self.assertTrue(called.wait(10))
            release()
            thread.join(15)
        self.assertEqual(queue.get(1)["state"], "done")

    def test_an_unknown_holder_is_null(self):
        self.push()
        queue.claim()
        self.hold_worker_lock()  # else reading the queue recovers the entry
        with mock.patch.object(slots, "probe", lambda *_: (True, {})):
            worker._show_gpu_wait(1, 3.9)
        self.assertEqual(queue.get(1)["gpuWait"], {"app": None, "pid": None, "entry": None, "sinceS": 3})

    def show(self, holder):
        with mock.patch.object(slots, "probe", lambda *_: (True, holder)):
            worker._show_gpu_wait(1, 0)
        wait = queue.get(1)["gpuWait"]
        return wait["app"], wait["pid"], wait["entry"]

    def test_a_dead_holder_of_ours_is_named_a_leftover(self):
        self.push()
        queue.claim()
        self.hold_worker_lock()
        proc = subprocess.Popen([sys.executable, "-c", "pass"])
        proc.wait()
        self.assertEqual(self.show({"app": "gvig", "pid": proc.pid, "entry": 1}), ("gvig (leftover?)", proc.pid, 1))
        self.assertEqual(self.show({"app": "gvig", "pid": os.getpid(), "entry": 1}), ("gvig", os.getpid(), 1))
        # a 0.14 worker holds as "gimg": also ours
        self.assertEqual(self.show({"app": "gimg", "pid": proc.pid, "entry": 1}), ("gvig (leftover?)", proc.pid, 1))
        self.assertEqual(self.show({"app": "gimg", "pid": os.getpid(), "entry": 1}), ("gimg", os.getpid(), 1))
        self.assertEqual(self.show({"app": "gvoice", "pid": proc.pid, "entry": 1}), ("gvoice", proc.pid, 1))

    def test_the_record_of_the_holder_is_checked(self):
        self.push()
        queue.claim()
        self.hold_worker_lock()
        app, pid, entry = self.show({"app": "\x1b[31m" + "x" * 3_000_000, "pid": float("nan"), "entry": {"a": [1]}})
        self.assertEqual((app, pid, entry), ("\\x1b[31m" + "x" * (80 - 8), None, None))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cli.main(["queue", "list", "--json"]), 0)
        json.loads(out.getvalue(), parse_constant=lambda name: self.fail("%s is not JSON" % name))
        for holder, expected in [
                ({"app": "gvoice", "pid": 7, "entry": 3}, ("gvoice", 7, 3)),
                ({"app": " ", "pid": 0, "entry": "a\nb"}, (None, None, "a\\x0ab")),
                ({"app": 5, "pid": True, "entry": True}, (None, None, None)),
                ({"app": None, "pid": "7", "entry": 1.5}, (None, None, None)),
                ({"app": ["x"], "pid": 10 ** 30, "entry": float("inf")}, (None, None, None))]:
            with self.subTest(holder=holder):
                self.assertEqual(self.show(holder), expected)

    def test_waiting_for_the_gpu_takes_the_place_of_waiting_for_memory(self):
        self.push()
        queue.claim()
        self.hold_worker_lock()
        queue.set_memory_wait(1, {"freeMb": 1, "neededMb": 2, "sinceS": 0, "limitS": 9})
        self.assertEqual(self.show({"app": "other"}), ("other", None, None))
        self.assertNotIn("memoryWait", queue.get(1))

    def test_getting_the_gpu_starts_the_time_of_the_entry_again(self):
        self.push()
        with mock.patch.object(queue, "_now", lambda: "2026-01-01T10:00:00Z"):
            queue.claim()
        self.hold_worker_lock()
        with mock.patch.object(queue, "_now", lambda: "2026-01-01T10:40:00Z"):
            queue.set_gpu_wait(1, None)  # it did not wait: nothing to leave out
            self.assertEqual(queue.get(1)["startedAt"], "2026-01-01T10:00:00Z")
            queue.set_gpu_wait(1, {"app": "other", "pid": None, "entry": None, "sinceS": 2400})
            self.assertEqual(queue.get(1)["startedAt"], "2026-01-01T10:00:00Z")
            queue.set_gpu_wait(1, None)
        self.assertEqual(queue.get(1)["startedAt"], "2026-01-01T10:40:00Z")

    def test_recovery_removes_the_wait_of_a_dead_worker(self):
        self.push()
        queue.claim()
        queue.set_gpu_wait(1, {"app": None, "pid": None, "entry": None, "sinceS": 0})
        queue.recover_orphans()
        entry = queue.get(1)
        self.assertEqual(entry["state"], "queued")
        self.assertNotIn("gpuWait", entry)


class LowMemoryTests(GpuBase):
    def test_the_gpu_is_free_between_retries(self):
        self.push()
        clock, checks, sleeps = [0.0], [], []

        def meminfo():
            checks.append(gpu_busy())
            return 2500 if clock[0] < 30 else 20000

        def sleep(s):
            sleeps.append(gpu_busy())
            clock[0] += s
        with mock.patch.object(worker, "_monotonic", lambda: clock[0]), mock.patch.object(worker, "_sleep", sleep):
            entry, _ = self.run_here(self.sd(read_meminfo=meminfo))
        self.assertEqual(entry["state"], "done")
        self.assertEqual(set(checks), {True})  # memory is looked at holding the GPU
        self.assertEqual(set(sleeps), {False})

    def test_waiting_for_the_gpu_does_not_use_up_the_wait_for_memory(self):
        self.push()
        clock, calls = [0.0], []
        real = slots.hold

        @contextlib.contextmanager
        def slow(*args, **kw):
            clock[0] += 5000
            with real(*args, **kw):
                yield

        class Eng(GpuFake):
            def generate(self, job, should_cancel):
                calls.append(1)
                if len(calls) < 3:
                    raise GvigError("engine.low_memory", free_mb=1, needed_mb=2)
                return super().generate(job, should_cancel)
        with mock.patch.object(worker, "_monotonic", lambda: clock[0]), mock.patch.object(slots, "hold", slow), \
                mock.patch.object(worker, "_sleep", lambda s: clock.__setitem__(0, clock[0] + s)):
            entry, _ = self.run_here(Eng())
        self.assertEqual((entry["state"], len(calls)), ("done", 3))
        self.assertFalse(queue.is_paused())


class BrokenLockTests(GpuBase):
    def test_broken_resources_requeues_with_the_reason_and_pauses(self):
        (self.state / "resources.json").write_text("{")
        self.push(count=2)
        entry, err = self.run_here(self.sd())
        self.assertEqual([e["state"] for e in queue.list_entries()], ["queued", "queued"])
        self.assertTrue(queue.is_paused())
        self.assertEqual(entry["error"]["code"], "engine.gpu_lock")
        self.assertEqual(entry["error"]["params"]["grun"]["code"], "machine.bad_resources")
        self.assertIn("could not take the GPU", err)
        self.assertIn("resources.json", err)
        self.assertNotIn("memory", err)
        (self.state / "resources.json").unlink()
        queue.resume()
        entry, _ = self.run_here(GpuFake())
        self.assertEqual((entry["state"], entry["error"]), ("done", None))

    def check_languages(self, text):
        """`text(lang)` is whole in its language: gvig's part and the reason of grun."""
        es, en = text("es"), text("en")
        parts = {"es": ("no se puede tomar la GPU", "el archivo de recursos"),
                 "en": ("cannot take the GPU", "the resources file")}
        for part in parts["es"]:
            self.assertIn(part, es)
            self.assertNotIn(part, en)
        for part in parts["en"]:
            self.assertIn(part, en)
            self.assertNotIn(part, es)

    def test_the_reason_is_in_the_language_of_who_reads_it(self):
        (self.state / "resources.json").write_text("{")
        self.push()
        self.env(GVIG_LANG="es")  # the process speaks Spanish and its worker was asked for English
        entry, err = self.run_here(self.sd())
        self.assertIn("the resources file", err)
        self.assertNotIn("el archivo de recursos", err)
        self.check_languages(lambda lang: queue.error_text(entry, lang))
        self.check_languages(lambda lang: queue.entry_view(entry, lang)["errorText"])

    def test_cancelling_an_entry_sent_back_forgets_the_reason(self):
        error = queue.make_error("engine.gpu_lock", grun={"code": "machine.bad_resources", "params": {}})
        for cancel in (queue.cancel, queue.cancel_batch, lambda i: queue.stop_batch(i, 5), lambda _: queue.clear()):
            first = self.push(count=2)[0]["id"]  # two, so that they are a batch
            queue.claim()
            self.assertEqual(queue.requeue(first, error)["error"], error)
            cancel(first)
            entry = queue.get(first)
            self.assertEqual((entry["state"], entry["error"]), ("cancelled", None))
            queue.clear()

    def test_the_engine_alone_says_gpu_lock(self):
        (self.state / "resources.json").write_text("{")
        job = engine.EngineJob(prompt="a", width=64, height=32, seed=1, model=MODEL, output=str(self.tmp / "o.png"))
        with self.assertRaises(GvigError) as cm:
            self.sd(machine=limits.load_machine("steam-deck")).generate(job, lambda: False)
        self.assertEqual(cm.exception.code, "engine.gpu_lock")
        self.check_languages(cm.exception.message)


class EngineTests(GpuBase):
    def test_an_error_looking_for_a_cancel_is_not_one_of_the_lock_for_the_engine_alone(self):
        self.hold_gpu()
        with self.assertRaisesRegex(OSError, "Too many open files"):
            self.generate(mock.Mock(side_effect=OSError(24, "Too many open files")))

    def generate(self, should_cancel=lambda: False, **kw):
        job = engine.EngineJob(prompt="a", width=64, height=32, seed=1, model=MODEL, output=str(self.tmp / "o.png"), **kw)
        return self.sd(machine={"minFreeMemoryMb": 1}).generate(job, should_cancel)

    def test_the_gpu_is_taken_while_it_runs_and_free_after_every_end(self):
        seen = []

        def cancel():
            seen.append(gpu_busy())
            return True
        self.generate()
        self.assertFalse(gpu_busy())
        with mock.patch.dict(os.environ, {"FAKE_SD_FAIL": "boom"}), self.assertRaisesRegex(engine.EngineError, "boom"):
            self.generate()
        self.assertFalse(gpu_busy())
        self.env(FAKE_SD_SLEEP="30")
        with self.assertRaises(engine.EngineTimeout):
            self.generate(timeout_s=0.3)
        self.assertFalse(gpu_busy())
        with self.assertRaises(engine.Cancelled):
            self.generate(cancel)
        self.assertEqual(seen, [True])
        self.assertFalse(gpu_busy())

    def test_cancel_while_the_engine_alone_waits(self):
        self.hold_gpu()
        with self.assertRaises(engine.Cancelled):
            self.generate(lambda: True)
        self.assertFalse((self.tmp / "o.log").exists())  # `sd-cli` never started

    def test_the_wait_counts_neither_for_the_timeout_nor_for_the_duration(self):
        release = self.hold_gpu()
        waited = []  # the engine's clock jumps 5000 s during the wait: the load of the machine does not matter

        def should_cancel():
            if not waited:
                waited.append(5000)
                release()
            return False
        clock = mock.Mock(wraps=time)
        clock.monotonic = lambda: time.monotonic() + sum(waited)
        with mock.patch.object(engine_sdcpp, "time", clock):
            result = self.generate(should_cancel, timeout_s=1000)
        self.assertEqual(waited, [5000])
        self.assertLess(result.duration_ms, 1000 * 1000)

    def test_the_child_keeps_the_gpu_if_the_worker_is_killed(self):
        self.push()
        pid_file = self.tmp / "sd.pid"
        self.env(FAKE_SD_SLEEP="30", FAKE_SD_PID=str(pid_file))
        proc = subprocess.Popen([sys.executable, "-c", WORKER], cwd=str(ROOT))
        try:
            self.assertTrue(wait_for_file(pid_file, 20))
        finally:
            proc.kill()
            proc.wait()
        child = int(pid_file.read_text())
        try:
            self.assertTrue(gpu_busy())
        finally:
            os.killpg(child, signal.SIGKILL)
        until(lambda: gpu_busy() is False)
