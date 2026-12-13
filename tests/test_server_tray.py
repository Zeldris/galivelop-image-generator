"""0.11.0 step 2: the tray routes of the local API."""
import unittest

from gimg import tray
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


if __name__ == "__main__":
    unittest.main()
