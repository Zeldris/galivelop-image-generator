"""0.9.0 step 4: discarding moves the files to `discarded/`, a grade under 5 is a failure (once per batch) and the
proposed discard is off until the grade is calibrated."""
import json

import contextlib
import io
import os
import threading
from unittest import mock

from gimg import failures, fsutil, grade, orders, queue, worker
from gimg.errors import GimgError
from tests.test_brand_orders import CoreBase, SHEET, brand_order
from tests.test_failures import FailBase, K, P, PR
from tests.test_server_read import NAME
from tests.test_server_write import WriteBase


def graded(value):
    return {"value": value, "traits": [], "unmeasured": []}


class DiscardFiles(FailBase):
    def attempt(self, attempt_id=1):
        return orders.get(P, K, PR)["attempts"][attempt_id - 1]

    def path(self, attempt_id=1, field="image"):
        return orders.attempt_image(P, K, PR, self.attempt(attempt_id)) if field == "image" else None

    def test_discarding_moves_the_image_and_marking_it_again_restores_it(self):
        self.made()
        before = self.attempt()["image"]
        self.assertTrue(before.startswith("attempts/"))
        self.assertTrue(self.path().is_file())
        item = orders.mark(P, K, PR, 1, "discarded", reason={"trait": "horizon", "text": "flat"})
        self.assertEqual(item["image"], "discarded/" + before[len("attempts/"):])
        self.assertIn("discardedAt", item)
        self.assertEqual(item["reason"], {"trait": "horizon", "text": "flat"})
        self.assertTrue(self.path().is_file())
        self.assertFalse((self.path().parent.parent / before).exists())
        self.assertEqual(orders.mark(P, K, PR, 1, "discarded")["image"], item["image"])  # twice: nothing moves again
        back = orders.mark(P, K, PR, 1, "candidate")
        self.assertEqual(back["image"], before)
        self.assertNotIn("discardedAt", back)
        self.assertTrue(self.path().is_file())

    def test_ninguno_vale_moves_every_attempt_of_the_batch(self):
        batch = self.made()
        self.fail_it(batch)
        for item in orders.get(P, K, PR)["attempts"]:
            self.assertTrue(item["image"].startswith("discarded/"), item["image"])
            self.assertTrue(orders.attempt_image(P, K, PR, item).is_file())

    def test_the_raw_image_goes_with_it_and_a_missing_file_keeps_its_path(self):
        self.made()
        order = orders.get(P, K, PR)
        folder = orders._order_dir(P, K, PR)
        raw = folder / "attempts" / "q1.raw.png"
        raw.write_bytes((folder / order["attempts"][0]["image"]).read_bytes())
        orders._modify(P, K, PR, lambda o: o["attempts"][0].update(raw="attempts/q1.raw.png"))
        orders._modify(P, K, PR, lambda o: o["attempts"][1].update(image="attempts/missing.png"))
        item = orders.mark(P, K, PR, 1, "discarded")
        self.assertEqual(item["raw"], "discarded/q1.raw.png")
        self.assertTrue((folder / "discarded" / "q1.raw.png").is_file() and not raw.exists())
        self.assertEqual(orders.mark(P, K, PR, 2, "discarded")["image"], "attempts/missing.png")

    def test_restoring_a_discarded_attempt_whose_image_is_gone_fails_and_changes_nothing(self):
        self.made()
        item = orders.mark(P, K, PR, 1, "discarded", reason={"trait": "horizon", "text": "flat"})
        self.path().unlink()
        with self.assertRaises(GimgError) as cm:
            orders.mark(P, K, PR, 1, "candidate")
        self.assertEqual(cm.exception.code, "order.file_missing")
        self.assertEqual(cm.exception.params["path"], item["image"])
        self.assertEqual(self.attempt(), item)  # still discarded, with its reason and its date

    def test_a_free_attempt_is_moved_too(self):
        from tests.test_batches import free
        self.submit(free(key="libre", count=1))
        from gimg import worker
        worker.run()
        item = orders.mark(P, "libre", PR, 1, "discarded")
        self.assertTrue(item["image"].startswith("discarded/"))
        self.assertTrue(orders.attempt_image(P, "libre", PR, item).is_file())


