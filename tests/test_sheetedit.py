"""Editing the brand sheet (0.10.0 step 6a): paths, inherited units, validation, history, hoja.md, all or nothing."""
import contextlib
import copy
import hashlib
import json
from pathlib import Path
from unittest import mock

from gimg import brandsheet as B, fsutil, paths, projects, sheetedit as E
from tests.test_brandsheet import PORTAL, Env

CHILD = {"schemaVersion": 1, "name": "dev", "extends": "portal", "closing": "Child closing."}
GRAND = {"schemaVersion": 1, "name": "grand", "extends": "dev"}


class EditEnv(Env):
    def setUp(self):
        super().setUp()
        self.portal = self.project("portal", PORTAL)
        self.dev = self.project("dev", CHILD)
        self.grand = self.project("grand", GRAND)

    def markdown(self, root, name="hoja.md", text="# Notes\n\nbefore\n"):
        cfg_path = root / "galivelop-images.json"
        cfg = json.loads(cfg_path.read_text())
        cfg["brand"]["sheetMarkdown"] = name
        cfg_path.write_text(json.dumps(cfg))
        (root / name).write_text(text)
        return root / name

    def read(self, root):
        return json.loads((root / "marca.json").read_text())

    def history(self, project):
        return E._history(project)


class EditTests(EditEnv):
    def test_set_rewrites_with_indent_2_and_keeps_key_order(self):
        before = list(PORTAL)
        res = E.edit("portal", None, set={"closing": "New."})
        text = (self.portal / "marca.json").read_text()
        self.assertEqual(list(json.loads(text)), before)
        self.assertEqual(text, json.dumps(json.loads(text), indent=2, ensure_ascii=False) + "\n")
        self.assertEqual(res["changes"], [{"path": "closing", "before": PORTAL["closing"], "after": "New."}])
        self.assertEqual(res["fileVersion"], hashlib.sha256(text.encode()).hexdigest())
        self.assertEqual(res["version"], B.resolve("portal")["version"])
        self.assertEqual(res["files"], [{"project": "portal", "path": "marca.json", "kind": "sheet"}])
        self.assertEqual(sorted(res["noMarkdown"]), ["dev", "grand", "portal"])
        self.assertFalse(res["dryRun"])

    def test_inherited_piece_type_fills_only_the_required_fields(self):
        res = E.edit("dev", None, set={"pieceTypes.icon.seed": 99})
        own = self.read(self.dev)["pieceTypes"]["icon"]
        self.assertEqual(own, {"seed": 99, "label": PORTAL["pieceTypes"]["icon"]["label"], "profile": "icono",
                               "register": "line"})
        self.assertEqual([c["path"] for c in res["changes"]],
                         ["pieceTypes.icon.seed", "pieceTypes.icon.label", "pieceTypes.icon.profile",
                          "pieceTypes.icon.register"])
        origin = B.resolve("dev")["origin"]
        self.assertEqual(origin["pieceTypes.icon.seed"]["origin"], "own")
        self.assertEqual(origin["pieceTypes.icon.count"]["origin"], "inherited")

    def test_palette_token_and_label_fill_from_parent(self):
        E.edit("dev", None, set={"palette.accent.promptName": "bright", "registers.line.label.en": "Plain"})
        own = self.read(self.dev)
        self.assertEqual(own["palette"]["accent"], {"promptName": "bright", "$value": "#5d7a6a", "$type": "color"})
        self.assertEqual(own["registers"]["line"]["label"], {"en": "Plain", "es": "Línea simple"})
        self.assertEqual(own["registers"]["line"]["block"], PORTAL["registers"]["line"]["block"])

    def test_unset_goes_back_to_inherited_and_prunes_empty_dicts(self):
        E.edit("dev", None, set={"pieceTypes.icon.seed": 99})
        res = E.edit("dev", None, unset=["pieceTypes.icon.seed", "pieceTypes.icon.label", "pieceTypes.icon.profile",
                                         "pieceTypes.icon.register"])
        own = self.read(self.dev)
        self.assertNotIn("pieceTypes", own)
        self.assertEqual(res["changes"][0], {"path": "pieceTypes.icon.seed", "before": 99, "after": None})
        self.assertEqual(B.resolve("dev")["origin"]["pieceTypes.icon.seed"]["origin"], "inherited")

    def test_unset_of_a_key_that_is_not_own(self):
        err = self.code(E.edit, "dev", None, unset=["palette.paper"])
        self.assertEqual((err.code, err.params["path"]), ("brandsheet.not_own", "palette.paper"))

    def test_locked_and_bad_paths(self):
        for field in ("name", "schemaVersion", "extends", "$schema"):
            err = self.code(E.edit, "dev", None, set={field + ".x": 1} if field != "name" else {field: "x"})
            self.assertEqual((err.code, err.params["field"]), ("brandsheet.field_locked", field))
        for path in ("", "a..b", ".a", "a.", "vetoes.exceptions.0", "closing.x", "vetoes.neverWrite.0"):
            self.assertEqual(self.code(E.edit, "portal", None, set={path: 1}).code, "brandsheet.bad_path", path)
        self.assertEqual(self.code(E.edit, "portal", None, unset=["closing.x"]).code, "brandsheet.bad_path")
        self.assertEqual(self.code(E.edit, "portal", None).code, "brandsheet.nothing_to_edit")

    def test_veto_groups_by_id(self):
        E.edit("portal", None, set={"vetoes.groups.nautical.terms": ["boat"]})
        groups = self.read(self.portal)["vetoes"]["groups"]
        self.assertEqual([g["terms"] for g in groups if g["id"] == "nautical"], [["boat"]])
        E.edit("portal", None, set={"vetoes.groups.new.terms": ["x"]})
        self.assertEqual(self.read(self.portal)["vetoes"]["groups"][-1], {"id": "new", "terms": ["x"]})
        E.edit("portal", None, unset=["vetoes.groups.new"])
        self.assertEqual([g["id"] for g in self.read(self.portal)["vetoes"]["groups"]], ["ethics", "nautical"])

    def test_veto_group_in_child_takes_terms_from_parent(self):
        E.edit("dev", None, set={"vetoes.groups.ethics.reason.en": "other"})
        group = self.read(self.dev)["vetoes"]["groups"][0]
        self.assertEqual(group["terms"], ["robot", "hands"])
        self.assertEqual(group["reason"], {"en": "other", "es": "biblia"})

    def test_exceptions_whole_list_own_only(self):
        E.edit("dev", None, set={"vetoes.exceptions": [{"term": "boat", "pieces": ["icon"]}]})
        merged = B.resolve("dev")["vetoes"]["exceptions"]
        self.assertEqual([e["term"] for e in merged], ["lighthouse", "boat"])

    def test_invalid_sheet_writes_nothing(self):
        before = (self.portal / "marca.json").read_bytes()
        err = self.code(E.edit, "portal", None, set={"palette.accent.$value": "#12"})
        self.assertEqual(err.code, "brandsheet.invalid")
        self.assertTrue(err.errors)
        self.assertEqual((self.portal / "marca.json").read_bytes(), before)
        self.assertEqual(self.history("portal"), [])

    def test_resolution_error_writes_nothing(self):
        before = (self.portal / "marca.json").read_bytes()
        err = self.code(E.edit, "portal", None, set={"pieceTypes.icon.register": "nope"})
        self.assertEqual(err.code, "brandsheet.unknown_register")
        self.assertEqual((self.portal / "marca.json").read_bytes(), before)
        self.assertEqual(self.history("portal"), [])

    def test_base_mismatch_is_changed_and_writes_nothing(self):
        current = E.file_version("portal")
        err = self.code(E.edit, "portal", "0" * 64, set={"closing": "x"})
        self.assertEqual((err.code, err.params["current"]), ("brandsheet.changed", current))
        self.assertEqual(E.file_version("portal"), current)
        E.edit("portal", current, set={"closing": "x"})
        self.assertNotEqual(E.file_version("portal"), current)

    def test_dry_run_writes_nothing_and_reports_the_same(self):
        self.markdown(self.portal)
        before = (self.portal / "marca.json").read_bytes()
        md = (self.portal / "hoja.md").read_bytes()
        dry = E.edit("portal", None, set={"closing": "x"}, dry_run=True)
        self.assertTrue(dry["dryRun"])
        self.assertEqual(dry["fileVersion"], E.file_version("portal"))
        self.assertEqual((self.portal / "marca.json").read_bytes(), before)
        self.assertEqual((self.portal / "hoja.md").read_bytes(), md)
        self.assertEqual(self.history("portal"), [])
        real = E.edit("portal", None, set={"closing": "x"})
        for key in ("changes", "files", "children", "noMarkdown", "version"):
            self.assertEqual(dry[key], real[key])

    def test_history_keeps_the_ten_newest(self):
        for i in range(12):
            E.edit("portal", None, set={"closing": "v%d" % i})
        self.assertEqual(len(self.history("portal")), 10)
        self.assertEqual(E.undo_info("portal")["available"], 10)

    def test_undo_twice_restores_in_order_and_empty_fails(self):
        original = (self.portal / "marca.json").read_bytes()
        E.edit("portal", None, set={"closing": "one"})
        one = (self.portal / "marca.json").read_bytes()
        E.edit("portal", None, set={"closing": "two"})
        res = E.undo("portal")
        self.assertEqual((self.portal / "marca.json").read_bytes(), one)
        self.assertEqual(res["remaining"], 1)
        self.assertEqual(res["fileVersion"], hashlib.sha256(one).hexdigest())
        E.undo("portal", base=E.file_version("portal"))
        self.assertEqual((self.portal / "marca.json").read_bytes(), original)
        self.assertEqual(self.code(E.undo, "portal").code, "brandsheet.history_empty")
        E.edit("portal", None, set={"closing": "three"})
        self.assertEqual(self.code(E.undo, "portal", "f" * 64).code, "brandsheet.changed")

    def test_markdown_of_project_and_children_regenerated(self):
        md_p = self.markdown(self.portal, text="# Portal\n\nhand\n")
        md_d = self.markdown(self.dev, text="intro\n" + B.MD_START + "\nold\n" + B.MD_END + "\n\nrest\n")
        res = E.edit("portal", None, set={"paletteSentence": "Only {ink} and {paper}"})
        self.assertEqual([c["name"] for c in res["children"]], ["dev", "grand"])
        self.assertEqual(res["children"][0], {"name": "dev", "direct": True, "markdown": "hoja.md"})
        self.assertEqual(res["noMarkdown"], ["grand"])
        self.assertEqual([(f["project"], f["kind"]) for f in res["files"]],
                         [("portal", "sheet"), ("portal", "markdown"), ("dev", "markdown")])
        self.assertEqual(md_p.read_text(), "# Portal\n\nhand\n\n" + B.markdown("portal"))
        text = md_d.read_text()
        self.assertTrue(text.startswith("intro\n") and text.endswith("\n\nrest\n"))
        self.assertEqual(B.extract_block(text), B.markdown("dev"))
        E.undo("portal")
        self.assertIn("Palette strictly limited", md_d.read_text())

    def test_markdown_block_keeps_its_language(self):
        md_p = self.markdown(self.portal, text="# Portal\n\n" + B.markdown("portal", "en"))
        md_d = self.markdown(self.dev, text="# Dev\n\n" + B.markdown("dev", "es"))
        E.edit("portal", None, set={"paletteSentence": "Only {ink} and {paper}"})
        self.assertEqual(B.extract_block(md_p.read_text()), B.markdown("portal", "en"))
        self.assertEqual(B.extract_block(md_d.read_text()), B.markdown("dev", "es"))
        self.assertNotEqual(B.markdown("portal", "en"), B.markdown("portal", "es"))

    def test_stale_english_block_stays_english(self):
        md_p = self.markdown(self.portal, text="# Portal\n\n" + B.markdown("portal", "en"))
        sheet = self.read(self.portal)
        sheet["closing"] = "Changed by hand."
        (self.portal / "marca.json").write_text(json.dumps(sheet))
        E.edit("portal", None, set={"paletteSentence": "Only {ink} and {paper}"})
        self.assertEqual(B.extract_block(md_p.read_text()), B.markdown("portal", "en"))

    def test_a_sheet_that_does_not_resolve_can_be_fixed_with_a_markdown_declared(self):
        md_d = self.markdown(self.dev, text="# Dev\n\n" + B.markdown("dev", "en"))
        sheet = self.read(self.dev)
        unit = copy.deepcopy(PORTAL["pieceTypes"]["icon"])
        unit["register"] = "nope"
        sheet["pieceTypes"] = {"icon": unit}
        (self.dev / "marca.json").write_text(json.dumps(sheet))
        with self.assertRaises(Exception):
            B.resolve("dev")
        E.edit("dev", None, set={"pieceTypes.icon.register": "line"})
        self.assertEqual(self.read(self.dev)["pieceTypes"]["icon"]["register"], "line")
        self.assertEqual(B.extract_block(md_d.read_text()), B.markdown("dev", "en"))

    def test_non_dict_groups_are_invalid_not_a_crash(self):
        before = (self.dev / "marca.json").read_bytes()
        for edit in ({"vetoes.groups.x": 5}, {"vetoes.groups": [5]}):
            err = self.code(E.edit, "dev", None, set=edit)
            self.assertEqual(err.code, "brandsheet.invalid", edit)
            self.assertEqual((self.dev / "marca.json").read_bytes(), before)
        self.assertEqual(self.history("dev"), [])

    def test_unset_required_field_of_own_unit_is_not_refilled(self):
        E.edit("dev", None, set={"pieceTypes.icon.seed": 99})
        before = (self.dev / "marca.json").read_bytes()
        err = self.code(E.edit, "dev", None, unset=["pieceTypes.icon.label"])
        self.assertEqual(err.code, "brandsheet.invalid")
        self.assertEqual((self.dev / "marca.json").read_bytes(), before)
        E.edit("dev", None, unset=["pieceTypes.icon"])
        self.assertNotIn("pieceTypes", self.read(self.dev))
        self.assertEqual(B.resolve("dev")["origin"]["pieceTypes.icon.seed"]["origin"], "inherited")

    def test_fill_row_takes_before_from_the_own_sheet(self):
        E.edit("dev", None, set={"pieceTypes.icon.seed": 99})
        res = E.edit("dev", None, set={"pieceTypes.icon.count": 3}, dry_run=True)
        self.assertEqual([c["path"] for c in res["changes"]], ["pieceTypes.icon.count"])

    def test_group_ids_stay_unique(self):
        err = self.code(E.edit, "portal", None, set={"vetoes.groups.new": {"id": "other", "terms": ["x"]}})
        self.assertEqual(err.code, "brandsheet.bad_path")
        E.edit("portal", None, set={"vetoes.groups.new": {"terms": ["x"]}})
        self.assertEqual(self.read(self.portal)["vetoes"]["groups"][-1], {"id": "new", "terms": ["x"]})
        before = (self.portal / "marca.json").read_bytes()
        groups = [{"id": "a", "terms": ["x"]}, {"id": "a", "terms": ["y"]}]
        err = self.code(E.edit, "portal", None, set={"vetoes.groups": groups})
        self.assertEqual(err.code, "brandsheet.invalid")
        self.assertEqual([(e.path, e.code, e.params) for e in err.errors],
                         [("/vetoes/groups", "duplicate_id", {"id": "a"})])
        self.assertEqual((self.portal / "marca.json").read_bytes(), before)

    def test_broken_markers_in_a_child_abort_everything(self):
        md_p = self.markdown(self.portal)
        self.markdown(self.dev, text=B.MD_START + "\nno end\n")
        before = (self.portal / "marca.json").read_bytes()
        err = self.code(E.edit, "portal", None, set={"closing": "x"})
        self.assertEqual(err.code, "brandsheet.markdown_markers")
        self.assertEqual((self.portal / "marca.json").read_bytes(), before)
        self.assertEqual(md_p.read_text(), "# Notes\n\nbefore\n")
        self.assertEqual(self.history("portal"), [])

    def test_write_failure_restores_everything(self):
        md_p = self.markdown(self.portal)
        before = (self.portal / "marca.json").read_bytes()
        real = fsutil.write_bytes_atomic

        def failing(path, data, prefix=None):
            if str(path).endswith("hoja.md"):
                raise OSError("disk full")
            return real(path, data, prefix)

        with mock.patch.object(fsutil, "write_bytes_atomic", failing):
            with self.assertRaises(OSError):
                E.edit("portal", None, set={"closing": "x"})
        self.assertEqual((self.portal / "marca.json").read_bytes(), before)
        self.assertEqual(md_p.read_text(), "# Notes\n\nbefore\n")
        self.assertEqual(self.history("portal"), [])

    def test_children_direct_and_indirect(self):
        self.assertEqual(E.children("portal"), [{"name": "dev", "direct": True}, {"name": "grand", "direct": False}])
        self.assertEqual(E.children("dev"), [{"name": "grand", "direct": True}])
        self.assertEqual(E.children("grand"), [])
        (self.grand / "marca.json").write_text("{broken")
        self.assertEqual(E.children("portal"), [{"name": "dev", "direct": True}])

    def test_sheet_view_has_the_edit_fields(self):
        view = B.sheet_view("portal")
        self.assertEqual(view["fileVersion"], E.file_version("portal"))
        self.assertEqual(len(view["children"]), 2)
        self.assertEqual(view["undo"], {"available": 0, "last": None})
        E.edit("portal", None, set={"closing": "x"})
        undo = B.sheet_view("portal")["undo"]
        self.assertEqual(undo["available"], 1)
        self.assertRegex(undo["last"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")

    def test_sheet_view_lists_what_the_parent_has(self):
        self.assertEqual(B.sheet_view("portal")["inheritable"], [])  # no parent
        paths_ = B.sheet_view("dev")["inheritable"]
        self.assertEqual(paths_, sorted(B.resolve("portal")["origin"]))
        self.assertIn("closing", paths_)
        self.assertIn("palette.paper.$value", paths_)
        E.edit("dev", None, set={"vetoes.groups.mine.terms": ["x"]})
        self.assertFalse([p for p in B.sheet_view("dev")["inheritable"] if p.startswith("vetoes.groups.mine")])

    def test_sheet_view_of_a_child_that_completes_its_parent(self):
        self.project("bare", dict({k: v for k, v in PORTAL.items() if k != "closing"}, name="bare"))
        self.project("kid", {"schemaVersion": 1, "name": "kid", "extends": "bare", "closing": "Mine."})
        paths_ = B.sheet_view("kid")["inheritable"]
        self.assertIn("palette.paper.$value", paths_)
        self.assertNotIn("closing", paths_)

    def test_resolve_overrides_default_unchanged(self):
        new = copy.deepcopy(PORTAL)
        new["closing"] = "Over."
        self.assertEqual(B.resolve("portal", overrides={"portal": new})["closing"], "Over.")
        self.assertEqual(B.resolve("portal")["closing"], PORTAL["closing"])
        self.assertEqual(B.resolve("dev", overrides={"portal": new})["closing"], "Child closing.")


class ReviewFixesBTests(EditEnv):
    def test_sheet_view_content_and_file_version_come_from_one_read(self):
        sheet = self.portal / "marca.json"
        original = sheet.read_bytes()
        real_view = B._view

        def racing(*args, **kwargs):  # the file changes on disk right after the view is built
            out = real_view(*args, **kwargs)
            sheet.write_text(json.dumps({**PORTAL, "closing": "Changed."}))
            return out

        with mock.patch.object(B, "_view", racing):
            view = B.sheet_view("portal")
        self.assertEqual(view["closing"], PORTAL["closing"])
        self.assertEqual(view["fileVersion"], hashlib.sha256(original).hexdigest())

    def test_load_bytes_parses_and_validates_like_load(self):
        self.assertEqual(B.load_bytes((self.portal / "marca.json").read_bytes(), "x"), PORTAL)
        self.assertEqual(self.code(B.load_bytes, b"{broken", "x").code, "brandsheet.unreadable")
        self.assertEqual(self.code(B.load_bytes, b"\xff", "x").code, "brandsheet.unreadable")
        self.assertEqual(self.code(B.load_bytes, b"{}", "x").code, "brandsheet.invalid")

    def test_one_global_lock_in_gimg_data_for_parent_and_child(self):
        seen = []

        @contextlib.contextmanager
        def recording(path):
            seen.append(Path(path))
            yield

        with mock.patch.object(fsutil, "lock", recording):
            E.edit("portal", None, set={"closing": "a"})
            E.edit("dev", None, set={"closing": "b"})
            E.undo("dev")
        mine = [p for p in seen if p.name == "brandsheet"]
        self.assertEqual(mine, [paths.data_dir() / "brandsheet"] * 3)

    def test_undo_refuses_after_a_hand_edit_even_without_base(self):
        E.edit("portal", None, set={"closing": "one"})
        sheet = self.portal / "marca.json"
        sheet.write_text(json.dumps({**PORTAL, "closing": "By hand."}))
        hand = sheet.read_bytes()
        err = self.code(E.undo, "portal")
        self.assertEqual((err.code, err.params["current"]), ("brandsheet.changed", hashlib.sha256(hand).hexdigest()))
        self.assertEqual(sheet.read_bytes(), hand)
        self.assertEqual(len(self.history("portal")), 1)

    def test_edit_then_undo_then_undo_updates_the_record(self):
        original = (self.portal / "marca.json").read_bytes()
        E.edit("portal", None, set={"closing": "one"})
        one = (self.portal / "marca.json").read_bytes()
        E.edit("portal", None, set={"closing": "two"})
        E.undo("portal")
        self.assertEqual(E._last_written("portal").read_text(), hashlib.sha256(one).hexdigest())
        E.undo("portal")
        self.assertEqual((self.portal / "marca.json").read_bytes(), original)
        self.assertEqual(E._last_written("portal").read_text(), hashlib.sha256(original).hexdigest())
        self.assertEqual(E.undo_info("portal")["available"], 0)

    def test_undo_without_a_record_proceeds_as_before(self):
        E.edit("portal", None, set={"closing": "one"})
        E._last_written("portal").unlink()
        (self.portal / "marca.json").write_text(json.dumps({**PORTAL, "closing": "By hand."}))
        E.undo("portal")
        self.assertEqual(self.read(self.portal)["closing"], PORTAL["closing"])

    def assert_refused(self, code, fn, *args, **kwargs):
        sheet = self.portal / "marca.json"
        before, history = sheet.read_bytes(), self.history("portal")
        self.assertEqual(self.code(fn, *args, **kwargs).code, code)
        self.assertEqual(sheet.read_bytes(), before)
        self.assertEqual(self.history("portal"), history)

    def test_child_markdown_paths_outside_its_root_are_refused(self):
        # the project config schema already refuses these values at load time (`project.config_invalid`); the
        # config is injected past it so the guard of sheetedit (`paths.inside`) is what is tested
        self.markdown(self.portal)
        E.edit("portal", None, set={"closing": "first"})
        cfg_path = self.dev / "galivelop-images.json"
        good_cfg = cfg_path.read_text()
        real_get = projects.get
        cases = (("../x.md", "path.dotdot"), (str(self.tmp / "abs.md"), "path.absolute"), ("~/x.md", "path.tilde"),
                 ("a\nb.md", "path.control"), ("a\x00b.md", "path.nul"))
        for bad, code in cases:
            cfg = json.loads(good_cfg)
            cfg["brand"]["sheetMarkdown"] = bad
            cfg_path.write_text(json.dumps(cfg))
            self.assertEqual(self.code(projects.get, "dev").code, "project.config_invalid", bad)
            cfg_path.write_text(good_cfg)

            def injected(name, bad=bad):
                proj = real_get(name)
                if name == "dev":
                    proj["config"].setdefault("brand", {})["sheetMarkdown"] = bad
                return proj

            with mock.patch.object(projects, "get", injected):
                self.assert_refused(code, E.edit, "portal", None, set={"closing": "x"})
                self.assert_refused(code, E.undo, "portal")
        self.assertFalse((self.tmp / "x.md").exists())
        self.assertFalse((self.tmp / "abs.md").exists())

    def test_child_markdown_symlink_out_of_its_root_is_refused(self):
        E.edit("portal", None, set={"closing": "first"})
        outside = self.tmp / "outside.md"
        outside.write_text("keep\n")
        (self.dev / "link.md").symlink_to(outside)
        cfg = json.loads((self.dev / "galivelop-images.json").read_text())
        cfg["brand"]["sheetMarkdown"] = "link.md"
        (self.dev / "galivelop-images.json").write_text(json.dumps(cfg))
        self.assert_refused("path.outside", E.edit, "portal", None, set={"closing": "x"})
        self.assert_refused("path.outside", E.undo, "portal")
        self.assertEqual(outside.read_text(), "keep\n")


class EditViewTests(EditEnv):
    """Step 6c (§2.12, «hoja con errores: se edita igual»): `GET .../brand/sheet?edit=1` and the save of a sheet
    that does not pass the schema."""

    def spoil(self, **more):
        bad = copy.deepcopy(PORTAL)
        bad["palette"]["paper"]["$value"] = "#12"
        bad.update(more)
        (self.portal / "marca.json").write_text(json.dumps(bad))
        return bad

    def refused(self, fn, *args, **kwargs):
        from gimg.errors import GimgError
        with self.assertRaises(GimgError) as ctx:
            fn(*args, **kwargs)
        return ctx.exception

    def test_a_valid_sheet_is_the_resolved_view_marked_valid(self):
        view = B.edit_view("dev")
        self.assertEqual((view["valid"], view["errors"], view["chain"]), (True, [], ["dev", "portal"]))
        self.assertEqual({k: v for k, v in view.items() if k not in ("valid", "errors")}, B.sheet_view("dev"))

    def test_a_sheet_with_schema_errors_gives_its_own_sheet_unresolved(self):
        self.spoil()
        self.assertEqual(self.refused(B.sheet_view, "portal").code, "brandsheet.invalid")  # the plain GET still fails
        view = B.edit_view("portal", "en")
        self.assertFalse(view["valid"])
        self.assertTrue(any("/palette/paper/$value" in line for line in view["errors"]), view["errors"])
        self.assertEqual(view["roles"]["paper"]["hex"], "#12")
        self.assertEqual((view["version"], view["chain"], view["inheritable"]), (None, ["portal"], []))
        self.assertEqual(view["fileVersion"], E.file_version("portal"))
        self.assertEqual(view["origin"]["palette.paper.$value"]["origin"], "own")
        self.assertEqual([p["id"] for p in view["pieceTypes"]], list(PORTAL["pieceTypes"]))
        self.assertEqual(view["closing"], PORTAL["closing"])

    def test_values_of_the_wrong_kind_are_left_out_of_the_view(self):
        self.spoil(registers=[], vetoes={"groups": "x", "exceptions": [3], "colorWords": {}},
                   pieceTypes={"a": 5}, acceptance={"traits": [], "unmeasured": "x"}, closing=7)
        view = B.edit_view("portal")
        self.assertFalse(view["valid"])
        self.assertEqual((view["registers"], view["pieceTypes"], view["closing"]), ({}, [], ""))
        self.assertEqual(view["vetoes"], {"groups": [], "exceptions": [], "colorWords": []})
        self.assertEqual(view["acceptance"], {"traits": {}, "unmeasured": []})

    def test_mending_a_parent_with_schema_errors_lists_and_rewrites_its_heirs(self):
        notes = self.markdown(self.dev)
        self.spoil()
        self.assertEqual([c["name"] for c in B.edit_view("portal")["children"]], ["dev", "grand"])
        out = E.edit("portal", None, set={"palette.paper.$value": "#fafafa"})
        self.assertEqual([c["name"] for c in out["children"]], ["dev", "grand"])
        self.assertIn("#fafafa", notes.read_text())

    def test_a_changed_seed_keeps_the_profile_of_the_parent_config(self):
        cfg_path = self.portal / "galivelop-images.json"
        cfg = json.loads(cfg_path.read_text())
        cfg["profiles"]["portada"] = {**cfg["profiles"]["banner"], "model": "zimage-turbo-q6"}
        cfg_path.write_text(json.dumps(cfg))
        E.edit("dev", None, set={"pieceTypes.cover.seed": 7})
        self.assertEqual(self.read(self.dev)["pieceTypes"]["cover"]["profile"], "portada")  # still filled (6a)
        sheet = B.resolve("dev")
        self.assertEqual(B.profile_owner(sheet, "cover"), "portal")
        self.assertEqual(B.piece_defaults(sheet, "cover")["model"], "zimage-turbo-q6")

    def test_undo_does_not_restore_a_copy_that_does_not_pass(self):
        bad = self.spoil()
        E.edit("portal", None, set={"palette.paper.$value": "#fafafa"})
        mended = (self.portal / "marca.json").read_bytes()
        copy_path = self.history("portal")[-1]
        no_register = copy.deepcopy(PORTAL)
        del no_register["pieceTypes"]["cover"]["register"]
        no_paper = copy.deepcopy(PORTAL)
        del no_paper["palette"]["paper"]["$value"]
        for sheet, code in ((bad, "brandsheet.invalid"), (no_paper, "brandsheet.invalid"),
                            (no_register, "brandsheet.invalid")):
            copy_path.write_text(json.dumps(sheet))
            self.assertEqual(self.refused(E.undo, "portal").code, code)
            self.assertEqual((self.portal / "marca.json").read_bytes(), mended)
            self.assertEqual(self.history("portal"), [copy_path])

    def test_wrong_kinds_inside_a_piece_type_are_left_out_of_the_view(self):
        self.spoil(pieceTypes={"a": {"workshop": "crop", "label": "x", "seed": "7", "count": 2, "register": 3,
                                     "chroma": None, "promptWords": []}})
        self.assertEqual(B.edit_view("portal")["pieceTypes"], [
            {"id": "a", "workshop": [], "label": {}, "count": 2, "chroma": None, "promptWords": {},
             "profileProject": "portal"}])

    def test_the_save_is_refused_while_schema_errors_remain_and_then_mends_the_sheet(self):
        bad = self.spoil()
        err = self.refused(E.edit, "portal", None, set={"closing": "Other."})
        self.assertEqual(err.code, "brandsheet.invalid")
        self.assertEqual([e.path for e in err.errors], ["/palette/paper/$value"])
        self.assertEqual(self.read(self.portal), bad)
        self.assertEqual(self.history("portal"), [])
        E.edit("portal", None, set={"palette.paper.$value": "#fafafa", "closing": "Other."})
        self.assertEqual(self.read(self.portal)["closing"], "Other.")
        self.assertTrue(B.edit_view("portal")["valid"])

    def test_no_parent_and_no_json_are_not_editable(self):
        self.project("orphan", {"schemaVersion": 1, "name": "orphan", "extends": "ghost"})
        self.assertEqual(self.refused(B.edit_view, "orphan").code, "brandsheet.extends_missing")
        (self.dev / "marca.json").write_text("[1]")
        self.assertEqual(self.refused(B.edit_view, "dev").code, "brandsheet.unreadable")  # JSON, but not an object
        self.assertEqual(self.refused(E.edit, "dev", None, set={"closing": "x"}).code, "brandsheet.unreadable")
        (self.dev / "marca.json").write_text("{not json")
        self.assertEqual(self.refused(B.edit_view, "dev").code, "brandsheet.unreadable")
