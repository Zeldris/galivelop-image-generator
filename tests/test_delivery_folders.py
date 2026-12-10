"""0.10.0 step 2: delivery by folders of a project with a brand sheet (items 4-9 of the contract)."""
import copy
import json
import unittest

from gimg import delivery, orders, server
from gimg.errors import GimgError
from tests.test_brand_orders import SHEET
from tests.test_delivery import DeliveryBase

ROOT = "uploads/images/a-banner.png"


class Folders(DeliveryBase):
    def setUp(self):
        super().setUp()
        sheet = copy.deepcopy(SHEET)
        sheet["pieceTypes"]["cover"]["profile"] = "banner"
        (self.projects["proj"] / "marca.json").write_text(json.dumps(sheet))
        cfg = json.loads(self.config().read_text())
        cfg["brand"] = {"sheet": "marca.json"}
        self.config().write_text(json.dumps(cfg))
        self.ids = self.attempts(3)

    def rel(self, folder, attempt):
        return "uploads/images/%s/a-banner-q%d.png" % (folder, attempt)

    def image(self, attempt):
        item = next(a for a in orders.get("proj", "a", "banner")["attempts"] if a["id"] == attempt)
        return orders.attempt_image("proj", "a", "banner", item).read_bytes()

    def file(self, rel):
        return self.delivered(rel)

    def choose(self, attempt, **kw):
        return delivery.choose("proj", "a", "banner", attempt, **kw)

    def fails(self, call, *args, **kw):
        with self.assertRaises(GimgError) as caught:
            call(*args, **kw)
        return caught.exception

    def score(self, attempt, value):
        orders.set_score("proj", "a", "banner", attempt, {"value": value, "traits": [], "unmeasured": ["glyphs"]})

    # 4: replacing and undo
    def test_replace_keeps_the_previous_in_approved(self):
        one, two, _ = self.ids
        self.assertIsNone(self.choose(one)["replaced"])
        got = self.choose(two)
        self.assertEqual(got["replaced"], {"attempt": one, "movedTo": self.rel("aprobadas", one)})
        self.assertEqual(self.file(ROOT).read_bytes(), self.image(two))
        self.assertEqual(self.file(self.rel("aprobadas", one)).read_bytes(), self.image(one))

    def test_undo_to_none_keeps_the_removed_one(self):
        one = self.ids[0]
        self.choose(one)
        delivery.undo("proj", "a", "banner")
        self.assertFalse(self.file(ROOT).exists())
        self.assertEqual(self.file(self.rel("aprobadas", one)).read_bytes(), self.image(one))
        self.assertNotIn("a", self.manifest()["images"])

    def test_undo_restores_the_previous_and_moves_the_other(self):
        one, two, _ = self.ids
        self.choose(one)
        self.choose(two)
        delivery.undo("proj", "a", "banner")
        self.assertEqual(self.file(ROOT).read_bytes(), self.image(one))
        self.assertTrue(self.file(self.rel("aprobadas", two)).is_file())
        self.assertFalse(self.file(self.rel("aprobadas", one)).exists())

    def test_a_failed_write_reverts_order_and_files(self):
        one, two, _ = self.ids
        self.choose(one)
        self.file("uploads/images/LEEME.md").unlink()
        self.file("uploads/images/LEEME.md").mkdir()
        self.fails(self.choose, two)
        self.assertEqual(self.state()[0], one)
        self.assertEqual(self.file(ROOT).read_bytes(), self.image(one))
        self.assertFalse(self.file(self.rel("aprobadas", one)).exists())

    # 5: approve without choosing
    def test_approve_copies_without_touching_the_root(self):
        one, two, _ = self.ids
        self.choose(one)
        self.assertTrue(delivery.approve("proj", "a", "banner", two)["approved"])
        self.assertEqual(self.file(self.rel("aprobadas", two)).read_bytes(), self.image(two))
        self.assertEqual(self.file(ROOT).read_bytes(), self.image(one))
        orders.mark("proj", "a", "banner", self.ids[2], "discarded")
        self.assertEqual(self.fails(delivery.approve, "proj", "a", "banner", self.ids[2]).code,
                         "order.choose_discarded")

    # 6: pendiente and descartes
    def test_pending_then_discarded_then_restored(self):
        one, two, three = self.ids
        self.score(one, 8)
        self.score(two, 5)
        state = delivery.sync("proj", "a", "banner")
        self.assertEqual(state["pending"], [self.rel("pendiente", one)])
        for attempt in (one, three):
            orders.mark("proj", "a", "banner", attempt, "discarded")
        state = delivery.sync("proj", "a", "banner")
        self.assertEqual((state["pending"], state["discards"]), ([], 1))  # `three` was never delivered
        self.assertTrue(self.file(self.rel("descartes", one)).is_file())
        self.assertFalse(self.file(self.rel("pendiente", one)).exists())
        orders.mark("proj", "a", "banner", one, "candidate")
        state = delivery.sync("proj", "a", "banner")
        self.assertEqual((state["pending"], state["discards"]), ([self.rel("pendiente", one)], 0))

    # 7: no svg source
    def test_svg_is_reported_empty_and_not_created(self):
        self.choose(self.ids[0])
        self.assertEqual(delivery.status("proj", "a", "banner")["svg"], [])
        self.assertFalse(self.file("uploads/images/svg").exists())

    # 8: LEEME
    def test_readme_lists_every_order_of_the_folder(self):
        one = self.ids[0]
        self.score(one, 8)
        self.choose(one)
        other = self.attempts(1, key="b")[0]
        delivery.choose("proj", "b", "banner", other)
        text = delivery.readme("proj", "a", "banner")["text"]
        self.assertIn("a-banner.png", text)
        self.assertIn("b-banner.png", text)
        self.assertIn("| q%d | 5 | 8 |" % one, text)

    # 9: foreign files
    def test_foreign_root_fails_and_changes_nothing(self):
        one = self.ids[0]
        self.file(ROOT).parent.mkdir(parents=True)
        self.file(ROOT).write_bytes(b"mine")
        error = self.fails(self.choose, one)
        self.assertEqual((error.code, error.params["path"]), ("delivery.foreign_file", ROOT))
        self.assertEqual(server.status_for(error.code), 409)
        self.assertEqual((self.file(ROOT).read_bytes(), self.state()[0]), (b"mine", None))
        self.choose(one, force=True)
        self.assertEqual(self.file("uploads/images/aprobadas/a-banner-ajeno.png").read_bytes(), b"mine")
        self.assertEqual(self.file(ROOT).read_bytes(), self.image(one))

    def test_hand_changed_files_are_foreign(self):
        one, two, _ = self.ids
        self.choose(one)
        for rel in (ROOT, "uploads/images/LEEME.md"):
            original = self.file(rel).read_bytes()
            self.file(rel).write_bytes(b"edited")
            error = self.fails(self.choose, two)
            self.assertEqual((error.code, error.params["path"]), ("delivery.foreign_file", rel))
            self.assertEqual(self.state()[0], one)
            self.file(rel).write_bytes(original)
        self.file("uploads/images/LEEME.md").write_bytes(b"notes")
        self.choose(two, force=True)
        self.assertEqual(self.file("uploads/images/LEEME.md.bak").read_bytes(), b"notes")

    def test_foreign_subfolder_target_fails(self):
        one = self.ids[0]
        rel = self.rel("aprobadas", one)
        self.file(rel).parent.mkdir(parents=True)
        self.file(rel).write_bytes(b"mine")
        error = self.fails(delivery.approve, "proj", "a", "banner", one)
        self.assertEqual((error.code, error.params["path"]), ("delivery.foreign_file", rel))
        self.assertNotIn("approved", orders.get("proj", "a", "banner")["attempts"][0])
        delivery.approve("proj", "a", "banner", one, force=True)
        self.assertEqual(self.file(self.rel("aprobadas", one)).read_bytes(), self.image(one))
        self.assertEqual(self.file("uploads/images/aprobadas/a-banner-ajeno.png").read_bytes(), b"mine")

    # 2: the folder of the piece
    def test_piece_folder_is_used_by_brand_orders(self):
        sheet = json.loads((self.projects["proj"] / "marca.json").read_text())
        sheet["pieceTypes"]["cover"]["delivery"] = "web/covers"
        (self.projects["proj"] / "marca.json").write_text(json.dumps(sheet))
        order = orders.get("proj", "a", "banner")
        self.assertEqual(delivery.folders.base_dir(delivery.projects.get("proj"), order), "uploads/images")
        order.update(mode="brand", piece="cover")
        self.assertEqual(delivery.folders.base_dir(delivery.projects.get("proj"), order), "web/covers")


