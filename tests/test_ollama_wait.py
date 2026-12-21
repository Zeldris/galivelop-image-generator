"""GR.2: an entry waits for Ollama to let go of its models instead of failing (``engine.ollama_loaded``). Ollama is
`FakeOllama`, `sd-cli` is `tests/fake_sd_cli.py` and the time of the waits is a fake clock."""
import contextlib
import io
from unittest import mock

import tests  # noqa: F401  (isolates the environment)
from gvig import engine, engine_sdcpp, limits, queue, worker
from gvig.errors import GvigError
from tests.test_engine_protections import FakeOllama, loaded
from tests.test_gpu_lock import GpuBase, gpu_busy
from tests.test_worker_low_memory import Clock

LOW, OLLAMA = "low", "ollama"


class ScriptedEngine(engine.FakeEngine):
    """Each attempt does what `plan(n)` says: fails for lack of memory, fails for Ollama or (``None``) generates."""

    def __init__(self, plan):
        super().__init__(hold="unused")
        self.plan, self.calls, self.generating = plan, 0, None

    def generate(self, job, should_cancel):
        self.calls += 1
        what = self.plan(self.calls)
        if what == LOW:
            raise GvigError("engine.low_memory", free_mb=1, needed_mb=2)
        if what == OLLAMA:
            raise engine.OllamaLoadedError(["m"])
        return super().generate(job, should_cancel)

    def _wait_for_hold(self, job, should_cancel):  # the checks have passed: it is generating
        self.generating = queue.get(1)


