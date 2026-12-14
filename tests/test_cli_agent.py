"""0.11.0 step 2: `gimg agent todo` and `gimg agent answer`."""
import contextlib
import io
import json
import unittest

from gimg import cli, tray
from tests.test_brandsheet import Env, SUBJECT, ZONE

ORDER = {"key": "portada/uno", "profile": "banner"}
ANSWER = {"subject": SUBJECT, "cleanZone": ZONE}


class AgentCli(Env):
    def setUp(self):
        super().setUp()
        self.project("one")
        self.project("two")

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(list(argv) + ["--lang", "en"])
        return code, out.getvalue(), err.getvalue()

    def todo(self, *argv):
        code, out, err = self.run_cli("agent", "todo", *argv)
        self.assertEqual((code, err), (0, ""))
        return json.loads(out)


class Todo(AgentCli):
    def test_lists_pending_of_all_projects_with_the_project(self):
        tray.add("one", "subject", "q1", order=ORDER)
        tray.add("two", "choice", "q2", order=ORDER)
        got = self.todo()
        self.assertEqual([(t["project"], t["id"], t["state"]) for t in got], [("one", 1, "pending"), ("two", 1, "pending")])

    def test_project_and_state_filter(self):
        tray.add("one", "subject", "q1", order=ORDER)
        tray.add("two", "subject", "q2", order=ORDER)
        tray.answer("two", 1, ANSWER, "person")
        self.assertEqual([t["project"] for t in self.todo("--project", "one")], ["one"])
        self.assertEqual(self.todo("--project", "two"), [])
        self.assertEqual([t["state"] for t in self.todo("--project", "two", "--state", "answered")], ["answered"])

    def test_reading_records_who_and_when(self):
        self.assertIsNone(tray.last_read("one"))
        self.todo("--project", "one", "--by", "ollama")
        mark = tray.last_read("one")
        self.assertEqual(mark["by"], "ollama")
        self.assertTrue(mark["at"].endswith("Z"))
        self.assertIsNone(tray.last_read("two"))

    def test_only_a_read_of_the_pending_tasks_is_marked(self):
        tray.add("one", "subject", "q", order=ORDER)
        tray.answer("one", 1, ANSWER, "person")
        self.todo("--project", "one", "--state", "answered", "--by", "claude")
        self.assertIsNone(tray.last_read("one"))
        self.todo("--project", "one", "--state", "pending", "--by", "claude")
        self.assertEqual(tray.last_read("one")["by"], "claude")

    def test_a_read_without_by_is_not_marked_as_anybody(self):
        self.todo("--project", "one")
        self.assertIsNone(tray.last_read("one"))

    def test_a_damaged_tray_is_reported_and_the_other_projects_are_read(self):
        tray.add("two", "subject", "q2", order=ORDER)
        path = tray.tray_path("one")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"schemaVersion": 1, "tasks": [{"state": "pending"}]}))
        code, out, err = self.run_cli("agent", "todo", "--by", "claude")
        self.assertEqual(code, 0)
        self.assertEqual([t["project"] for t in json.loads(out)], ["two"])
        self.assertIn("tray of project one cannot be read", err)
        self.assertIn("tray.json", err)
        self.assertIsNone(tray.last_read("one"))
        self.assertEqual(tray.last_read("two")["by"], "claude")
        code, _, err = self.run_cli("agent", "todo", "--project", "one")  # asked for by name: the error stands
        self.assertEqual(code, 1)
        self.assertIn("tray.json", err)

    def test_a_tray_with_an_entry_of_the_wrong_shape_is_skipped_too(self):
        tray.add("two", "subject", "q2", order=ORDER)
        path = tray.tray_path("one")
        path.parent.mkdir(parents=True, exist_ok=True)
        for broken in ({"id": 1, "state": "pending"}, {"id": 1, "state": "pending", "type": "subject", "order": "x"}):
            path.write_text(json.dumps({"schemaVersion": 1, "tasks": [broken]}))
            code, out, err = self.run_cli("agent", "todo")
            self.assertEqual(code, 0)
            self.assertEqual([t["project"] for t in json.loads(out)], ["two"])
            self.assertIn("tray of project one cannot be read", err)