class CalibratedBase(FailBase):
    """A project whose grade is calibrated: only there a low grade counts as a failure."""

    def setUp(self):
        super().setUp()
        set_brand(self.tmp / "proj", gradeCalibrated=True)


class FailOnScore(CalibratedBase):
    def scores(self, *values):
        for index, value in enumerate(values, 1):
            orders.set_score(P, K, PR, index, graded(value))
        return [failures.fail_on_score(P, K, PR, i, graded(v)) for i, v in enumerate(values, 1)]

    def test_a_grade_under_5_is_a_failure_once_per_batch(self):
        self.made()
        self.assertEqual(self.scores(3.0, 4.5), [True, False])
        order = self.order()
        self.assertEqual(order["failures"]["count"], 1)
        self.assertEqual(order["failures"]["reasons"][0]["trait"], "score")
        self.assertEqual(order["failures"]["reasons"][0]["text"], "3.0")
        self.assertTrue(orders.get(P, K, PR)["batches"][0]["scoreFailed"])

    def test_5_or_more_and_a_bad_score_are_not_failures(self):
        self.made()
        orders.set_score(P, K, PR, 1, graded(5.0))
        for value in (5.0, 9.9, None, "3", True):
            with self.subTest(value=value):
                self.assertFalse(failures.fail_on_score(P, K, PR, 1, {"value": value}))
        self.assertFalse(failures.fail_on_score(P, K, PR, 1, None))
        self.assertEqual(self.order()["failures"]["count"], 0)

    def test_a_batch_failed_by_hand_does_not_count_twice_and_two_batches_count_twice(self):
        batch = self.made()
        self.fail_it(batch)
        self.assertFalse(failures.fail_on_score(P, K, PR, 1, graded(2.0)))
        self.assertEqual(self.order()["failures"]["count"], 1)
        self.more()
        self.assertTrue(failures.fail_on_score(P, K, PR, 3, graded(2.0)))
        self.assertEqual(self.order()["failures"]["count"], 2)

    def test_a_good_grade_after_it_puts_the_counter_to_zero(self):
        self.made()
        failures.fail_on_score(P, K, PR, 1, graded(1.0))
        self.assertTrue(failures.reset_on_score(P, K, PR, graded(6.0)))
        self.assertEqual(self.order()["failures"]["count"], 0)

    def test_three_low_batches_block_the_order(self):
        self.made()
        failures.fail_on_score(P, K, PR, 1, graded(1.0))
        self.more()
        failures.fail_on_score(P, K, PR, 3, graded(1.0))
        self.more()
        failures.fail_on_score(P, K, PR, 4, graded(1.0))
        self.assertEqual(self.order()["troubleshooting"]["state"], "blocked")


