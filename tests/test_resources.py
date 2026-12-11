"""Resources of a project and its reference list (0.10.0 step 6b): listing, change_reference, API and CLI."""
import contextlib
import copy
import io
import json
import unittest

from unittest import mock

from gimg import brand, brandshop, cli, delivery, orders, paths, resources as R, sheetedit
from gimg.errors import GimgError
from tests.test_brand_orders import SHEET
from tests.test_brandsheet import PORTAL, Env
from tests.test_delivery import DeliveryBase
from tests.test_server_sheet import SheetApi

ROOT = "uploads/images/a-banner.png"


class ListingTests(DeliveryBase):
    def setUp(self):
        super().setUp()
        sheet = copy.deepcopy(SHEET)
        sheet["pieceTypes"]["cover"]["profile"] = "banner"
        sheet["acceptance"] = {"references": ["refs/r.png", "refs/gone.png"]}
        (self.projects["proj"] / "marca.json").write_text(json.dumps(sheet))
        cfg = json.loads(self.config().read_text())
        cfg["brand"] = {"sheet": "marca.json"}
        self.config().write_text(json.dumps(cfg))
        self.ids = self.attempts(3)
        (self.projects["proj"] / "refs").mkdir()
        (self.projects["proj"] / "refs" / "r.png").write_bytes(b"png")

    def by_source(self, res, source):
        return [r for r in res["resources"] if r["source"] == source]

    def test_delivered_approved_references_and_dedupe(self):
        delivery.choose("proj", "a", "banner", self.ids[0])
        delivery.choose("proj", "a", "banner", self.ids[1])
        res = R.listing("proj")
        self.assertTrue(res["sheet"])
        self.assertEqual(res["references"], {"own": True, "project": "proj"})
        (root,) = self.by_source(res, "delivered")
        self.assertEqual((root["path"], root["inside"], root["referable"], root["exists"]), (ROOT, True, True, True))
        self.assertEqual(root["order"], {"profile": "banner", "key": "a", "attempt": self.ids[1]})
        (approved,) = self.by_source(res, "approved")
        self.assertIn("aprobadas", approved["path"])
        refs = {r["path"]: r for r in self.by_source(res, "reference")}
        self.assertEqual(refs["refs/r.png"]["reference"], "own")
        self.assertTrue(refs["refs/r.png"]["referable"])
        self.assertFalse(refs["refs/gone.png"]["exists"])
        self.assertEqual(refs["refs/gone.png"]["reference"], "own")
        self.assertEqual(len([r for r in res["resources"] if r["path"] == ROOT]), 1)

    def test_a_delivered_file_that_is_also_a_reference_is_marked_not_repeated(self):
        delivery.choose("proj", "a", "banner", self.ids[0])
        path = self.projects["proj"] / "marca.json"
        sheet = json.loads(path.read_text())
        sheet["acceptance"]["references"].append(ROOT)
        path.write_text(json.dumps(sheet))
        (one,) = [r for r in R.listing("proj")["resources"] if r["path"] == ROOT]
        self.assertEqual((one["source"], one["reference"]), ("delivered", "own"))

    def test_a_reference_written_another_way_is_removed_from_its_card(self):
        delivery.choose("proj", "a", "banner", self.ids[0])
        path = self.projects["proj"] / "marca.json"
        sheet = json.loads(path.read_text())
        sheet["acceptance"]["references"] = ["./" + ROOT, "refs/r.png"]
        path.write_text(json.dumps(sheet))
        (card,) = [r for r in R.listing("proj")["resources"] if r["reference"] and r["source"] == "delivered"]
        with self.assertRaises(GimgError) as ctx:
            R.change_reference("proj", "add", card["path"])
        self.assertEqual(ctx.exception.code, "resources.already_reference")
        R.change_reference("proj", "remove", card["path"])
        self.assertEqual(json.loads(path.read_text())["acceptance"]["references"], ["refs/r.png"])

    def test_chosen_without_delivery_has_no_path(self):
        orders._modify("proj", "a", "banner", lambda o: o.update(chosen=self.ids[0]))
        (item,) = self.by_source(R.listing("proj"), "chosen")
        self.assertEqual((item["path"], item["inside"], item["referable"]), (None, False, False))
        self.assertEqual(item["order"], {"profile": "banner", "key": "a", "attempt": self.ids[0]})

    def test_hostile_manifest_record_is_skipped(self):
        delivery.choose("proj", "a", "banner", self.ids[0])
        path = self.projects["proj"] / "galivelop-images.manifest.json"
        data = json.loads(path.read_text())
        data["files"]["../x.png"] = {"key": "a", "profile": "banner", "where": "root"}
        data["files"]["bad"] = "nope"
        path.write_text(json.dumps(data))
        self.assertEqual([r["path"] for r in self.by_source(R.listing("proj"), "delivered")], [ROOT])

    def test_workshop_files_in_brand_dir(self):
        cfg = json.loads(self.config().read_text())
        cfg["brand"]["dir"] = "brand"
        self.config().write_text(json.dumps(cfg))
        shop = self.projects["proj"] / "brand" / "x"
        shop.mkdir(parents=True)
        (shop / "x-emblema.svg").write_text("<svg/>")
        (shop / "other.txt").write_text("no")
        items = self.by_source(R.listing("proj"), "workshop")
        self.assertEqual([(i["path"], i["inside"], i["referable"]) for i in items],
                         [("brand/x/x-emblema.svg", True, False)])

    def test_workshop_draft_file_is_accepted_by_the_file_route(self):
        key = brand.SYSTEM_FILES[0]
        shop = paths.project_data_dir("proj") / "brand" / "x"
        shop.mkdir(parents=True)
        (shop / ("x-" + key)).write_text("<svg/>")
        (item,) = [r for r in R.listing("proj")["resources"] if r.get("workshop")]
        self.assertEqual(item["workshop"], {"slug": "x", "file": key})
        self.assertTrue(brandshop.file_path("proj", "x", item["workshop"]["file"]).is_file())

    def test_approved_entry_keeps_its_own_attempt(self):
        delivery.choose("proj", "a", "banner", self.ids[0])
        delivery.choose("proj", "a", "banner", self.ids[1])
        res = R.listing("proj")
        (root,) = self.by_source(res, "delivered")
        (approved,) = self.by_source(res, "approved")
        self.assertEqual(approved["order"]["attempt"], self.ids[0])
        self.assertEqual(root["order"]["attempt"], self.ids[1])


