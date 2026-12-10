"""The linked workshop (docs/interfaz/marca.md §2.7): the steps of a brand order, the linked draft and the partial save."""
import copy
import json
import unittest

from gimg import orders, paths, png
from tests.test_brand import square_png
from tests.test_brand_orders import SHEET, brand_order
from tests.test_server_brand import BASE, SLUG
from tests.test_server_read import NAME
from tests.test_server_write import WriteBase

KEY, PROFILE = "portada/uno", "banner"
IDS = ["generate", "choose", "crop", "matte", "trace", "deliver"]


class LinkedBase(WriteBase):
    workshop = ["crop", "matte", "trace"]

    def setUp(self):
        super().setUp()
        sheet = copy.deepcopy(SHEET)
        cover = sheet["pieceTypes"]["cover"]
        cover.update(profile=PROFILE, workshop=self.workshop, chroma="#00ff00")
        sheet["pieceTypes"]["logo"] = dict(cover, label=cover["label"])
        (self.root / "marca.json").write_text(json.dumps(sheet))
        path = self.root / "galivelop-images.json"
        cfg = json.loads(path.read_text())
        cfg["brand"] = {"sheet": "marca.json"}
        path.write_text(json.dumps(cfg))

    def submit(self, work=True, **changes):
        self.ok("POST", self.orders_url(), brand_order(count=1, **changes), 201)
        if work:
            self.cli("work")
            for attempt in self.order()["attempts"]:
                square_png(orders.attempt_image(NAME, KEY, PROFILE, attempt), size=48)

    def order(self):
        return orders.get(NAME, KEY, PROFILE)

    def show(self):
        return self.ok_json(self.order_url(KEY, PROFILE))

    def states(self):
        return {s["id"]: s["state"] for s in self.show()["steps"]}

    def reasons(self):
        return {s["id"]: s["reason"]["key"] for s in self.show()["steps"] if "reason" in s}

    def choose(self, attempt_id=1):
        self.ok("POST", self.order_url(KEY, PROFILE, "/choose"), {"attempt": attempt_id})

    def link(self, attempt=1, piece="cover", **changes):
        return dict({"profile": PROFILE, "key": KEY, "attempt": attempt, "piece": piece}, **changes)

    def matte(self, attempt=1, link=None, **extra):
        body = {"name": "Mi Marca", "source": {"profile": PROFILE, "key": KEY, "attempt": attempt}}
        if link is not None:
            body["link"] = link
        return self.ok("POST", BASE + "/matte", dict(body, **extra))

    def trace(self, mode="color"):
        return self.ok("POST", BASE + "/trace", {"name": "Mi Marca", "mode": mode})

    def draft(self):
        return {d["slug"]: d for d in self.ok_json(BASE)}[SLUG]