from tests.test_server_write import NAME, WriteBase  # noqa: E402


class Api(WriteBase):
    def setUp(self):
        super().setUp()
        sheet = copy.deepcopy(SHEET)
        sheet["pieceTypes"]["cover"]["profile"] = "banner"
        (self.root / "marca.json").write_text(json.dumps(sheet))
        path = self.root / "galivelop-images.json"
        cfg = json.loads(path.read_text())
        cfg["brand"] = {"sheet": "marca.json"}
        path.write_text(json.dumps(cfg))

    def test_approve_choose_force_readme_and_order(self):
        self.ok("POST", self.orders_url(), {"key": "a", "profile": "banner", "prompt": "a cat"}, 201)
        self.cli("work")
        url = "/api/projects/%s/orders/banner/a" % NAME
        first = self.ok("GET", url)["attempts"][0]["id"]
        self.ok("POST", url + "/attempts/%d/approve" % first)
        target = self.root / "uploads/images/a-banner.png"
        target.write_bytes(b"mine")
        self.bad("POST", url + "/choose", {"attempt": first}, 409, "delivery.foreign_file")
        got = self.ok("POST", url + "/choose", {"attempt": first, "force": True})
        self.assertIn("replaced", got)
        shown = self.ok("GET", url)["delivery"]
        self.assertEqual((shown["root"], shown["paths"]["approved"]),
                         ("uploads/images/a-banner.png", "uploads/images/aprobadas"))
        self.assertIn("a-banner.png", self.ok("GET", url + "/delivery/readme")["text"])


if __name__ == "__main__":
    unittest.main()
