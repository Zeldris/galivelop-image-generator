"""0.11.0 step 1: the agent tray store (`gimg/tray.py`)."""
import unittest

from gimg import fsutil, tray
from gimg.errors import GimgError
from tests.test_brandsheet import Env, SUBJECT, ZONE

P = "proj"
ORDER = {"key": "portada/uno", "profile": "banner"}
SUBJ = {"subject": SUBJECT, "cleanZone": ZONE}


class TrayBase(Env):
    def setUp(self):
        super().setUp()
        self.project(P)

    def add(self, kind="subject", order=ORDER, **kw):
        return tray.add(P, kind, "Which one?", order=order, **kw)

    def fails(self, code, fn, *args):
        error = self.code(fn, *args)
        self.assertEqual(error.code, code)
        return error


class Add(TrayBase):
    def test_ids_count_up_from_the_maximum(self):
        first = self.add()
        second = self.add("choice")
        self.assertEqual((first["id"], second["id"]), (1, 2))
        self.assertEqual((first["state"], first["order"], first["schemaVersion"]), ("pending", ORDER, 1))
        self.assertTrue(first["createdAt"].endswith("Z"))

    def test_id_is_max_plus_one_after_an_expiry(self):
        self.add()
        self.add("choice")
        tray.expire(P, 1)
        self.assertEqual(self.add("judgment")["id"], 3)

    def test_pending_duplicate_of_type_and_order_is_returned(self):
        first = self.add()
        again = self.add()
        self.assertEqual(again["id"], first["id"])
        self.assertEqual(len(tray.list_tasks(P)), 1)
        self.assertEqual(self.add(order={"key": "otra", "profile": "banner"})["id"], 2)
        self.assertEqual(self.add("choice")["id"], 3)

    def test_a_answered_task_does_not_block_a_new_one(self):
        first = self.add()
        tray.answer(P, first["id"], SUBJ, "claude")
        self.assertEqual(self.add()["id"], 2)

    def test_sheet_has_no_order_and_context_is_kept(self):
        task = tray.add(P, "sheet", "First sheet?", context={"notes": ["a"]})
        self.assertNotIn("order", task)
        self.assertEqual(task["context"], {"notes": ["a"]})
        self.assertEqual(tray.add(P, "sheet", "First sheet?")["id"], task["id"])

    def test_unknown_type_is_refused_for_its_reason(self):
        error = self.fails("tray.bad_type", tray.add, P, "poem", "q")
        self.assertEqual(error.params["type"], "poem")

    def test_a_task_that_breaks_the_schema_is_refused(self):
        error = self.fails("tray.bad_task", tray.add, P, "subject", "")
        self.assertIn("question", error.params["reason"])

    def test_unknown_project_is_refused(self):
        self.assertTrue(self.code(tray.add, "nope", "subject", "q").code.startswith("project"))

    def test_data_file_is_in_the_project_data_folder(self):
        self.add()
        path = tray.tray_path(P)
        self.assertEqual(path.name, "tray.json")
        self.assertEqual(path.parent.name, P)
        self.assertEqual(fsutil.read_json(path)["tasks"][0]["id"], 1)


class Answer(TrayBase):
    def test_a_valid_answer_marks_it_answered(self):
        self.add()
        task = tray.answer(P, 1, SUBJ, "claude")
        self.assertEqual((task["state"], task["answer"], task["answeredBy"]), ("answered", SUBJ, "claude"))
        self.assertTrue(task["answeredAt"].endswith("Z"))
        self.assertEqual(tray.get(P, 1), task)

    def test_each_type_is_checked_against_its_own_definition(self):
        self.add("choice")
        error = self.fails("tray.invalid_answer", tray.answer, P, 1, SUBJ, "claude")  # a subject body is no choice
        self.assertIn("attempt", error.params["reason"])
        self.assertEqual(tray.get(P, 1)["state"], "pending")
        self.assertEqual(tray.answer(P, 1, {"attempt": 1, "reason": "clean"}, "person")["state"], "answered")

    def test_invalid_answer_names_the_reason(self):
        self.add()
        error = self.fails("tray.invalid_answer", tray.answer, P, 1, {"subject": "  "}, "claude")
        self.assertIn("/subject", error.params["reason"])
        self.assertIn("/subject", error.message("en"))

    def test_unknown_task_and_answerer(self):
        self.add()
        self.fails("tray.unknown_task", tray.answer, P, 9, SUBJ, "claude")
        self.fails("tray.unknown_task", tray.get, P, True)
        self.assertEqual(self.fails("tray.bad_answerer", tray.answer, P, 1, SUBJ, "bot").params["by"], "bot")

    def test_a_task_not_pending_is_not_answered_again(self):
        self.add()
        tray.answer(P, 1, SUBJ, "claude")
        error = self.fails("tray.not_pending", tray.answer, P, 1, SUBJ, "person")
        self.assertEqual(error.params["state"], "answered")
        tray.mark_applied(P, 1)
        self.assertEqual(self.fails("tray.not_pending", tray.answer, P, 1, SUBJ, "person").params["state"], "applied")
        self.add("choice")
        tray.expire(P, 2)
        self.assertEqual(self.fails("tray.not_pending", tray.answer, P, 2, {"attempt": 1, "reason": "r"}, "person")
                         .params["state"], "expired")


