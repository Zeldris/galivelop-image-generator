"""0.9.0 step 4: discarding moves the files to `discarded/`, a grade under 5 is a failure (once per batch) and the
proposed discard is off until the grade is calibrated."""
import json

from unittest import mock

from gimg import failures, grade, orders, worker
from tests.test_brand_orders import CoreBase, brand_order
from tests.test_failures import FailBase, K, P, PR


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

    def test_a_free_attempt_is_moved_too(self):
        from tests.test_batches import free
        self.submit(free(key="libre", count=1))
        from gimg import worker
        worker.run()
        item = orders.mark(P, "libre", PR, 1, "discarded")
        self.assertTrue(item["image"].startswith("discarded/"))
        self.assertTrue(orders.attempt_image(P, "libre", PR, item).is_file())


class FailOnScore(FailBase):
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
    def run_with(self, value):
        res = {"image": "x.png", "score": value, "traits": [], "unmeasured": []}
        self.submit(brand_order())
        with mock.patch.object(grade, "grade", lambda *a, **k: res):
            worker.run()
        return orders.get(P, K, PR)

    def test_a_low_grade_counts_one_failure_for_the_batch(self):
        order = self.run_with(2.0)
        self.assertEqual(order["failures"]["count"], 1)  # two attempts under 5, one failure
        self.assertEqual(order["failures"]["reasons"][0]["text"], "2.0")

    def test_a_good_grade_counts_nothing(self):
        self.assertNotIn("failures", self.run_with(6.0))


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

    def test_it_is_off_until_the_grade_is_calibrated(self):
        self.graded_order(2.0, 6.0)
        self.assertEqual(orders.discard_proposal(P, K, PR), {"enabled": False, "below": 7, "attempts": []})
        self.assertEqual(orders.discard_proposed(P, K, PR)["attempts"], [])
        self.assertEqual([a["state"] for a in orders.get(P, K, PR)["attempts"]], ["new", "new"])

    def test_calibrated_it_lists_what_is_under_7_and_applies_it(self):
        self.graded_order(2.0, 8.0)
        self.calibrate()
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

    def test_a_free_order_has_no_proposal(self):
        from tests.test_batches import free
        from gimg import worker
        self.submit(free(key="libre", count=1))
        worker.run()
        orders.set_score(P, "libre", PR, 1, graded(1.0))
        self.calibrate()
        self.assertFalse(orders.discard_proposal(P, "libre", PR)["enabled"])