class StepStateTests(LinkedBase):
    def test_a_new_order_waits_for_the_first_attempt(self):
        self.submit(work=False)
        got = self.show()["steps"]
        self.assertEqual([s["id"] for s in got], IDS)
        self.assertEqual([s["state"] for s in got], ["current"] + ["blocked"] * 5)
        self.assertEqual(self.reasons(), {"choose": "steps.after_generate", "crop": "steps.after_generate",
                                          "matte": "steps.after_generate", "trace": "steps.after_generate",
                                          "deliver": "steps.after_choose"})

    def test_with_an_attempt_choosing_is_current(self):
        self.submit()
        self.assertEqual(self.states(), dict(zip(IDS, ["done", "current"] + ["blocked"] * 4)))
        self.assertNotIn("attempt", self.show()["steps"][1])
        self.assertEqual(self.reasons()["matte"], "steps.after_choose")

    def test_chosen_and_delivered_leaves_the_workshop_in_order(self):
        self.submit()
        self.choose()
        got = {s["id"]: s for s in self.show()["steps"]}
        self.assertEqual({k: s["state"] for k, s in got.items()},
                         dict(zip(IDS, ["done", "done", "current", "blocked", "blocked", "done"])))
        self.assertEqual(got["matte"]["reason"], {"key": "steps.after_crop", "params": {}})
        self.assertEqual((got["crop"]["attempt"], got["crop"]["name"]), (1, "uno"))
        self.assertNotIn("name", got["deliver"])

    def test_a_chosen_attempt_that_is_not_delivered_is_not_blocked_by_the_crop(self):
        self.submit()
        orders.choose(NAME, KEY, PROFILE, 1)
        self.assertEqual((self.states()["crop"], self.states()["deliver"]), ("current", "current"))

    def test_the_derived_chosen_attempt_marks_the_crop_and_a_linked_draft_the_rest(self):
        self.submit()
        self.choose()
        self.ok("POST", self.att(KEY, PROFILE, 1, "/crop"), {"box": [0, 0, 40, 40], "lockRatio": False})
        derived = max(a["id"] for a in self.order()["attempts"])
        self.assertNotEqual(derived, 1)
        square_png(orders.attempt_image(NAME, KEY, PROFILE, self.order()["attempts"][-1]), size=48)
        self.choose(derived)
        self.assertEqual((self.states()["crop"], self.states()["matte"]), ("done", "current"))
        self.matte(derived, self.link(derived))
        self.assertEqual((self.states()["matte"], self.states()["trace"]), ("done", "current"))
        self.trace()
        self.trace("mono")
        self.assertEqual(set(self.states().values()), {"done"})

    def test_trace_is_done_only_with_both_vectors(self):
        self.submit()
        self.choose()
        self.matte(1, self.link())
        self.trace("color")
        self.assertNotEqual(self.states()["trace"], "done")
        self.trace("mono")
        self.assertEqual(self.states()["trace"], "done")

    def names(self):
        return {s["id"]: s["name"] for s in self.show()["steps"] if "name" in s}

    def test_the_name_never_takes_over_an_unrelated_draft(self):
        self.submit()
        self.choose()
        self.matte(name="uno", link=None)
        self.assertEqual(self.names()["matte"], "uno-banner")
        self.matte(name="uno-banner")
        self.assertEqual(self.names()["matte"], "uno-banner-2")

    def test_after_a_matte_under_another_name_trace_works_on_that_draft(self):
        self.submit()
        self.choose()
        self.matte(1, self.link())
        self.assertEqual(self.names()["trace"], SLUG)
        self.ok("POST", self.att(KEY, PROFILE, 1, "/crop"), {"box": [0, 0, 40, 40], "lockRatio": False})
        derived = max(a["id"] for a in self.order()["attempts"])
        square_png(orders.attempt_image(NAME, KEY, PROFILE, self.order()["attempts"][-1]), size=48)
        self.choose(derived)  # no draft of this attempt: the one of the order still
        self.assertEqual(self.names()["trace"], SLUG)

    def test_a_draft_of_another_attempt_or_without_link_is_no_evidence(self):
        self.submit()
        self.choose()
        self.matte()
        self.assertEqual(self.states()["matte"], "blocked")
        self.matte(1, self.link())
        self.assertEqual(self.states()["matte"], "done")
        self.matte()  # without link: the old one must not stay
        self.assertEqual(self.states()["matte"], "blocked")
        self.assertIsNone(self.draft()["link"])

    def test_only_a_brand_order_of_a_piece_of_the_sheet_has_steps(self):
        key, profile = self.make_order(count=1)
        self.assertNotIn("steps", self.ok_json(self.order_url(key, profile)))
        self.submit(work=False)
        self.assertIn("steps", self.show())
        (self.root / "marca.json").write_text("{")
        self.assertNotIn("steps", self.show())


class LinkTests(LinkedBase):
    def test_the_link_is_stored_and_listed(self):
        self.submit()
        self.matte(1, self.link())
        self.assertEqual(self.draft()["link"], self.link())
        folder = paths.project_data_dir(NAME) / "brand" / SLUG
        self.assertEqual(json.loads((folder / "link.json").read_text()), self.link())
        (folder / "link.json").write_text('{"profile": 1}')
        self.assertIsNone(self.draft()["link"])

    def test_invalid_links_are_refused_and_write_nothing(self):
        self.submit()
        source = {"profile": PROFILE, "key": KEY, "attempt": 1}
        missing = self.link()
        del missing["piece"]
        for link, status, code in (
                ("x", 400, "api.bad_param"), (missing, 400, "api.bad_param"), (self.link(extra=1), 400, "api.bad_param"),
                (self.link(piece="icon"), 400, "api.bad_param"), (self.link(piece=3), 400, "api.bad_param"),
                (self.link(attempt=99), 400, "api.bad_param"), (self.link(attempt="1"), 400, "api.bad_param"),
                (self.link(attempt=True), 400, "api.bad_param"), (self.link(key="no/such"), 400, "api.bad_param"),
                (self.link(key="../x"), 400, "api.bad_param")):
            with self.subTest(link=link):
                self.bad("POST", BASE + "/matte", {"name": "Mi Marca", "source": source, "link": link}, status, code)
        self.assertEqual(self.ok_json(BASE), [])

    def test_a_link_to_another_attempt_than_the_source_is_refused(self):
        self.submit()
        self.ok("POST", self.att(KEY, PROFILE, 1, "/crop"), {"box": [0, 0, 40, 40], "lockRatio": False})
        body = {"name": "Mi Marca", "source": {"profile": PROFILE, "key": KEY, "attempt": 1}, "link": self.link(2)}
        self.bad("POST", BASE + "/matte", body, 400, "api.bad_param")
        self.assertEqual(self.ok_json(BASE), [])


