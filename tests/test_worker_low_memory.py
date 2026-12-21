"""The worker waits for free memory instead of failing entries (``engine.low_memory`` at start)."""
import contextlib
import io
from unittest import mock

from gvig import engine, queue, worker
from gvig.errors import GvigError
from tests.test_queue import QueueBase


class Clock:
    """Fake `time.monotonic`/`time.sleep`: sleeping only moves the clock."""

    def __init__(self):
        self.now = 0.0

    def monotonic(self):
        return self.now

    def sleep(self, s):
        self.now += s


class LowMemoryEngine(engine.FakeEngine):
    """Raises ``engine.low_memory`` (or `code` mid run) until `free_at` seconds of the fake clock have gone by."""

    def __init__(self, clock, free_at, code="engine.low_memory"):
        super().__init__()
        self.clock, self.free_at, self.code, self.calls, self.waits = clock, free_at, code, 0, []

    def generate(self, job, should_cancel):
        self.calls += 1
        if self.clock.now < self.free_at:
            self.waits.append(queue.list_entries()[0].get("memoryWait"))
            if self.code == "engine.low_memory":
                raise GvigError("engine.low_memory", free_mb=4600, needed_mb=7000)
            raise engine.EngineError("memory ran out", code=self.code)
        return super().generate(job, should_cancel)


class LowMemoryTests(QueueBase):
    def run_worker(self, eng, clock, sleep=None):
        err = io.StringIO()
        with mock.patch.object(worker, "_sleep", sleep or clock.sleep), \
                mock.patch.object(worker, "_monotonic", clock.monotonic), contextlib.redirect_stderr(err):
            handled = worker.run(engine=eng, lang="en")
        return handled, err.getvalue()

    def test_low_memory_at_start_waits_and_retries(self):
        self.push(count=2)
        clock = Clock()
        eng = LowMemoryEngine(clock, free_at=150)
        handled, _ = self.run_worker(eng, clock)
        self.assertEqual(handled, 2)
        self.assertEqual([(e["state"], e["error"]) for e in queue.list_entries()], [("done", None)] * 2)
        self.assertEqual(eng.calls, 5)  # 0, 60, 120 low; 180 ok; then the second entry
        self.assertEqual(eng.waits[1], {"freeMb": 4600, "neededMb": 7000, "sinceS": 0, "limitS": 1800})
        self.assertNotIn("memoryWait", queue.get(1))
        self.assertFalse(queue.is_paused())

    def test_the_memory_wait_is_gone_when_the_engine_starts_to_draw(self):
        self.push()
        clock = Clock()
        seen = []

        class Drawing(LowMemoryEngine):
            def generate(self, job, should_cancel):
                if self.clock.now >= self.free_at:
                    job.started()
                    seen.append(queue.get(1).get("memoryWait"))
                return super().generate(job, should_cancel)
        self.run_worker(Drawing(clock, free_at=150), clock)
        self.assertEqual(seen, [None])

    def test_wait_limit_pauses_queue_and_keeps_entries(self):
        self.push(count=3)
        clock = Clock()
        eng = LowMemoryEngine(clock, free_at=10 ** 9)
        _, err = self.run_worker(eng, clock)
        self.assertTrue(queue.is_paused())
        self.assertEqual([(e["state"], e["error"]) for e in queue.list_entries()], [("queued", None)] * 3)
        self.assertNotIn("memoryWait", queue.get(1))
        self.assertEqual(clock.now, 1800)
        self.assertEqual(eng.calls, 31)
        self.assertIn("entry 1 waited too long for free memory", err)
        self.assertIn("4600 MB", err)

    def test_cancel_while_waiting(self):
        self.push()
        clock = Clock()

        def sleep(s):
            clock.sleep(s)
            queue.cancel(1)
        eng = LowMemoryEngine(clock, free_at=10 ** 9)
        self.run_worker(eng, clock, sleep)
        self.assertEqual(queue.get(1)["state"], "cancelled")
        self.assertFalse(queue.is_paused())

    def test_watch_memory_still_fails_the_entry(self):
        self.push()
        clock = Clock()
        eng = LowMemoryEngine(clock, free_at=10 ** 9, code="engine.watch_memory")
        self.run_worker(eng, clock)
        entry = queue.get(1)
        self.assertEqual((entry["state"], entry["error"]["code"]), ("failed", "engine.watch_memory"))
        self.assertEqual(eng.calls, 1)
        self.assertFalse(queue.is_paused())