class ChangeTests(Env):
    def setUp(self):
        super().setUp()
        self.portal = self.project("portal", PORTAL)
        self.dev = self.project("dev", {"schemaVersion": 1, "name": "dev", "extends": "portal"})
        for root in (self.portal, self.dev):
            (root / "refs").mkdir(exist_ok=True)
            (root / "refs" / "q311.png").write_bytes(b"png")
            (root / "refs" / "n.png").write_bytes(b"png")
            (root / "refs" / "v.svg").write_text("<svg/>")

    def own(self, root):
        return json.loads((root / "marca.json").read_text()).get("acceptance", {}).get("references")

    def test_root_add_remove(self):
        R.change_reference("portal", "add", "refs/n.png")
        self.assertEqual(self.own(self.portal), ["refs/q311.png", "refs/n.png"])
        R.change_reference("portal", "remove", "refs/q311.png")
        self.assertEqual(self.own(self.portal), ["refs/n.png"])

    def test_child_transitions_q47(self):
        self.assertEqual(R.listing("dev")["references"], {"own": False, "project": "portal"})
        item = [r for r in R.listing("dev")["resources"] if r["source"] == "reference"][0]
        self.assertEqual((item["reference"], item["referenceProject"]), ("inherited", "portal"))
        self.assertEqual((item["inside"], item["referable"]), (False, False))  # it is a file of the parent
        R.change_reference("dev", "add", "refs/n.png")
        self.assertEqual(self.own(self.dev), ["refs/n.png"])
        self.assertEqual(R.listing("dev")["references"], {"own": True, "project": "dev"})
        R.change_reference("dev", "inherit")
        self.assertIsNone(self.own(self.dev))
        R.change_reference("dev", "remove", "refs/q311.png")
        self.assertEqual(self.own(self.dev), [])
        R.change_reference("dev", "add", "refs/q311.png")
        R.change_reference("dev", "add", "refs/n.png")
        self.assertEqual(self.own(self.dev), ["refs/q311.png", "refs/n.png"])

    def test_change_between_read_and_write_is_a_409(self):
        real = sheetedit.own_sheet

        def racing(project):
            out = real(project)
            sheet = json.loads((self.portal / "marca.json").read_text())
            sheet["acceptance"]["references"].append("refs/v.svg")
            (self.portal / "marca.json").write_text(json.dumps(sheet))
            return out
        with mock.patch.object(sheetedit, "own_sheet", racing), self.assertRaises(GimgError) as cm:
            R.change_reference("portal", "add", "refs/n.png")
        self.assertEqual(cm.exception.code, "brandsheet.changed")
        self.assertNotIn("refs/n.png", self.own(self.portal))

    def test_error_codes(self):
        def code(*a, **k):
            with self.assertRaises(GimgError) as cm:
                R.change_reference(*a, **k)
            return cm.exception.code
        self.assertEqual(code("portal", "add", "refs/missing.png"), "resources.not_found")
        self.assertEqual(code("portal", "add", "refs/v.svg"), "resources.not_image")
        R.change_reference("portal", "add", "refs/n.png")
        self.assertEqual(code("portal", "add", "refs/n.png"), "resources.already_reference")
        self.assertEqual(code("portal", "remove", "refs/zzz.png"), "resources.not_reference")
        self.assertEqual(code("portal", "inherit"), "resources.no_parent")
        self.assertEqual(code("portal", "add", "../x.png"), "path.dotdot")
        self.assertEqual(code("portal", "add", "/etc/passwd"), "path.absolute")
        self.assertEqual(code("portal", "bogus", "refs/n.png"), "api.bad_param")

    def test_dry_run_writes_nothing(self):
        before = (self.portal / "marca.json").read_bytes()
        res = R.change_reference("portal", "add", "refs/n.png", dry_run=True)
        self.assertTrue(res["dryRun"])
        self.assertEqual((self.portal / "marca.json").read_bytes(), before)

    def test_inherit_without_own_list_passes_sheetedit_error(self):
        with self.assertRaises(GimgError) as cm:
            R.change_reference("dev", "inherit")
        self.assertEqual(cm.exception.code, "brandsheet.not_own")