class WorkerCountsTheGrade(CoreBase):
    def setUp(self):
        super().setUp()
        set_brand(self.tmp / "proj", gradeCalibrated=True)

    def grade_run(self, *values):
        """Run the worker; the attempts it makes are graded with `values`, in order."""
        left = iter(values)

        def fake(*a, **k):
            return {"image": "x.png", "score": next(left), "traits": [], "unmeasured": []}

        with mock.patch.object(grade, "grade", fake):
            worker.run()
        self.assertEqual(list(left), [])  # every attempt was generated and graded
        return failures.view(P, orders.get(P, K, PR))

    def run_with(self, *values):
        self.submit(brand_order(count=len(values)))
        return self.grade_run(*values)

    def batch(self, *values):
        queue.new_attempts_checked(P, K, PR, len(values))
        return self.grade_run(*values)

    def two_failures(self):
        self.run_with(3.0)
        self.assertEqual(self.batch(3.0)["failures"]["count"], 2)

    def assert_not_failed(self, order):
        self.assertEqual(order.get("failures", {}).get("count", 0), 0)
        self.assertEqual(order.get("failures", {}).get("reasons", []), [])
        self.assertNotIn("scoreFailed", order["batches"][-1])
        self.assertEqual(order["troubleshooting"]["state"], "open")

    def test_a_low_grade_counts_one_failure_for_the_batch(self):
        order = self.run_with(2.0, 2.0)
        self.assertEqual(order["failures"]["count"], 1)  # two attempts under 5, one failure
        self.assertEqual(order["failures"]["reasons"][0]["text"], "2.0")

    def test_a_good_grade_counts_nothing(self):
        self.assertEqual(self.run_with(6.0, 6.0)["failures"]["count"], 0)

    def test_a_good_attempt_after_a_low_one_takes_the_failure_back(self):
        self.assert_not_failed(self.run_with(3.0, 8.0))

    def test_a_low_attempt_after_a_good_one_does_not_fail_the_batch(self):
        self.assert_not_failed(self.run_with(8.0, 3.0))

    def test_a_batch_that_reaches_the_limit_runs_to_its_end_and_a_good_one_unblocks(self):
        self.two_failures()
        self.assert_not_failed(self.batch(3.0, 8.0))

    def test_the_other_order_of_that_batch_gives_the_same(self):
        self.two_failures()
        self.assert_not_failed(self.batch(8.0, 3.0))

    def test_a_low_batch_runs_to_its_end_and_the_next_one_is_held(self):
        self.two_failures()
        queue.new_attempts_checked(P, K, PR, 2)
        queue.new_attempts_checked(P, K, PR, 1)
        order = self.grade_run(3.0, 3.0)
        self.assertEqual((order["failures"]["count"], order["troubleshooting"]["state"]), (3, "blocked"))
        [left] = queue.list_entries(["queued"])
        self.assertEqual(failures.held_entry(left), "troubleshooting")

    def test_without_calibration_a_low_grade_is_only_informative(self):
        set_brand(self.tmp / "proj", gradeCalibrated=False)
        order = self.run_with(2.0, 2.0)
        self.assertNotIn("failures", order["batches"][0])
        self.assertNotIn("scoreFailed", order["batches"][0])
        self.assertEqual((order["failures"]["count"], order["attempts"][0]["score"]["value"]), (0, 2.0))

    def test_without_calibration_a_good_grade_still_resets_the_counter(self):
        self.run_with(2.0)
        set_brand(self.tmp / "proj", gradeCalibrated=False)
        self.assertEqual(self.batch(6.0)["failures"]["count"], 0)


class Proposal(FailBase):
    def calibrate(self, **extra):
        path = self.tmp / "proj" / "galivelop-images.json"
        cfg = json.loads(path.read_text())
        cfg["brand"].update(gradeCalibrated=True, **extra)
        path.write_text(json.dumps(cfg))

    def graded_order(self, *values):
        self.made()
        for index, value in enumerate(values, 1):
            orders.set_score(P, K, PR, index, graded(value))

    def test_without_calibration_it_lists_what_is_under_7_and_applies_it(self):
        self.graded_order(2.0, 8.0)
        self.assertEqual(orders.discard_proposal(P, K, PR),
                         {"enabled": True, "below": 7, "attempts": [{"id": 1, "score": 2.0}]})
        done = orders.discard_proposed(P, K, PR)
        self.assertEqual(done["attempts"], [{"id": 1, "score": 2.0}])
        first, second = orders.get(P, K, PR)["attempts"]
        self.assertEqual((first["state"], second["state"]), ("discarded", "new"))
        self.assertTrue(first["image"].startswith("discarded/"))
        self.assertEqual(first["reason"], {"trait": "score", "text": "2.0"})
        self.assertEqual(orders.discard_proposal(P, K, PR)["attempts"], [])

    def test_the_threshold_is_configurable_and_the_chosen_one_is_never_proposed(self):
        self.graded_order(2.0, 6.0)
        self.calibrate(discardBelow=5)
        self.assertEqual([a["id"] for a in orders.discard_proposal(P, K, PR)["attempts"]], [1])
        orders.choose(P, K, PR, 1)
        self.assertEqual(orders.discard_proposal(P, K, PR)["attempts"], [])

    def test_a_threshold_over_the_stop_score_is_rejected_by_the_schema(self):
        self.made()
        self.calibrate(discardBelow=queue.STOP_SCORE + 0.5)
        with self.assertRaises(GimgError) as ctx:
            orders._discard_config(P)
        self.assertEqual(ctx.exception.code, "project.config_invalid")
        self.assertIn("discardBelow", " ".join(str(e) for e in ctx.exception.errors))
        self.calibrate(discardBelow=queue.STOP_SCORE)
        self.assertEqual(orders._discard_config(P)[1], queue.STOP_SCORE)

    def test_a_score_reason_needs_its_grade_as_text(self):
        self.made()
        self.assertEqual(orders.check_reason(P, {"trait": "score", "text": "2.0"}), {"trait": "score", "text": "2.0"})
        for bad in ({"trait": "score"}, {"trait": "score", "text": "mala"}, {"trait": "score", "text": "nan"},
                    {"trait": "score", "text": "inf"}, {"trait": "score", "text": "-Infinity"}):
            with self.assertRaises(GimgError) as cm:
                orders.check_reason(P, bad)
            self.assertEqual(cm.exception.code, "order.reason_invalid")
            self.assertIn("score needs its grade", cm.exception.params["reason"])

    def test_the_proposal_and_its_discard_can_be_limited_to_a_batch(self):
        first = self.made()
        second = self.more()
        for attempt_id in (1, 2, 3):
            orders.set_score(P, K, PR, attempt_id, graded(2.0))
        self.assertEqual([a["id"] for a in orders.discard_proposal(P, K, PR, batch=second)["attempts"]], [3])
        self.assertEqual(orders.discard_proposal(P, K, PR, batch=999)["attempts"], [])
        done = orders.discard_proposed(P, K, PR, batch=first)
        self.assertEqual([a["id"] for a in done["attempts"]], [1, 2])
        self.assertEqual([a["state"] for a in orders.get(P, K, PR)["attempts"]], ["discarded", "discarded", "new"])

    def test_a_free_order_has_no_proposal(self):
        from tests.test_batches import free
        from gimg import worker
        self.submit(free(key="libre", count=1))
        worker.run()
        orders.set_score(P, "libre", PR, 1, graded(1.0))
        self.calibrate()
        self.assertFalse(orders.discard_proposal(P, "libre", PR)["enabled"])


