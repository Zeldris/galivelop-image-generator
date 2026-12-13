"""0.11.0 step 1: the agent tray store (`gimg/tray.py`)."""
import json
import unittest

from gimg import fsutil, tray
from gimg.errors import GimgError
from tests.test_brandsheet import Env, PORTAL, SUBJECT, ZONE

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
        self.fails("tray.expired", tray.answer, P, 2, {"attempt": 1, "reason": "r"}, "person")  # an expired one says so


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


# --- 0.11.0 step 3: create from the order, expire when it changes ---
O = {"key": "portada/dos", "profile": "banner"}


class OrderBase(TrayBase):
    def setUp(self):
        super().setUp()
        from gimg import orders
        self.orders = orders
        orders.submit(P, dict(O, prompt="x"))

    def attempt(self, score=None, state="new", note=""):
        def change(order):
            order["attempts"].append({"id": len(order["attempts"]) + 1, "state": state, "note": note})
        self.orders._modify(P, O["key"], O["profile"], change)
        if score:
            self.orders.set_score(P, O["key"], O["profile"], self.orders.get(P, O["key"], O["profile"])["attempts"][-1]["id"], score)

    def fail_batch(self):
        self.orders._modify(P, O["key"], O["profile"], lambda order: self.orders.add_failure(order, P, batch=1))

    def ask(self, kind, **kw):
        return tray.ask(P, kind, order=O, lang="en", **kw)


class Ask(OrderBase):
    def test_default_question_follows_the_language_and_the_type(self):
        self.assertIn("subject", self.ask("subject")["question"])
        self.assertIn("elegir", tray.ask(P, "choice", order=O, lang="es")["question"])
        self.assertEqual(self.ask("redesign", question="  Mine?  ")["question"], "Mine?")

    def test_order_is_required_and_must_exist(self):
        self.assertEqual(self.fails("tray.order_required", tray.ask, P, "judgment").params["type"], "judgment")
        error = self.fails("order.unknown", tray.ask, P, "judgment", None, {"key": "no", "profile": "banner"})
        self.assertEqual(error.params["order"], "no")

    def test_sheet_takes_no_order_and_no_stamp(self):
        task = tray.ask(P, "sheet")
        self.assertNotIn("order", task)
        self.assertNotIn("context", task)
        self.fails("api.bad_param", tray.ask, P, "sheet", None, O)

    def test_subject_context_has_the_prompt_and_the_sheet_summary(self):
        ctx = self.ask("subject")["context"]
        self.assertEqual(ctx["prompt"], "x")
        self.assertEqual(ctx["stamp"], {"attempts": 0, "failures": 0, "troubleshooting": "open", "ids": [], "chosen": None,
                                        "subject": None, "prompt": "x"})
        self.assertEqual(ctx["sheet"], {})  # no usable sheet: nothing invented
        self.project("shd", PORTAL)
        self.orders.submit("shd", dict(O, prompt="y"))
        groups = tray.ask("shd", "subject", order=O)["context"]["sheet"]["vetoes"]
        self.assertEqual(groups, sorted(g["id"] if isinstance(g, dict) else g for g in PORTAL["vetoes"]["groups"]))

    def test_judgment_context_lists_only_attempts_with_unmeasured_traits(self):
        self.attempt({"value": 8, "traits": [], "unmeasured": ["horizon"]}, note="calm")
        self.attempt({"value": 8, "traits": [], "unmeasured": []})
        self.attempt()
        self.assertEqual(self.ask("judgment")["context"]["attempts"],
                         [{"id": 1, "note": "calm", "unmeasured": ["horizon"]}])

    def test_choice_context_keeps_grades_of_seven_or_more_not_discarded(self):
        self.attempt({"value": 9, "traits": [], "unmeasured": []}, note="a")
        self.attempt({"value": 6.9, "traits": [], "unmeasured": []})
        self.attempt({"value": 9, "traits": [], "unmeasured": []}, state="discarded")
        self.assertEqual([a["id"] for a in self.ask("choice")["context"]["attempts"]], [1])

    def test_redesign_context_has_the_failed_batches_with_reasons(self):
        self.fail_batch()
        ctx = self.ask("redesign")["context"]
        self.assertEqual(ctx["failures"]["count"], 1)
        self.assertEqual(ctx["failures"]["reasons"][0]["batch"], 1)
        self.assertEqual(ctx["stamp"]["failures"], 1)

    def test_caller_context_is_kept_next_to_the_server_one(self):
        ctx = self.ask("subject", context={"hint": "h"})["context"]
        self.assertEqual((ctx["hint"], ctx["prompt"]), ("h", "x"))