class Lifecycle(TrayBase):
    def test_reject_goes_back_to_pending_with_the_reason(self):
        self.add()
        tray.answer(P, 1, SUBJ, "ollama")
        task = tray.reject(P, 1, "too vague")
        self.assertEqual((task["state"], task["rejection"]), ("pending", "too vague"))
        for name in ("answer", "answeredBy", "answeredAt"):
            self.assertNotIn(name, task)
        self.assertEqual(tray.answer(P, 1, SUBJ, "claude")["state"], "answered")  # answerable again
        self.assertNotIn("rejection", tray.get(P, 1))

    def test_reject_needs_an_answered_task_and_a_reason(self):
        self.add()
        self.assertEqual(self.fails("tray.not_answered", tray.reject, P, 1, "no").params["state"], "pending")
        tray.answer(P, 1, SUBJ, "claude")
        self.assertEqual(self.fails("api.bad_param", tray.reject, P, 1, "  ").params["name"], "reason")
        self.assertEqual(tray.get(P, 1)["state"], "answered")

    def test_mark_applied_needs_an_answered_task(self):
        self.add()
        self.assertEqual(self.fails("tray.not_answered", tray.mark_applied, P, 1).params["state"], "pending")
        tray.answer(P, 1, SUBJ, "claude")
        self.assertEqual(tray.mark_applied(P, 1)["state"], "applied")
        self.assertEqual(self.fails("tray.not_answered", tray.mark_applied, P, 1).params["state"], "applied")

    def test_expire_pending_or_answered_but_not_a_closed_one(self):
        self.add()
        self.add("choice")
        tray.answer(P, 2, {"attempt": 1, "reason": "r"}, "claude")
        self.assertEqual(tray.expire(P, 1)["state"], "expired")
        self.assertEqual(tray.expire(P, 2)["state"], "expired")
        self.assertEqual(self.fails("tray.closed", tray.expire, P, 1).params["state"], "expired")
        self.add("judgment")
        tray.answer(P, 3, {"attempt": 1, "human": {"horizon": "ok"}}, "claude")
        tray.mark_applied(P, 3)
        self.assertEqual(self.fails("tray.closed", tray.expire, P, 3).params["state"], "applied")


class Reading(TrayBase):
    def test_list_filters_by_state_and_counts_pending(self):
        self.assertEqual((tray.list_tasks(P), tray.count_pending(P)), ([], 0))
        self.add()
        self.add("choice")
        self.add("sheet", order=None)
        tray.answer(P, 2, {"attempt": 1, "reason": "r"}, "claude")
        self.assertEqual([t["id"] for t in tray.list_tasks(P)], [1, 2, 3])
        self.assertEqual([t["id"] for t in tray.list_tasks(P, "pending")], [1, 3])
        self.assertEqual([t["id"] for t in tray.list_tasks(P, "answered")], [2])
        self.assertEqual(tray.count_pending(P), 2)
        tray.reject(P, 2, "no")
        self.assertEqual(tray.count_pending(P), 3)

    def test_results_are_copies(self):
        self.add()
        tray.list_tasks(P)[0]["question"] = "changed"
        self.assertEqual(tray.get(P, 1)["question"], "Which one?")


class ReadMark(TrayBase):
    def test_never_read_is_none_and_a_read_is_kept_per_project(self):
        self.project("other")
        self.assertIsNone(tray.last_read(P))
        mark = tray.mark_read(P, "claude")
        self.assertEqual(tray.last_read(P), mark)
        self.assertEqual(mark["by"], "claude")
        self.assertIsNone(tray.last_read("other"))
        self.assertEqual(tray.mark_read(P, "person")["by"], tray.last_read(P)["by"])

    def test_reading_does_not_touch_the_tasks_and_the_reader_must_be_valid(self):
        self.add()
        before = tray.list_tasks(P)
        tray.mark_read(P, "ollama")
        self.assertEqual(tray.list_tasks(P), before)
        self.fails("tray.bad_answerer", tray.mark_read, P, "robot")
        self.assertEqual(tray.last_read(P)["by"], "ollama")


class AcrossProjects(TrayBase):
    def test_count_all_and_locate(self):
        self.project("other")
        self.add()
        tray.add("other", "choice", "q", order=ORDER)
        tray.add("other", "subject", "q", order=ORDER)
        self.assertEqual(tray.count_all(), {"total": 3, "projects": {"other": 2, P: 1}})
        tray.answer(P, 1, SUBJ, "person")
        self.assertEqual(tray.count_all(), {"total": 2, "projects": {"other": 2}})
        self.assertEqual(tray.locate(2), "other")
        self.fails("tray.ambiguous_task", tray.locate, 1)
        self.fails("tray.unknown_task", tray.locate, 7)


if __name__ == "__main__":
    unittest.main()