class OneFailurePerBatch(CalibratedBase):
    """A batch already counted for a grade (``scoreFailed``) is marked failed by the person without counting again."""

    def scored_batch(self):
        batch = self.made()
        self.assertTrue(failures.fail_on_score(P, K, PR, 1, graded(3.0)))
        return batch

    def assert_failed_once(self):
        order = orders.get(P, K, PR)
        self.assertEqual(order["failures"]["count"], 1)
        self.assertTrue(order["batches"][0]["failed"])

    def test_discarding_the_whole_batch_by_hand_after_the_grade(self):
        self.scored_batch()
        orders.mark(P, K, PR, 1, "discarded")
        orders.mark(P, K, PR, 2, "discarded")
        self.assert_failed_once()

    def test_ninguno_vale_after_the_grade(self):
        self.fail_it(self.scored_batch())
        self.assert_failed_once()

    def test_the_proposed_discard_after_the_grade(self):
        self.scored_batch()
        for attempt_id in (1, 2):
            orders.set_score(P, K, PR, attempt_id, graded(3.0))
        set_brand(self.tmp / "proj", gradeCalibrated=True)
        orders.discard_proposed(P, K, PR)
        self.assert_failed_once()


class CounterAfterAReset(CalibratedBase):
    """A batch that failed by grade counts again when the person fails it after the counter went back to zero."""

    def reset_batch(self):
        batch = self.made()
        self.assertTrue(failures.fail_on_score(P, K, PR, 1, graded(3.0)))
        self.assertTrue(failures.reset_on_score(P, K, PR, graded(6.0)))
        return batch

    def test_ninguno_vale_counts(self):
        self.fail_it(self.reset_batch())
        self.assertEqual(orders.get(P, K, PR)["failures"]["count"], 1)

    def test_discarding_the_whole_batch_counts(self):
        self.reset_batch()
        orders.mark(P, K, PR, 1, "discarded")
        orders.mark(P, K, PR, 2, "discarded")
        self.assertEqual(orders.get(P, K, PR)["failures"]["count"], 1)