class Refresh(OrderBase):
    def test_a_new_attempt_expires_the_pending_task(self):
        task = self.ask("choice")
        self.assertEqual(tray.refresh(P), [])
        self.attempt()
        self.assertEqual([t["id"] for t in tray.refresh(P)], [task["id"]])
        self.assertEqual(tray.get(P, task["id"])["state"], "expired")

    def test_a_failure_expires_the_pending_task(self):
        task = self.ask("redesign")
        self.fail_batch()
        tray.refresh(P)
        self.assertEqual(tray.get(P, task["id"])["state"], "expired")

    def test_a_gone_order_expires_the_task(self):
        import shutil
        task = self.ask("subject")
        shutil.rmtree(self.orders._order_dir(P, O["key"], O["profile"]))
        tray.refresh(P)
        self.assertEqual(tray.get(P, task["id"])["state"], "expired")

    def test_an_unchanged_order_and_a_stampless_task_stay(self):
        kept = self.ask("subject")
        loose = tray.add(P, "choice", "q", order={"key": "nope", "profile": "banner"})
        tray.refresh(P)
        self.assertEqual([tray.get(P, t["id"])["state"] for t in (kept, loose)], ["pending", "pending"])

    def test_sheet_task_expires_once_the_sheet_exists(self):
        self.project("bare", rel=None)
        task = tray.ask("bare", "sheet")
        self.assertEqual(tray.refresh("bare"), [])
        self.project("shd", PORTAL)
        sheet_task = tray.add("shd", "sheet", "q")  # `ask` refuses a sheet the project already has
        tray.refresh("shd")
        self.assertEqual(tray.get("shd", sheet_task["id"])["state"], "expired")
        self.assertEqual(tray.get("bare", task["id"])["state"], "pending")

    def test_answering_a_stale_task_says_expired_not_pending(self):
        task = self.ask("subject")
        self.attempt()
        error = self.fails("tray.expired", tray.answer, P, task["id"], SUBJ, "claude")
        self.assertEqual(error.params["id"], task["id"])
        self.assertEqual(tray.get(P, task["id"])["state"], "expired")

    def test_an_answered_task_survives_an_order_change_marked_changed(self):
        task = self.ask("subject")
        tray.answer(P, task["id"], SUBJ, "claude")
        self.assertNotIn("changed", tray.list_tasks(P)[0])
        self.attempt()
        self.assertEqual(tray.refresh(P), [])
        self.assertEqual(tray.get(P, task["id"])["state"], "answered")
        self.assertNotIn("changed", tray.get(P, task["id"]))  # computed in the listing, never stored
        self.assertIs(tray.list_tasks(P)[0]["changed"], True)

    def test_mark_applied_works_after_the_order_changed(self):
        task = self.ask("subject")
        tray.answer(P, task["id"], SUBJ, "claude")
        self.attempt()
        self.assertEqual(tray.mark_applied(P, task["id"])["state"], "applied")

    def test_count_all_refreshes(self):
        self.ask("subject")
        self.attempt()
        self.assertEqual(tray.count_all(), {"total": 0, "projects": {}})


class ReviewFixes(OrderBase):
    def test_ask_again_after_a_change_makes_a_fresh_task_with_the_new_context(self):
        old = self.ask("choice")
        self.attempt({"value": 9, "traits": [], "unmeasured": []})
        new = self.ask("choice")
        self.assertNotEqual(new["id"], old["id"])
        self.assertEqual(tray.get(P, old["id"])["state"], "expired")
        self.assertEqual([a["id"] for a in new["context"]["attempts"]], [1])

    def test_asking_a_sheet_the_project_already_has_is_refused(self):
        self.project("shd", PORTAL)
        self.fails("tray.sheet_exists", tray.ask, "shd", "sheet")
        self.project("bare", rel=None)
        self.assertEqual(tray.ask("bare", "sheet")["type"], "sheet")

    def test_an_unreadable_sheet_does_not_expire_the_sheet_task(self):
        self.project("shd", PORTAL)
        task = tray.add("shd", "sheet", "q")
        (self.tmp / "shd" / "marca.json").write_text("{not json")
        self.assertEqual(tray.refresh("shd"), [])
        self.assertEqual(tray.get("shd", task["id"])["state"], "pending")

    def test_discarding_choosing_and_editing_expire_a_choice_task(self):
        self.attempt({"value": 9, "traits": [], "unmeasured": []})
        self.attempt({"value": 9, "traits": [], "unmeasured": []})
        for change in (lambda o: o["attempts"][0].update(state="discarded"),
                       lambda o: o.update(chosen=2),
                       lambda o: o.update(subject="other"),
                       lambda o: o.update(prompt="changed")):
            task = self.ask("choice")
            self.orders._modify(P, O["key"], O["profile"], change)
            tray.refresh(P)
            self.assertEqual(tray.get(P, task["id"])["state"], "expired")

    def test_an_old_stamp_without_the_new_keys_does_not_expire(self):
        task = self.ask("choice")
        def change(tasks):
            for k in ("ids", "chosen", "subject", "prompt"):
                tasks[0]["context"]["stamp"].pop(k)
        tray._modify(P, change)
        self.assertEqual(tray.refresh(P), [])
        self.assertEqual(tray.get(P, task["id"])["state"], "pending")


