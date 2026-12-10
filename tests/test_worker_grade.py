"""0.9.0 step 3b: the worker grades the attempts of brand entries (`orders.set_score`), stops a batch at 9 and never fails."""
import contextlib
import io
import json
import os
from unittest import mock

from gimg import failures, grade, orders, queue, worker
from tests.test_batches import free
from tests.test_brand_orders import CoreBase, brand_order

TRAITS = [{"id": "palette", "value": 0.9, "weight": 1.0, "score": 9.0}]


def result(score):
    return {"image": "x.png", "score": score, "traits": TRAITS if score is not None else [], "unmeasured": ["frame"]}


class WorkerGrade(CoreBase):
    def run_worker(self, score=None, fail=None):
        seen = []

        def fake(image, palette=None, refs=(), traits=None):
            seen.append(str(image))
            if fail:
                raise fail
            return result(score)

        err = io.StringIO()
        with mock.patch.object(grade, "grade", fake), contextlib.redirect_stderr(err), \
                mock.patch.dict(os.environ, {"GIMG_LANG": "en"}):
            worker.run()
        return seen, err.getvalue()

    def attempts(self, key="portada/uno"):
        return orders.get("proj", key, "banner")["attempts"]

    def test_a_brand_attempt_gets_its_grade_and_breakdown(self):
        self.submit(brand_order(count=1))
        seen, _ = self.run_worker(6.5)
        [att] = self.attempts()
        self.assertEqual(att["score"], {"value": 6.5, "traits": TRAITS, "unmeasured": ["frame"],
                                        "sheetVersion": att["sheetVersion"]})
        self.assertEqual(att["state"], "new")
        self.assertEqual(seen, [str(orders.raw_image("proj", "portada/uno", "banner", att))])

    def test_no_grade_stores_nothing(self):
        self.submit(brand_order(count=1))
        self.run_worker(None)
        self.assertNotIn("score", self.attempts()[0])

    def test_the_entry_is_done_only_once_the_attempt_has_its_grade(self):
        self.submit(brand_order(count=1))
        seen = []
        finish = queue.finish

        def spy(entry_id, state, **kw):
            [att] = self.attempts()
            seen.append((state, (att.get("score") or {}).get("value"), self.order_failures()))
            return finish(entry_id, state, **kw)

        config = self.tmp / "proj" / "galivelop-images.json"
        cfg = json.loads(config.read_text())
        cfg["brand"]["gradeCalibrated"] = True  # only then does a low grade count
        config.write_text(json.dumps(cfg))
        with mock.patch.object(queue, "finish", spy):
            self.run_worker(3.0)
        self.assertEqual(seen, [("done", 3.0, 1)])

    def order_failures(self):
        return orders.get("proj", "portada/uno", "banner").get("failures", {}).get("count", 0)

    def test_a_grade_of_9_stops_the_batch(self):
        self.submit(brand_order(count=3))
        self.run_worker(9.5)
        self.assertEqual([queue.get(i)["state"] for i in (1, 2, 3)], ["done", "cancelled", "cancelled"])
        self.assertEqual(queue.get(2)["stoppedBy"], 1)
        self.assertEqual(len(self.attempts()), 1)

    def test_a_draft_is_not_graded_nor_stops_its_batch(self):
        self.submit(brand_order(count=2), draft=True)
        with mock.patch.object(failures, "fail_on_score") as fail:
            seen, _ = self.run_worker(9.5)
        self.assertEqual(seen, [])
        fail.assert_not_called()
        self.assertEqual([queue.get(i)["state"] for i in (1, 2)], ["done", "done"])
        self.assertTrue(all("score" not in a for a in self.attempts()))

    def test_the_grade_keeps_the_version_of_the_sheet_it_was_graded_with(self):
        self.submit(brand_order(count=1))
        with mock.patch("gimg.brandsheet.resolve", return_value={"version": "hojanueva123", "acceptance": {}}):
            self.run_worker(6.5)
        [att] = self.attempts()
        self.assertNotEqual(att["sheetVersion"], "hojanueva123")
        self.assertEqual(att["score"]["sheetVersion"], "hojanueva123")

    def test_project_inputs_gets_the_language(self):
        self.submit(brand_order(count=1))
        inputs = grade.project_inputs
        with mock.patch.object(grade, "project_inputs", side_effect=inputs) as spy, \
                mock.patch.object(grade, "grade", return_value=result(6.5)):
            worker.run(lang="es")
        self.assertEqual(spy.call_args.kwargs.get("lang"), "es")

    def test_every_grade_reaches_the_failure_counter(self):
        self.submit(brand_order(count=2))
        with mock.patch.object(failures, "reset_on_score") as reset:
            self.run_worker(3.0)
        self.assertEqual([queue.get(i)["state"] for i in (1, 2)], ["done", "done"])
        self.assertEqual([c.args[3] for c in reset.call_args_list], [{"value": 3.0, "traits": TRAITS,
                         "unmeasured": ["frame"], "sheetVersion": self.attempts()[0]["sheetVersion"]}] * 2)

    def test_a_grade_failure_neither_fails_the_entry_nor_loses_the_attempt(self):
        self.submit(brand_order(count=1))
        _, err = self.run_worker(fail=RuntimeError("boom"))
        self.assertEqual(queue.get(1)["state"], "done")
        [att] = self.attempts()
        self.assertNotIn("score", att)
        self.assertIn("could not grade entry 1: boom", err)

    def test_a_free_order_of_a_project_with_a_sheet_is_graded(self):
        self.submit(free(key="libre"))
        seen, _ = self.run_worker(9.5)
        self.assertEqual(len(seen), 1)
        self.assertEqual(self.attempts("libre")[0]["score"]["value"], 9.5)
