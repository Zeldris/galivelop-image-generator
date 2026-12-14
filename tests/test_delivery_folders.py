"""0.10.0 step 2: delivery by folders of a project with a brand sheet (items 4-9 of the contract)."""
import copy
import json
import unittest
from pathlib import Path
from unittest import mock

from gimg import compose, delivery, orders, server
from gimg.errors import GimgError
from tests.test_brand_orders import SHEET
from tests.test_delivery import DeliveryBase

ROOT = "uploads/images/a-banner.png"
HOSTILE = (("a\nb", "path.control"), ("a\x00b", "path.nul"), ("/etc/x", "path.absolute"), ("~/x", "path.tilde"),
           ("../x", "path.dotdot"), ("out/x", "path.outside"))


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

    def score(self, attempt, value, mode="brand"):
        orders._modify("proj", "a", "banner", lambda order: orders._attempt(order, attempt).update(mode=mode))
        orders.set_score("proj", "a", "banner", attempt, {"value": value, "traits": [], "unmeasured": ["glyphs"]})

    def test_an_informative_grade_does_not_move_a_file_to_pending(self):
        self.score(self.ids[0], 8, mode="free")
        self.assertEqual(delivery.sync("proj", "a", "banner")["pending"], [])

    # 4: replacing and undo
    def test_replace_keeps_the_previous_in_approved(self):
        one, two, _ = self.ids
        self.assertIsNone(self.choose(one)["replaced"])
        got = self.choose(two)
        self.assertEqual(got["replaced"], {"attempt": one, "movedTo": self.rel("aprobadas", one)})
        self.assertEqual(self.file(ROOT).read_bytes(), self.image(two))
        self.assertEqual(self.file(self.rel("aprobadas", one)).read_bytes(), self.image(one))

    def test_a_file_delivered_without_hashes_is_still_the_root(self):
        self.choose(self.ids[0])
        data = self.manifest()
        del data["files"]  # as 0.9.x, or a project that had no sheet yet, left it
        path = self.projects["proj"] / "galivelop-images.manifest.json"
        path.write_text(json.dumps(data))
        self.assertEqual(delivery.status("proj", "a", "banner")["root"], ROOT)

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

    # recomposing
    def compose(self, attempt):
        """`compose.recompose` with a render that appends to the raw image (no external tools)."""
        cfg = json.loads(self.config().read_text())
        cfg["profiles"]["banner"]["compose"] = {"template": "t.svg", "fields": ["title"]}
        self.config().write_text(json.dumps(cfg))
        self.renders = getattr(self, "renders", 0) + 1

        def render(root, profile_cfg, raw_path, out_path, *args, **kw):
            out_path.write_bytes(raw_path.read_bytes() + b"composed %d" % self.renders)
            return {"fit": "cover"}

        with mock.patch.object(compose, "render", render):
            return compose.recompose("proj", "a", "banner", attempt)

    def forget_hashes(self):
        """The manifest and folder as a delivery made before ``files`` left them."""
        path = self.projects["proj"] / "galivelop-images.manifest.json"
        data = self.manifest()
        del data["files"]
        path.write_text(json.dumps(data))
        self.file("uploads/images/LEEME.md").unlink()

    def contents(self):
        return {p.read_bytes() for p in self.file("uploads/images").rglob("*.png")}

    def test_recompose_of_a_delivery_without_hashes(self):
        one = self.ids[0]
        self.choose(one)
        self.forget_hashes()
        self.assertEqual(self.compose(one)["delivered"], ROOT)
        self.assertEqual(self.file(ROOT).read_bytes(), self.image(one))
        self.assertTrue(self.image(one).endswith(b"composed 1"))

    def test_recompose_keeps_a_hand_changed_file_without_hashes(self):
        one = self.ids[0]
        self.choose(one)
        self.forget_hashes()
        self.file(ROOT).write_bytes(b"mine")
        error = self.fails(self.compose, one)
        self.assertEqual((error.code, error.params["path"]), ("delivery.foreign_file", ROOT))
        self.assertEqual(self.file(ROOT).read_bytes(), b"mine")

    def test_recompose_of_an_approved_not_chosen_updates_its_copy(self):
        one, two, _ = self.ids
        self.choose(one)
        delivery.approve("proj", "a", "banner", two)
        old = self.image(two)
        self.assertNotIn("delivered", self.compose(two))
        self.assertEqual(self.file(self.rel("aprobadas", two)).read_bytes(), self.image(two))
        previous = self.rel("aprobadas", two).replace(".png", "-2.png")
        self.assertEqual(self.file(previous).read_bytes(), old)
        self.assertIn(previous, self.manifest()["files"])
        self.assertEqual(self.file(ROOT).read_bytes(), self.image(one))

    def discarded_copies(self, composed=1):
        one = self.ids[0]
        delivery.approve("proj", "a", "banner", one)
        every = {self.image(one)}
        for _ in range(composed):
            self.compose(one)
            every.add(self.image(one))
        orders.mark("proj", "a", "banner", one, "discarded")
        self.assertEqual(delivery.sync("proj", "a", "banner")["discards"], composed + 1)
        orders.mark("proj", "a", "banner", one, "candidate")
        return one, every

    def test_restoring_several_copies_keeps_them_all(self):
        one, every = self.discarded_copies(composed=2)  # with two, rewriting aprobadas/ cannot save the overwritten one
        state = delivery.sync("proj", "a", "banner")
        self.assertEqual((state["discards"], len(state["approved"])), (0, 3))
        self.assertEqual(self.contents(), every)
        self.assertEqual(self.file(self.rel("aprobadas", one)).read_bytes(), self.image(one))

    def test_choosing_a_restored_attempt_keeps_the_older_copy(self):
        one, every = self.discarded_copies()
        self.choose(one)
        self.assertEqual(self.contents(), every)
        self.assertEqual(self.file(ROOT).read_bytes(), self.image(one))

    # hostile paths
    def test_hostile_piece_delivery_is_refused(self):
        (self.projects["proj"] / "out").symlink_to(self.projects["proj"].parent)
        path = self.projects["proj"] / "marca.json"
        original = json.loads(path.read_text())
        order = {**orders.get("proj", "a", "banner"), "mode": "brand", "piece": "cover"}
        project = delivery.projects.get("proj")
        delivery.folders.base_dir(project, order)  # the sheet is valid: only the value below breaks it
        for value, code in HOSTILE:
            with self.subTest(value=value):
                sheet = copy.deepcopy(original)
                sheet["pieceTypes"]["cover"]["delivery"] = value
                path.write_text(json.dumps(sheet))
                error = self.fails(delivery.folders.base_dir, project, order)
                # the schema of the sheet refuses all of them but the link, which only the guard of the path can see
                self.assertEqual(error.code, code if code == "path.outside" else "brandsheet.invalid")

    def test_hostile_files_keys_are_refused(self):
        self.choose(self.ids[0])
        (self.projects["proj"] / "out").symlink_to(self.projects["proj"].parent)
        path = self.projects["proj"] / "galivelop-images.manifest.json"
        original = self.manifest()
        for value, code in HOSTILE:
            data = copy.deepcopy(original)
            data["files"][value] = dict(original["files"][ROOT])
            path.write_text(json.dumps(data))
            for call in (delivery.status, delivery.sync):
                with self.subTest(value=value, call=call.__name__):
                    self.assertEqual(self.fails(call, "proj", "a", "banner").code, code)

    # 2: the folder of the piece
    def test_piece_folder_is_used_by_brand_orders(self):
        sheet = json.loads((self.projects["proj"] / "marca.json").read_text())
        sheet["pieceTypes"]["cover"]["delivery"] = "web/covers"
        (self.projects["proj"] / "marca.json").write_text(json.dumps(sheet))
        order = orders.get("proj", "a", "banner")
        self.assertEqual(delivery.folders.base_dir(delivery.projects.get("proj"), order), "uploads/images")
        order.update(mode="brand", piece="cover")
        self.assertEqual(delivery.folders.base_dir(delivery.projects.get("proj"), order), "web/covers")

    # FM.T: `qualifies` takes the copy out of pendiente/ in every way an attempt stops qualifying
    def pending_copy(self):
        return self.file(self.rel("pendiente", self.ids[0]))

    def test_the_copy_leaves_pending_when_the_grade_drops(self):
        self.score(self.ids[0], 8)
        delivery.sync("proj", "a", "banner")
        self.assertTrue(self.pending_copy().is_file())
        self.score(self.ids[0], 5)
        self.assertEqual(delivery.sync("proj", "a", "banner")["pending"], [])
        self.assertFalse(self.pending_copy().exists())

    def test_the_copy_leaves_pending_when_the_threshold_rises(self):
        self.score(self.ids[0], 8)
        delivery.sync("proj", "a", "banner")
        self.assertTrue(self.pending_copy().is_file())
        cfg = json.loads(self.config().read_text())
        cfg["brand"]["discardBelow"] = 9
        self.config().write_text(json.dumps(cfg))
        self.assertEqual(delivery.sync("proj", "a", "banner")["pending"], [])
        self.assertFalse(self.pending_copy().exists())

    def test_the_copy_leaves_pending_when_the_unmeasured_traits_are_judged(self):
        self.score(self.ids[0], 8)
        delivery.sync("proj", "a", "banner")
        self.assertTrue(self.pending_copy().is_file())
        orders._modify("proj", "a", "banner", lambda order: orders._attempt(order, self.ids[0]).update(
            human={"glyphs": {"value": 8}, "horizon": {"value": 8}}))
        self.assertEqual(delivery.sync("proj", "a", "banner")["pending"], [])
        self.assertFalse(self.pending_copy().exists())

    # FM.T: `delivered_file` believes the manifest while the file is there
    def test_delivered_file_follows_the_manifest_when_the_folder_changes(self):
        self.choose(self.ids[0])
        self.assertEqual(delivery.delivered_file("proj", "a", "banner"), ROOT)
        sheet = json.loads((self.projects["proj"] / "marca.json").read_text())
        sheet["pieceTypes"]["cover"]["delivery"] = "web/covers"
        (self.projects["proj"] / "marca.json").write_text(json.dumps(sheet))
        orders._modify("proj", "a", "banner", lambda order: order.update(mode="brand", piece="cover"))
        self.assertEqual(delivery.delivered_file("proj", "a", "banner"), ROOT)  # the recorded file still exists
        self.file(ROOT).unlink()
        self.assertEqual(delivery.delivered_file("proj", "a", "banner"), "web/covers/a-banner.png")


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

    def test_the_list_counts_the_delivery_of_each_order_and_survives_a_broken_manifest(self):
        for key in ("a", "b"):
            self.ok("POST", self.orders_url(), {"key": key, "profile": "banner", "prompt": "a cat", "count": 2}, 201)
        self.cli("work")
        url = "/api/projects/%s/orders/banner/a" % NAME
        first, second = [a["id"] for a in self.ok("GET", url)["attempts"]]
        self.ok("POST", url + "/choose", {"attempt": first})
        self.ok("POST", url + "/attempts/%d/approve" % second)
        got = {o["key"]: o["delivery"] for o in self.ok("GET", self.orders_url())}
        self.assertEqual(got, {"a": {"delivered": True, "approved": 1, "pending": 0},
                               "b": {"delivered": False, "approved": 0, "pending": 0}})
        manifest = self.root / json.loads((self.root / "galivelop-images.json").read_text()).get(
            "manifest", "galivelop-images.manifest.json")
        self.assertTrue(manifest.is_file(), manifest)
        good = json.loads(manifest.read_text())

        def listed(content):
            manifest.write_text(content if isinstance(content, str) else json.dumps(content))
            return [(o["key"], "delivery" in o) for o in self.ok("GET", self.orders_url())]
        none = [("a", False), ("b", False)]
        for content in ("{", {**good, "files": []}, {**good, "files": {"a.png": "x"}}):
            self.assertEqual(listed(content), none, content)
        for rel in ("../x.png", "a\x00b", "/etc/passwd"):
            hostile = {**good["files"], rel: {"key": "b", "profile": "banner", "where": "root"}}
            self.assertEqual(listed({**good, "files": hostile}), [("a", True), ("b", False)], rel)
        images = {**good["images"], "b": {"banner": {"file": ["x"]}}}
        self.assertEqual(listed({**good, "images": images}), [("a", True), ("b", False)])
        odd = {**good["files"], "odd.png": {"key": [], "profile": "banner"}}
        self.assertEqual(listed({**good, "files": odd}), [("a", True), ("b", True)])
        manifest.write_text(json.dumps(good))
        real = Path.is_file

        def denied(path):  # Python < 3.14 raises instead of answering False
            if path.parent.name == "aprobadas":
                raise PermissionError(13, "denied", str(path))
            return real(path)
        with mock.patch.object(Path, "is_file", denied):
            self.assertEqual(listed(good), [("a", False), ("b", True)])


if __name__ == "__main__":
    unittest.main()