class OllamaWaitTests(GpuBase):
    def setUp(self):
        super().setUp()
        self.clock = Clock()
        self.seen = []  # the entry at each sleep

    def run_worker(self, eng, on_sleep=lambda: None):
        def sleep(s):
            self.seen.append(queue.get(1))
            self.clock.sleep(s)
            on_sleep()
        stamp = lambda: "T%05d" % self.clock.now  # noqa: E731
        err = io.StringIO()
        with mock.patch.object(worker, "_sleep", sleep), mock.patch.object(worker, "_monotonic", self.clock.monotonic), \
                mock.patch.object(queue, "_now", stamp), contextlib.redirect_stderr(err):
            worker.run(engine=eng, lang="en")
        return queue.get(1), err.getvalue()

    def serve(self, **kw):
        server = FakeOllama(self, **kw)
        self.env(GIMG_OLLAMA_URL=server.url)
        return server

    def real(self):
        eng = self.sd(read_meminfo=lambda: 20000)
        eng.ollama_wait_s = 0
        return eng

    def test_waits_with_the_gpu_free_and_generates_when_ollama_lets_go(self):
        self.push(count=2)
        server = self.serve(models=[loaded("llama3:8b"), loaded("a\x1b[31m"), {"name": 7, "size": 5}])
        busy, at_start = [], []
        popen = engine_sdcpp.subprocess.Popen

        def start(*args, **kw):
            at_start.append(queue.get(1))
            return popen(*args, **kw)

        def on_sleep():
            busy.append(gpu_busy())
            if self.clock.now >= 70:
                server.models = []
        with mock.patch.object(engine_sdcpp.subprocess, "Popen", start):
            entry, _ = self.run_worker(self.real(), on_sleep)
        self.assertEqual([(e["state"], e["error"]) for e in queue.list_entries()], [("done", None)] * 2)
        self.assertEqual(server.posts, [])  # abort never unloads
        self.assertEqual(self.seen[0]["state"], "running")
        self.assertEqual(self.seen[0]["ollamaWait"], {
            "models": ["llama3:8b", "a\\x1b[31m", "(unnamed)"], "sinceS": 0, "limitS": 1800})
        self.assertEqual([e["ollamaWait"]["sinceS"] for e in self.seen[:12:5]], [0, 5, 10])  # renewed between retries
        self.assertEqual(set(busy), {False})
        self.assertNotIn("ollamaWait", at_start[0])  # gone as soon as it generates, not when it ends
        self.assertEqual(at_start[0]["startedAt"], "T00120")  # the bar does not count the wait
        self.assertNotIn("ollamaWait", entry)
        self.assertFalse(queue.is_paused())

    def test_unload_that_does_not_finish_waits_too(self):
        self.push()
        server = self.serve(models=[loaded("stuck")])
        machine = limits.load_machine("steam-deck")
        machine["engine"]["ollama"] = "unload"
        with mock.patch.object(limits, "load_machine", lambda *_: machine):
            entry, _ = self.run_worker(self.real(), lambda: server.models.clear())
        self.assertEqual(self.seen[0]["ollamaWait"]["models"], ["stuck"])
        self.assertEqual((entry["state"], entry["error"]), ("done", None))
        self.assertEqual([p for p, _ in server.posts], ["/api/generate", "/api/embed"])

    def _ram_held_by_ollama(self, mode, release_at=None):
        """The memory is low while the foreign model is loaded and enough without it (what happens on the Deck)."""
        server = self.serve(models=[loaded("llama3:8b")], unload_path="/api/generate")
        machine = limits.load_machine("steam-deck")
        machine["engine"]["ollama"] = mode
        eng = self.sd(read_meminfo=lambda: 4500 if server.models else 20000)
        eng.ollama_wait_s = 0

        def on_sleep():
            if release_at is not None and self.clock.now >= release_at:
                server.models.clear()
        with mock.patch.object(limits, "load_machine", lambda *_: machine):
            entry, _ = self.run_worker(eng, on_sleep)
        return server, entry

    def test_abort_shows_the_ollama_wait_when_the_models_hold_the_memory(self):
        self.push()
        server, entry = self._ram_held_by_ollama("abort", release_at=70)
        self.assertEqual(self.seen[0]["ollamaWait"]["models"], ["llama3:8b"])
        self.assertTrue(all("memoryWait" not in e for e in self.seen))
        self.assertEqual((entry["state"], entry["error"], server.posts), ("done", None, []))

    def test_abort_that_runs_out_of_time_says_ollama_not_memory(self):
        self.push()
        server, entry = self._ram_held_by_ollama("abort")
        self.assertEqual((entry["state"], entry["error"]["code"], server.posts), ("queued", "engine.ollama_loaded", []))
        self.assertTrue(queue.is_paused())

    def test_unload_frees_the_memory_before_it_is_measured(self):
        self.push()
        server, entry = self._ram_held_by_ollama("unload")
        self.assertEqual((entry["state"], entry["error"]), ("done", None))
        self.assertEqual([p for p, _ in server.posts], ["/api/generate", "/api/embed"])

    def test_ignore_goes_straight_to_the_memory(self):
        self.push()
        server, entry = self._ram_held_by_ollama("ignore")
        self.assertEqual(self.seen[0]["memoryWait"]["freeMb"], 4500)
        self.assertEqual((entry["state"], entry["error"], server.posts), ("queued", None, []))
        self.assertTrue(queue.is_paused())

    def _cancelled_in_the_last_attempt(self, what):
        self.push()

        def plan(n):
            if n == 31:  # the attempt that runs out of time
                queue.cancel(1)
            return what
        entry, _ = self.run_worker(ScriptedEngine(plan))
        self.assertEqual((entry["state"], entry["error"], queue.is_paused()), ("cancelled", None, False))

    def test_cancelled_in_the_attempt_that_ends_the_wait_for_ollama(self):
        self._cancelled_in_the_last_attempt(OLLAMA)

    def test_cancelled_in_the_attempt_that_ends_the_wait_for_memory(self):
        self._cancelled_in_the_last_attempt(LOW)

    def test_cancel_while_waiting(self):
        self.push()
        entry, _ = self.run_worker(ScriptedEngine(lambda n: OLLAMA), lambda: queue.cancel(1))
        self.assertEqual((entry["state"], entry["error"], len(self.seen)), ("cancelled", None, 1))
        self.assertIn("ollamaWait", self.seen[0])
        self.assertNotIn("ollamaWait", entry)
        self.assertFalse(queue.is_paused())

    def test_pause_while_waiting_sends_it_back_without_error(self):
        self.push()
        entry, err = self.run_worker(ScriptedEngine(lambda n: OLLAMA), queue.pause)
        self.assertEqual((entry["state"], entry["error"], len(self.seen), err), ("queued", None, 1, ""))
        self.assertIn("ollamaWait", self.seen[0])
        self.assertNotIn("ollamaWait", entry)

    def test_the_limit_keeps_the_error_and_pauses_before_the_second_entry(self):
        self.push(count=2)
        second = queue.get(2)
        eng = ScriptedEngine(lambda n: OLLAMA)
        entry, err = self.run_worker(eng)
        self.assertEqual((entry["state"], entry["error"]), ("queued", {
            "code": "engine.ollama_loaded", "params": {"models": "m", "hint": "ollama stop m"}}))
        self.assertNotIn("ollamaWait", entry)
        self.assertEqual(queue.get(2), second)
        self.assertTrue(queue.is_paused())
        self.assertEqual((self.clock.now, eng.calls), (1800, 31))
        self.assertIn("entry 1 waited too long for Ollama", err)
        self.assertIn("ollama stop m", err)
        self.assertIn("gimg queue resume", err)
        self.assertNotIn("free memory", err)

    def test_memory_and_ollama_share_one_clock_and_show_one_wait(self):
        self.push()
        eng = ScriptedEngine(lambda n: OLLAMA if n % 2 else LOW)
        entry, err = self.run_worker(eng)
        self.assertEqual((self.clock.now, eng.calls), (1800, 31))
        self.assertTrue(queue.is_paused())
        shown = [tuple(w for w in queue.WAITS if w in e) for e in self.seen]
        self.assertEqual((shown[0], shown[60], shown[120]), (("ollamaWait",), ("memoryWait",), ("ollamaWait",)))
        self.assertEqual({len(w) for w in shown}, {1})
        self.assertEqual(self.seen[120]["ollamaWait"]["sinceS"], 120)
        self.assertEqual(entry["error"]["code"], "engine.ollama_loaded")  # the last one was Ollama
        self.assertIn("waited too long for Ollama", err)

    def test_a_limit_that_ends_for_lack_of_memory_is_still_that_one(self):
        self.push()
        entry, err = self.run_worker(ScriptedEngine(lambda n: LOW if n % 2 else OLLAMA))
        self.assertEqual((self.clock.now, entry["state"], entry["error"]), (1800, "queued", None))
        self.assertIn("waited too long for free memory", err)

    def test_the_wait_is_gone_while_any_engine_generates(self):
        self.push()
        eng = ScriptedEngine(lambda n: OLLAMA if n == 1 else None)
        entry, _ = self.run_worker(eng)
        self.assertEqual(entry["state"], "done")
        self.assertNotIn("ollamaWait", eng.generating)
        self.assertEqual(eng.generating["startedAt"], "T00060")

    def test_from_ollama_to_the_gpu_to_generating(self):
        self.push()
        now = ["T0"]
        with mock.patch.object(queue, "_now", lambda: now[0]):
            queue.claim()
            self.hold_worker_lock()
            queue.set_ollama_wait(1, {"models": ["m"], "sinceS": 0, "limitS": 9})
            self.assertEqual(queue.get(1)["startedAt"], "T0")
            now[0] = "T1"
            queue.set_gpu_wait(1, {"app": None, "pid": None, "entry": None, "sinceS": 0})
            self.assertEqual([w for w in queue.WAITS if w in queue.get(1)], ["gpuWait"])
            now[0] = "T2"
            queue.set_gpu_wait(1, None)
            now[0] = "T3"
            queue.set_ollama_wait(1, None)  # what the start of the generation does: there is nothing to remove
        entry = queue.get(1)
        self.assertEqual(([w for w in queue.WAITS if w in entry], entry["startedAt"]), ([], "T2"))

    def test_recovery_removes_the_wait_of_a_dead_worker(self):
        self.push()
        queue.claim()
        queue.set_ollama_wait(1, {"models": ["m"], "sinceS": 0, "limitS": 9})
        queue.recover_orphans()
        entry = queue.get(1)
        self.assertEqual(entry["state"], "queued")
        self.assertNotIn("ollamaWait", entry)

    def test_the_names_are_short_texts_safe_to_print(self):
        exc = engine.OllamaLoadedError(["a\x1b[2J\nb", 7, "", None, "x" * 5000, "\ud800"] + ["n"] * 50)
        self.assertEqual(exc.models[:3], ["a\\x1b[2J\\x0ab", "x" * 200, "\\ud800"])
        self.assertEqual(len(exc.models), 20)
        self.assertNotIn("\x1b", exc.message("en") + exc.message("es"))
