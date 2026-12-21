"""0.11.0 step 2: the tray routes of the local API."""
import unittest

from gvig import tray
from tests.test_brandsheet import SUBJECT, ZONE
from tests.test_server_read import NAME
from tests.test_server_write import WriteBase

ORDER = {"key": "portada/uno", "profile": "banner"}
ANSWER = {"subject": SUBJECT, "cleanZone": ZONE}
URL = "/api/projects/%s/tray" % NAME


class TrayRoutes(WriteBase):
    def add(self, kind="subject"):
        return tray.add(NAME, kind, "q", order=ORDER)

    def fails(self, path, body, status, code, method="POST"):
        return self.bad(method, path, body, status, code)

    def test_list_filters_by_state_and_reports_the_last_read(self):
        self.add()
        first = self.ok("GET", URL)
        self.assertEqual([t["id"] for t in first["tasks"]], [1])
        self.assertIsNone(first["lastRead"])
        tray.mark_read(NAME, "claude")
        self.assertEqual(self.ok("GET", URL)["lastRead"]["by"], "claude")
        self.assertEqual(self.ok("GET", URL + "?state=answered")["tasks"], [])
        resp, payload = self.send("GET", URL + "?state=bogus")
        self.err(resp, payload, 400, "api.bad_param")

    def test_a_damaged_tray_file_is_a_500_not_a_400(self):
        import json
        path = tray.tray_path(NAME)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"schemaVersion": 1, "tasks": [{"state": "pending"}]}))
        resp, payload = self.send("GET", URL)
        self.err(resp, payload, 500, "tray.bad_file")
        self.assertEqual(self.ok("GET", "/api/tray/count"), {"total": 0, "projects": {}})  # skipped, not an error

    def test_unknown_project_is_404(self):
        resp, payload = self.send("GET", "/api/projects/nope/tray")
        self.err(resp, payload, 404, "project.unknown")

    def test_count_is_per_project_and_total(self):
        self.assertEqual(self.ok("GET", "/api/tray/count"), {"total": 0, "projects": {}})
        self.add()
        self.assertEqual(self.ok("GET", "/api/tray/count"), {"total": 1, "projects": {NAME: 1}})

    def test_answer_by_the_person(self):
        self.add()
        got = self.ok("POST", URL + "/1/answer", {"answer": ANSWER, "by": "person"})
        self.assertEqual((got["state"], got["answeredBy"], got["answer"]), ("answered", "person", ANSWER))
        self.assertEqual(self.ok("GET", "/api/tray/count")["total"], 0)

    def test_answer_errors_name_their_code(self):
        self.add()
        self.fails(URL + "/9/answer", {"answer": ANSWER, "by": "person"}, 404, "tray.unknown_task")
        self.fails(URL + "/1/answer", {"answer": {"subject": 3}, "by": "person"}, 400, "tray.invalid_answer")
        self.fails(URL + "/1/answer", {"answer": ANSWER, "by": "robot"}, 400, "tray.bad_answerer")
        self.fails(URL + "/1/answer", {"by": "person"}, 400, "api.bad_param")
        self.fails(URL + "/x/answer", {"answer": ANSWER, "by": "person"}, 400, "api.bad_param")
        self.ok("POST", URL + "/1/answer", {"answer": ANSWER, "by": "person"})
        self.fails(URL + "/1/answer", {"answer": ANSWER, "by": "person"}, 409, "tray.not_pending")

    def test_reject_returns_it_to_pending_with_the_reason(self):
        self.add()
        self.fails(URL + "/1/reject", {"reason": "no"}, 409, "tray.not_answered")
        self.ok("POST", URL + "/1/answer", {"answer": ANSWER, "by": "claude"})
        self.fails(URL + "/1/reject", {}, 400, "api.bad_param")
        got = self.ok("POST", URL + "/1/reject", {"reason": "does not fit"})
        self.assertEqual((got["state"], got["rejection"], "answer" in got), ("pending", "does not fit", False))

    def test_apply_only_marks_it(self):
        self.add()
        self.fails(URL + "/1/apply", {}, 409, "tray.not_answered")
        self.ok("POST", URL + "/1/answer", {"answer": ANSWER, "by": "claude"})
        got = self.ok("POST", URL + "/1/apply")
        self.assertEqual(got["state"], "applied")
        self.assertEqual(got["answer"], ANSWER)
        self.fails(URL + "/1/apply", {}, 409, "tray.not_answered")
        self.fails(URL + "/1/apply", {"x": 1}, 400, "api.bad_param")

    def test_expire_then_closed(self):
        self.add()
        self.assertEqual(self.ok("POST", URL + "/1/expire")["state"], "expired")
        self.fails(URL + "/1/expire", {}, 409, "tray.closed")
        self.fails(URL + "/7/expire", {}, 404, "tray.unknown_task")