class ThePersonsReason(CalibratedBase):
    """The reason of the person takes the place of the grade in the entry of a batch already counted."""

    def assert_reason(self, batch):
        record = orders.get(P, K, PR)["failures"]
        self.assertEqual(record["count"], 1)
        self.assertEqual([(r["batch"], r["trait"], r.get("text")) for r in record["reasons"]], [(batch, "horizon", None)])

    def scored(self):
        batch = self.made()
        failures.fail_on_score(P, K, PR, 1, graded(3.0))
        return batch

    def test_ninguno_vale(self):
        batch = self.scored()
        self.fail_it(batch)
        self.assert_reason(batch)

    def test_the_whole_batch_discarded_by_hand(self):
        batch = self.scored()
        orders.mark(P, K, PR, 1, "discarded")
        orders.mark(P, K, PR, 2, "discarded", reason={"trait": "horizon"})
        self.assert_reason(batch)


class WithoutTheProjectConfiguration(FailBase):
    def test_a_free_attempt_is_discarded_and_restored(self):
        from tests.test_batches import free
        self.submit(free(key="libre", count=1))
        worker.run()
        (self.tmp / "proj" / "galivelop-images.json").write_text("{broken", encoding="utf-8")
        self.assertEqual(orders.mark(P, "libre", PR, 1, "discarded")["state"], "discarded")
        self.assertEqual(orders.mark(P, "libre", PR, 1, "new")["state"], "new")


class ProposedInOneChange(FailBase):
    def graded_batch(self, value):
        self.made()
        for attempt_id in (1, 2):
            orders.set_score(P, K, PR, attempt_id, graded(value))
        set_brand(self.tmp / "proj", gradeCalibrated=True)

    def test_a_stale_proposal_neither_discards_the_chosen_one_nor_stops_halfway(self):
        self.graded_batch(2.0)
        stale = orders.discard_proposal(P, K, PR)
        orders.choose(P, K, PR, 1)  # after the proposal was computed
        with mock.patch.object(orders, "discard_proposal", return_value=stale):
            done = orders.discard_proposed(P, K, PR)
        self.assertEqual([a["id"] for a in done["attempts"]], [2])
        self.assertEqual([a["state"] for a in orders.get(P, K, PR)["attempts"]], ["new", "discarded"])

    def test_an_order_that_became_free_after_the_proposal_keeps_its_attempts(self):
        self.graded_batch(2.0)
        stale = orders.discard_proposal(P, K, PR)
        orders._modify(P, K, PR, lambda o: o.update(mode="free"))
        with mock.patch.object(orders, "discard_proposal", return_value=stale):
            done = orders.discard_proposed(P, K, PR)
        self.assertEqual((done["enabled"], done["attempts"]), (False, []))
        self.assertEqual([a["state"] for a in orders.get(P, K, PR)["attempts"]], ["new", "new"])

    def test_the_whole_batch_discarded_by_the_proposal_is_one_failure(self):
        self.graded_batch(6.0)
        orders.discard_proposed(P, K, PR)
        self.assertEqual(orders.get(P, K, PR)["failures"]["count"], 1)


class DiscardWaitsForTheComposition(FailBase):
    """Every discard (and restore) takes the compose lock of the attempts it moves."""

    def assert_waits(self, action, attempt_id=1):
        def image():
            return orders.get(P, K, PR)["attempts"][attempt_id - 1]["image"]

        before = image()
        thread = threading.Thread(target=action, daemon=True)
        with fsutil.lock(orders.compose_lock_path(P, K, PR, attempt_id)):
            thread.start()
            thread.join(0.5)
            self.assertTrue(thread.is_alive())
            self.assertEqual(image(), before)
        thread.join(10)
        self.assertFalse(thread.is_alive())
        self.assertNotEqual(image(), before)

    def test_mark_and_restore(self):
        self.made()
        self.assert_waits(lambda: orders.mark(P, K, PR, 1, "discarded"))
        self.assert_waits(lambda: orders.mark(P, K, PR, 1, "new"))

    def test_ninguno_vale(self):
        batch = self.made()
        self.assert_waits(lambda: self.fail_it(batch), 2)

    def test_the_proposed_and_the_automatic_discard(self):
        self.made()
        for attempt_id in (1, 2):
            orders.set_score(P, K, PR, attempt_id, graded(2.0))
        set_brand(self.tmp / "proj", gradeCalibrated=True)
        orders.set_auto_discard(P, True)
        self.assert_waits(lambda: orders.auto_discard(P, K, PR, 1))
        self.assert_waits(lambda: orders.discard_proposed(P, K, PR), 2)