class ApiTests(SheetApi):
    def setUp(self):
        super().setUp()
        self.portal = self.project("portal", PORTAL)
        self.dev = self.project("dev", {"schemaVersion": 1, "name": "dev", "extends": "portal"})
        self.other = self.project("other", PORTAL)
        (self.portal / "refs").mkdir()
        (self.portal / "refs" / "q311.png").write_bytes(b"\x89PNG")
        (self.portal / "refs" / "v.svg").write_text("<svg/>")
        (self.portal / "notes.txt").write_text("x")

    def post(self, project, body):
        return self.call("POST", "/api/projects/%s/brand/resources/references" % project,
                         headers={"Content-Type": "application/json"}, body=body)

    def not_found(self, path):
        resp, _ = self.call("GET", path)
        self.assertEqual(resp.status, 404)

    def test_list_image_and_change(self):
        data = self.ok("GET", "/api/projects/dev/brand/resources")
        item = [r for r in data["resources"] if r["source"] == "reference"][0]
        self.assertEqual((item["reference"], item["referenceProject"]), ("inherited", "portal"))
        resp, _ = self.call("GET", "/api/projects/dev/brand/resources/image?path=refs/q311.png&from=portal")
        self.assertEqual((resp.status, resp.getheader("Content-Type")), (200, "image/png"))
        resp, _ = self.call("GET", "/api/projects/portal/brand/resources/image?path=refs/v.svg")
        self.assertIn("sandbox", resp.getheader("Content-Security-Policy"))
        res = self.ok("POST", "/api/projects/portal/brand/resources/references",
                      {"action": "remove", "path": "refs/q311.png", "dryRun": True})
        self.assertTrue(res["dryRun"])

    def test_not_found_and_errors(self):
        self.not_found("/api/projects/dev/brand/resources/image?path=refs/q311.png&from=other")
        self.not_found("/api/projects/portal/brand/resources/image?path=../x.png")
        self.not_found("/api/projects/portal/brand/resources/image?path=notes.txt")
        self.err(*self.post("portal", {"action": "add", "path": "../x.png"}), 400, "path.dotdot")
        self.err(*self.post("portal", {"action": "add", "path": "nope.png"}), 404, "resources.not_found")
        self.err(*self.post("portal", {"action": "add", "path": "refs/v.svg"}), 400, "resources.not_image")
        self.err(*self.post("portal", {"action": "add", "path": "refs/q311.png"}), 409, "resources.already_reference")
        self.err(*self.post("portal", {"action": "remove", "path": "x.png"}), 409, "resources.not_reference")
        self.err(*self.post("portal", {"action": "inherit"}), 409, "resources.no_parent")
        self.err(*self.post("portal", {"action": "add", "dryRun": "y"}), 400, "api.bad_param")


class CliTests(Env):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(list(argv) + ["--lang", "en"])
        return code, out.getvalue(), err.getvalue()

    def test_resources_and_ref(self):
        root = self.project("portal", PORTAL)
        (root / "refs").mkdir()
        (root / "refs" / "n.png").write_bytes(b"png")
        code, out, err = self.run_cli("brand", "resources", "portal")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("reference\trefs/q311.png", out)
        code, out, _ = self.run_cli("brand", "resources", "portal", "--json")
        self.assertTrue(json.loads(out)["sheet"])
        code, out, _ = self.run_cli("brand", "ref", "add", "portal", "refs/n.png", "--dry-run")
        self.assertIn("would write: portal/marca.json", out)
        code, out, err = self.run_cli("brand", "ref", "add", "portal", "refs/n.png")
        self.assertEqual(code, 0, err)
        code, _, err = self.run_cli("brand", "ref", "add", "portal", "refs/n.png")
        self.assertEqual(code, 1)
        self.assertIn("already a reference", err)
        code, _, err = self.run_cli("brand", "ref", "inherit", "portal")
        self.assertIn("extends no project", err)


if __name__ == "__main__":
    unittest.main()