class TrayCreate(TrayRoutes):
    def setUp(self):
        super().setUp()
        self.key, self.profile = self.make_order()
        self.order = {"key": self.key, "profile": self.profile}

    def test_creates_with_context_and_default_question(self):
        task = self.ok("POST", URL, {"type": "choice", "order": self.order}, 201)
        self.assertEqual((task["state"], task["order"], task["context"]["attempts"]), ("pending", self.order, []))
        self.assertEqual(task["context"]["stamp"]["attempts"], 2)
        self.assertTrue(task["question"])
        self.assertEqual(self.ok("POST", URL, {"type": "choice", "order": self.order}, 201)["id"], task["id"])

    def test_asking_a_sheet_that_exists_is_409(self):
        from unittest import mock
        with mock.patch("gvig.brandsheet.resolve", return_value={}):
            self.err(*self.send("POST", URL, {"type": "sheet"}), 409, "tray.sheet_exists")

    def test_errors_carry_their_reason(self):
        self.err(*self.send("POST", URL, {"type": "judgment"}), 400, "tray.order_required")
        self.err(*self.send("POST", URL, {"type": "judgment", "order": {"key": "no", "profile": self.profile}}), 404, "order.unknown")
        self.err(*self.send("POST", URL, {"type": "nope"}), 400, "tray.bad_type")
        self.err(*self.send("POST", URL, {"type": "sheet", "order": self.order}), 400, "api.bad_param")
        self.err(*self.send("POST", URL, {"type": "sheet", "context": 3}), 400, "api.bad_param")

    def test_a_changed_order_expires_the_task_in_the_list_and_for_answer(self):
        task = self.ok("POST", URL, {"type": "subject", "order": self.order}, 201)
        from gvig import orders
        orders._modify(NAME, self.key, self.profile, lambda o: o["attempts"].pop())
        self.assertEqual(self.ok("GET", URL)["tasks"][0]["state"], "expired")
        self.assertEqual(self.ok("GET", "/api/tray/count"), {"total": 0, "projects": {}})
        self.fails(URL + "/%d/answer" % task["id"], {"answer": ANSWER, "by": "person"}, 409, "tray.expired")

    def test_an_answered_task_is_listed_changed_not_expired(self):
        task = self.ok("POST", URL, {"type": "subject", "order": self.order}, 201)
        self.ok("POST", URL + "/%d/answer" % task["id"], {"answer": ANSWER, "by": "person"})
        from gvig import orders
        orders._modify(NAME, self.key, self.profile, lambda o: o["attempts"].pop())
        listed = self.ok("GET", URL)["tasks"][0]
        self.assertEqual((listed["state"], listed.get("changed")), ("answered", True))
        self.assertEqual(self.ok("POST", URL + "/%d/apply" % task["id"])["state"], "applied")

    def test_answer_of_a_stale_pending_task_is_tray_expired(self):
        task = self.ok("POST", URL, {"type": "subject", "order": self.order}, 201)
        from gvig import orders
        orders._modify(NAME, self.key, self.profile, lambda o: o["attempts"].pop())
        self.fails(URL + "/%d/answer" % task["id"], {"answer": ANSWER, "by": "person"}, 409, "tray.expired")


if __name__ == "__main__":
    unittest.main()