class BackgroundTests(LinkedBase):
    """The sheet's chroma of the cover is #00ff00; the attempt image has a border of another colour."""

    def test_a_link_takes_the_chroma_of_its_piece_unless_background_says_otherwise(self):
        self.submit()
        border = self.matte()["background"]
        self.assertNotEqual(border, "#00ff00")
        self.assertEqual(self.matte(1, self.link())["background"], "#00ff00")
        self.assertEqual(self.matte(1, self.link(), background="#102030")["background"], "#102030")
        self.assertEqual(self.matte(1, background="#102030")["background"], "#102030")
        self.assertEqual(self.matte(1, self.link(), background="")["background"], border)

    def test_the_background_is_what_gets_removed(self):
        self.submit()
        image = orders.attempt_image(NAME, KEY, PROFILE, self.order()["attempts"][0])
        _w, _h, rgba = png.read_rgba(image)
        centre = (24 * 48 + 24) * 4
        inside = "#%02x%02x%02x" % tuple(rgba[centre:centre + 3])
        self.assertNotEqual(self.matte(1, background=inside)["transparent"], self.matte()["transparent"])

    def test_a_bad_background_is_a_bad_option(self):
        self.submit()
        body = {"name": "Mi Marca", "source": {"profile": PROFILE, "key": KEY, "attempt": 1}}
        self.bad("POST", BASE + "/matte", dict(body, background="green"), 400, "brand.bad_option")
        self.bad("POST", BASE + "/matte", dict(body, background=3), 400, "api.bad_param")
        self.assertEqual(self.ok_json(BASE), [])


class PartialSaveTests(LinkedBase):
    def save(self):
        return self.ok("POST", BASE + "/save", {"name": "Mi Marca", "dest": "data"})

    def test_a_linked_piece_saves_only_the_files_of_its_steps(self):
        self.submit()
        self.matte(1, self.link())
        self.bad("POST", BASE + "/save", {"name": "Mi Marca", "dest": "data"}, 409, "brand.missing_piece")
        self.trace("color")
        self.trace("mono")
        got = self.save()
        names = [SLUG + "-" + k for k in ("emblema-alpha.png", "emblema-mono.svg", "emblema.svg")]
        self.assertEqual(sorted(p.name for p in (paths.project_data_dir(NAME) / "brand-out" / SLUG).iterdir()), names)
        self.assertEqual(sorted(got["files"]), [n[len(SLUG) + 1:] for n in names])
        self.assertIsNone(got["contact_size"])

    def test_a_linked_draft_with_wordmark_or_lockup_saves_as_the_whole_system(self):
        self.submit()
        self.matte(1, self.link())
        self.trace("color")
        self.trace("mono")
        (paths.project_data_dir(NAME) / "brand" / SLUG / (SLUG + "-wordmark.svg")).write_text("<svg/>")
        self.bad("POST", BASE + "/save", {"name": "Mi Marca", "dest": "data"}, 409, "brand.missing_piece")

    def test_a_logo_or_unlinked_draft_still_needs_the_whole_system(self):
        self.submit()
        self.matte(1)
        self.trace("color")
        self.trace("mono")
        self.bad("POST", BASE + "/save", {"name": "Mi Marca", "dest": "data"}, 409, "brand.missing_piece")
        folder = paths.project_data_dir(NAME) / "brand" / SLUG
        (folder / "link.json").write_text(json.dumps(self.link(piece="logo")))
        self.assertEqual(self.draft()["link"]["piece"], "logo")
        self.bad("POST", BASE + "/save", {"name": "Mi Marca", "dest": "data"}, 409, "brand.missing_piece")


class CropOnlySaveTests(LinkedBase):
    workshop = ["crop"]

    def test_a_piece_without_matte_or_trace_saves_the_whole_system(self):
        self.submit()
        self.matte(1, self.link())
        self.bad("POST", BASE + "/save", {"name": "Mi Marca", "dest": "data"}, 409, "brand.missing_piece")


if __name__ == "__main__":
    unittest.main()