class Answer(AgentCli):
    def test_answer_by_inline_json_finds_the_project(self):
        tray.add("two", "subject", "q", order=ORDER)
        code, out, err = self.run_cli("--json", "agent", "answer", "1", "--by", "claude", "--answer", json.dumps(ANSWER))
        self.assertEqual((code, err), (0, ""))
        got = json.loads(out)
        self.assertEqual((got["project"], got["state"], got["answeredBy"]), ("two", "answered", "claude"))
        self.assertEqual(tray.get("two", 1)["answer"], ANSWER)

    def test_answer_from_a_file(self):
        tray.add("one", "subject", "q", order=ORDER)
        f = self.tmp / "a.json"
        f.write_text(json.dumps(ANSWER))
        code, out, _ = self.run_cli("agent", "answer", "1", "--project", "one", "--by", "person", "--file", str(f))
        self.assertEqual(code, 0)
        self.assertIn("answered by person", out)
        self.assertEqual(tray.get("one", 1)["state"], "answered")

    def test_ambiguous_id_without_project_is_an_error(self):
        tray.add("one", "subject", "q", order=ORDER)
        tray.add("two", "subject", "q", order=ORDER)
        code, _, err = self.run_cli("agent", "answer", "1", "--by", "claude", "--answer", json.dumps(ANSWER))
        self.assertEqual(code, 1)
        self.assertIn("several projects (one, two)", err)
        self.assertEqual(tray.get("one", 1)["state"], "pending")

    def test_unknown_id(self):
        code, _, err = self.run_cli("agent", "answer", "9", "--by", "claude", "--answer", "{}")
        self.assertEqual(code, 1)
        self.assertIn("task 9 is not in the tray", err)

    def test_invalid_answer_shows_the_reason(self):
        tray.add("one", "subject", "q", order=ORDER)
        code, _, err = self.run_cli("agent", "answer", "1", "--by", "claude", "--answer", '{"subject": 3}')
        self.assertEqual(code, 1)
        self.assertIn("the answer is not valid for this task:", err)
        self.assertEqual(tray.get("one", 1)["state"], "pending")

    def test_second_answer_says_not_pending(self):
        tray.add("one", "subject", "q", order=ORDER)
        tray.answer("one", 1, ANSWER, "person")
        code, _, err = self.run_cli("agent", "answer", "1", "--by", "claude", "--answer", json.dumps(ANSWER))
        self.assertEqual(code, 1)
        self.assertIn("is answered, not pending", err)

    def test_file_or_answer_is_required_but_not_both(self):
        tray.add("one", "subject", "q", order=ORDER)
        code, _, err = self.run_cli("agent", "answer", "1", "--by", "claude")
        self.assertEqual(code, 1)
        self.assertIn("--file/--answer", err)

    def test_bad_json_is_unreadable(self):
        tray.add("one", "subject", "q", order=ORDER)
        code, _, err = self.run_cli("agent", "answer", "1", "--by", "claude", "--answer", "{nope")
        self.assertEqual(code, 1)
        self.assertIn("--answer", err)


class Ask(AgentCli):
    def setUp(self):
        super().setUp()
        from gimg import orders
        self.orders = orders
        orders.submit("one", {"key": "portada/dos", "profile": "banner", "prompt": "x"})

    def ask(self, *argv):
        return self.run_cli("agent", "ask", "--project", "one", *argv)

    def test_creates_a_task_with_context_and_the_default_question(self):
        code, out, _ = self.ask("--type", "subject", "--order", "banner/portada/dos")
        self.assertEqual(code, 0)
        task = json.loads(out)
        self.assertEqual((task["project"], task["order"], task["state"]), ("one", {"key": "portada/dos", "profile": "banner"}, "pending"))
        self.assertIn("subject", task["question"])
        self.assertEqual(task["context"]["stamp"]["attempts"], 0)
        self.assertEqual(tray.list_tasks("one")[0]["id"], task["id"])

    def test_sheet_needs_no_order_and_takes_a_question(self):
        code, out, _ = self.ask("--type", "sheet", "--question", "Sheet please")
        self.assertEqual((code, json.loads(out)["question"]), (0, "Sheet please"))

    def test_missing_order_is_refused_for_its_reason(self):
        code, _, err = self.ask("--type", "choice")
        self.assertNotEqual(code, 0)
        self.assertIn("needs an order", err)

    def test_bad_order_text_and_unknown_order(self):
        _, _, err = self.ask("--type", "choice", "--order", "nokey")
        self.assertIn("--order", err)
        _, _, err = self.ask("--type", "choice", "--order", "banner/no/pe")
        self.assertIn("no/pe", err)

    def test_todo_hides_a_task_whose_order_changed(self):
        self.ask("--type", "subject", "--order", "banner/portada/dos")
        self.orders._modify("one", "portada/dos", "banner", lambda o: o["attempts"].append({"id": 1, "state": "new"}))
        self.assertEqual(self.todo(), [])
        self.assertEqual(self.todo("--state", "expired")[0]["state"], "expired")


if __name__ == "__main__":
    unittest.main()