class WorkerComposesWhereTheFilesAre(FailBase):
    def pending(self):
        """Attempt 1 waiting to be composed; returns the order folder and the paths the worker computes before the lock."""
        self.made()
        folder = orders._order_dir(P, K, PR)
        raw = folder / "attempts" / "q1.raw.png"
        raw.write_bytes((folder / orders.get(P, K, PR)["attempts"][0]["image"]).read_bytes())
        orders._modify(P, K, PR, lambda o: o["attempts"][0].update(
            raw="attempts/q1.raw.png", image="attempts/q1.raw.png", composeError=dict(worker.COMPOSE_PENDING)))
        return folder, (raw, folder / "attempts" / "q1.png")

    def test_a_discard_before_the_lock_moves_what_the_worker_composes(self):
        folder, stale = self.pending()
        orders.mark(P, K, PR, 1, "discarded")
        self.assert_composes_in_discarded(folder, stale)

    def test_files_moved_by_a_discard_that_a_crash_cut_short_are_found(self):
        folder, stale = self.pending()
        (folder / "discarded").mkdir(exist_ok=True)
        os.replace(stale[0], folder / "discarded" / "q1.raw.png")  # the record still says attempts/
        self.assert_composes_in_discarded(folder, stale)

    def assert_composes_in_discarded(self, folder, stale):
        entry = {"id": 1, "project": P, "key": K, "profile": PR}
        with mock.patch.object(worker.compose_mod, "merged_profile", return_value={}), \
                mock.patch.object(worker.compose_mod, "render", return_value={}) as render:
            self.assertIsNone(worker._compose_locked(entry, {"root": self.tmp}, 1, *stale, {}))
        moved = (folder / "discarded" / "q1.raw.png", folder / "discarded" / "q1.png")
        self.assertEqual(render.call_args.args[2:4], tuple(p.resolve() for p in moved))


class HostilePaths(FailBase):
    def test_a_record_with_a_hostile_path_never_moves_anything_outside_the_order(self):
        self.made()
        folder = orders._order_dir(P, K, PR)
        outside = self.tmp / "outside.png"
        outside.write_bytes(b"x")
        (folder / "attempts" / "link.png").symlink_to(outside)
        up = os.path.relpath(outside, folder / "attempts")
        for rel in ("attempts/" + up, "attempts/link.png", "attempts/a\x00b.png", "attempts/a\nb.png",
                    str(outside), "~/outside.png", "../outside.png"):
            item = {"id": 1, "image": rel}
            with contextlib.suppress(GimgError, ValueError):
                orders._relocate(P, K, PR, item, "attempts", orders.DISCARD_DIR)
            self.assertEqual(item["image"], rel, repr(rel))
            self.assertEqual(outside.read_bytes(), b"x", repr(rel))


def set_brand(root, **values):
    path = root / "galivelop-images.json"
    cfg = json.loads(path.read_text())
    cfg.setdefault("brand", {}).update(values)
    path.write_text(json.dumps(cfg))


def sheet_default(root, value):
    sheet = json.loads((root / "marca.json").read_text())
    sheet["acceptance"]["autoDiscard"] = value
    (root / "marca.json").write_text(json.dumps(sheet))


class AutoDiscardSwitch(CoreBase):
    def state(self):
        return orders.auto_discard_state(P)

    def test_off_by_default_even_when_calibrated(self):
        self.assertEqual(self.state(), {"enabled": False, "calibrated": False, "below": 7})
        set_brand(self.tmp / P, gradeCalibrated=True, discardBelow=5)
        self.assertEqual(self.state(), {"enabled": False, "calibrated": True, "below": 5})

    def test_switching_on_is_refused_until_calibrated_and_off_is_accepted(self):
        with self.assertRaises(GimgError) as caught:
            orders.set_auto_discard(P, True)
        self.assertEqual(caught.exception.code, "brand.not_calibrated")
        self.assertFalse(orders.set_auto_discard(P, False)["enabled"])

    def test_the_sheet_is_the_default_and_only_counts_when_calibrated(self):
        sheet_default(self.tmp / P, True)
        self.assertFalse(self.state()["enabled"])
        set_brand(self.tmp / P, gradeCalibrated=True)
        self.assertTrue(self.state()["enabled"])

    def test_the_switch_overrides_the_sheet_without_writing_the_persons_files(self):
        root = self.tmp / P
        set_brand(root, gradeCalibrated=True)
        for default in (True, False):
            sheet_default(root, default)
            files = [(root / n).read_bytes() for n in ("marca.json", "galivelop-images.json")]
            self.assertEqual(orders.set_auto_discard(P, not default)["enabled"], not default)
            self.assertEqual(self.state()["enabled"], not default)
            self.assertEqual(files, [(root / n).read_bytes() for n in ("marca.json", "galivelop-images.json")])
        orders.set_auto_discard(P, True)
        set_brand(root, gradeCalibrated=False)  # calibration withdrawn: a stored "on" is not enough
        self.assertFalse(self.state()["enabled"])


