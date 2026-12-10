"""0.10.0 (Q-20): a free attempt of a project with a brand sheet gets an informative grade: stored, but it never fails,
stops, discards nor moves a delivery file."""
import json
import os
from unittest import mock

from gimg import delivery, failures, grade, orders, queue, worker
from tests.test_batches import free
from tests.test_brand_orders import CoreBase
from tests.test_delivery_folders import DeliveryBase, Folders
from tests.test_worker_grade import result


class FreeGrade(CoreBase):
    def run_worker(self, score):
        with mock.patch.object(grade, "grade", lambda *a, **kw: result(score)), \
                mock.patch.dict(os.environ, {"GIMG_LANG": "en"}):
            worker.run()

    def attempts(self):
        return orders.get("proj", "libre", "banner")["attempts"]

    def config(self, **brand):
        path = self.tmp / "proj" / "galivelop-images.json"
        cfg = json.loads(path.read_text())
        cfg["brand"] = brand
        path.write_text(json.dumps(cfg))

    def test_a_free_attempt_of_a_project_with_a_sheet_is_graded(self):
        self.submit(free(count=1))
        self.run_worker(6.5)
        [att] = self.attempts()
        self.assertEqual((att["score"]["value"], att["score"]["unmeasured"], att["state"]), (6.5, ["frame"], "new"))
        self.assertTrue(att["score"]["sheetVersion"])
        self.assertTrue(orders.informative(att))

    def test_without_a_sheet_a_free_attempt_is_not_graded(self):
        self.config()
        self.submit(free(count=1))
        self.run_worker(6.5)
        self.assertNotIn("score", self.attempts()[0])

    def test_a_free_9_does_not_stop_its_batch(self):
        self.submit(free(count=2))
        self.run_worker(9.5)
        self.assertEqual([queue.get(i)["state"] for i in (1, 2)], ["done", "done"])
        self.assertEqual([a["score"]["value"] for a in self.attempts()], [9.5, 9.5])

    def test_a_low_free_grade_neither_fails_nor_is_discarded(self):
        path = self.tmp / "proj" / "galivelop-images.json"
        sheet = json.loads(path.read_text())["brand"]["sheet"]
        self.config(sheet=sheet, gradeCalibrated=True)
        orders.set_auto_discard("proj", True)
        self.submit(free(count=1))
        with mock.patch.object(failures, "fail_on_score") as fail:
            self.run_worker(1.0)
        fail.assert_not_called()
        order = orders.get("proj", "libre", "banner")
        self.assertEqual((order["attempts"][0]["state"], order.get("failures")), ("new", None))
        self.assertEqual(orders.discard_proposal("proj", "libre", "banner")["attempts"], [])

    def test_a_free_attempt_is_never_one_to_discard_by_grade(self):
        # a derived free attempt can end in a brand order (crop to another order)
        item = {"id": 1, "state": "new", "mode": "free", "score": {"value": 1.0}}
        self.assertIsNone(orders._grade_under({"chosen": None}, item, 7))


class FreeDelivery(DeliveryBase):
    setUp = Folders.setUp

    def test_an_informative_grade_does_not_move_a_file_to_pending(self):
        orders.set_score("proj", "a", "banner", self.ids[0], {"value": 8, "traits": [], "unmeasured": ["glyphs"]})
        self.assertEqual(delivery.sync("proj", "a", "banner")["pending"], [])