class Sweep(OrderBase):
    """FM.T: leves of the 0.11.0 review."""

    def test_add_of_a_pending_duplicate_does_not_rewrite_the_file(self):
        self.add()
        path = tray.tray_path(P)
        before = path.read_bytes()
        calls = []
        orig = tray._write
        tray._write = lambda *a: calls.append(a)
        try:
            self.assertEqual(self.add()["id"], 1)
        finally:
            tray._write = orig
        self.assertEqual((calls, path.read_bytes()), ([], before))

    def test_an_entry_without_id_or_state_is_a_tray_error_not_a_keyerror(self):
        self.add()
        for broken in ({"state": "pending"}, {"id": 2}, "x", {"id": True, "state": "pending"},
                       {"id": 1, "state": "pending"}, {"id": 1, "state": "pending", "type": "nope"},
                       {"id": 1, "state": "pending", "type": "subject", "order": "x"},
                       {"id": 1, "state": "pending", "type": "subject", "order": {"key": "a"}}):
            path = tray.tray_path(P)
            path.write_text(json.dumps({"schemaVersion": 1, "tasks": [broken]}))
            for fn, args in ((tray.list_tasks, (P,)), (tray.get, (P, 1)), (tray.add, (P, "choice", "q")),
                             (tray.count_pending, (P,))):
                error = self.fails("tray.bad_file", fn, *args)
                self.assertIn("tray.json", error.params["path"])

    def test_a_damaged_tray_does_not_stop_count_all_or_locate_of_the_others(self):
        self.project("other")
        tray.add("other", "subject", "q", order=ORDER)
        path = tray.tray_path(P)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"schemaVersion": 1, "tasks": [{"state": "pending"}]}))
        self.assertEqual(tray.count_all(), {"total": 1, "projects": {"other": 1}})
        self.assertEqual(tray.locate(1), "other")

    def test_a_changed_note_does_not_expire_a_subject_or_redesign_task_but_does_a_judgment_one(self):
        self.attempt(note="old", score={"value": 5, "unmeasured": ["x"]})
        subject, judgment = self.ask("subject"), self.ask("judgment")
        self.assertNotIn("notes", subject["context"]["stamp"])
        self.assertIn("notes", judgment["context"]["stamp"])
        self.orders._modify(P, O["key"], O["profile"], lambda o: o["attempts"][0].update(note="new"))
        self.assertEqual([t["id"] for t in tray.refresh(P)], [judgment["id"]])
        self.assertEqual(tray.get(P, subject["id"])["state"], "pending")

    def test_a_changed_note_makes_a_choice_task_stale(self):
        self.attempt(score={"value": 8}, note="old")
        task = self.ask("choice")
        self.assertEqual(tray.refresh(P), [])
        self.orders._modify(P, O["key"], O["profile"], lambda o: o["attempts"][0].update(note="new"))
        self.assertEqual([t["id"] for t in tray.refresh(P)], [task["id"]])

    def test_the_good_grade_for_a_choice_is_the_pass_score(self):
        from unittest import mock
        from gimg import grade
        self.attempt(score={"value": 8})
        with mock.patch.object(grade, "PASS_SCORE", 9.0):
            first = self.ask("choice")
            self.assertEqual(first["context"]["attempts"], [])
        tray.expire(P, first["id"])
        self.assertEqual([a["id"] for a in self.ask("choice")["context"]["attempts"]], [1])


if __name__ == "__main__":
    unittest.main()