class AutoDiscardWorker(CoreBase):
    def run_with(self, value, on=True, **order):
        set_brand(self.tmp / P, gradeCalibrated=True)
        if on:
            orders.set_auto_discard(P, True)
        res = {"image": "x.png", "score": value, "traits": [], "unmeasured": []}
        self.submit(brand_order(**order))
        with mock.patch.object(grade, "grade", lambda *a, **k: res):
            worker.run()
        return orders.get(P, K, PR)

    def test_switched_off_nothing_is_discarded(self):
        order = self.run_with(6.0, on=False)
        self.assertFalse(orders.auto_discard_state(P)["enabled"])
        self.assertEqual([a["state"] for a in order["attempts"]], ["new", "new"])

    def test_under_the_threshold_is_discarded_and_a_whole_batch_is_not_a_failure(self):
        order = self.run_with(6.0)
        for item in order["attempts"]:
            self.assertEqual((item["state"], item["reason"]), ("discarded", {"trait": "score", "text": "6.0"}))
            self.assertTrue(item["image"].startswith("discarded/"))
        self.assertNotIn("failures", order)
        self.assertNotIn("failed", order["batches"][0])

    def test_under_5_counts_only_the_grade_failure(self):
        order = self.run_with(2.0)
        self.assertEqual([a["state"] for a in order["attempts"]], ["discarded", "discarded"])
        self.assertEqual(order["failures"]["count"], 1)
        self.assertNotIn("failed", order["batches"][0])

    def test_at_the_threshold_it_stays(self):
        order = self.run_with(7.0)
        self.assertEqual([a["state"] for a in order["attempts"]], ["new", "new"])

    def test_the_chosen_one_is_never_discarded(self):
        self.run_with(6.0, on=False, count=1)
        orders.choose(P, K, PR, 1)
        orders.set_auto_discard(P, True)
        self.assertFalse(orders.auto_discard(P, K, PR, 1))
        self.assertEqual(orders.get(P, K, PR)["attempts"][0]["state"], "new")

    def test_a_failure_discarding_never_fails_the_entry(self):
        err = io.StringIO()
        with mock.patch.object(orders, "auto_discard", side_effect=RuntimeError("boom")), \
                contextlib.redirect_stderr(err), mock.patch.dict(os.environ, {"GIMG_LANG": "en"}):
            self.run_with(6.0, count=1)
        self.assertEqual(queue.get(1)["state"], "done")
        self.assertIn("could not apply the automatic discard to entry 1: boom", err.getvalue())


class AutoDiscardApi(WriteBase):
    def setUp(self):
        super().setUp()
        (self.root / "marca.json").write_text(json.dumps(SHEET))
        set_brand(self.root, sheet="marca.json")

    def test_state_and_switch_routes(self):
        url = "/api/projects/%s/auto-discard" % NAME
        self.assertEqual(self.ok("GET", url), {"enabled": False, "calibrated": False, "below": 7})
        with mock.patch.dict(os.environ, {"GIMG_LANG": "en"}):
            self.bad("POST", url, {"enabled": True}, 409, "brand.not_calibrated")
        self.bad("POST", url, {"enabled": "yes"}, 400, "api.bad_param")
        self.bad("POST", url, {}, 400, "api.bad_param")
        set_brand(self.root, gradeCalibrated=True)
        self.assertEqual(self.ok("POST", url, {"enabled": True}), {"enabled": True, "calibrated": True, "below": 7})
        self.assertTrue(self.ok("GET", url)["enabled"])
