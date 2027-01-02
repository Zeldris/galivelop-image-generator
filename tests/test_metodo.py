"""docs/metodo/metodo.py: el ciclo de generación (docs/metodo/README.md)."""
import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs" / "metodo"
spec = importlib.util.spec_from_file_location("metodo", DOCS / "metodo.py")
metodo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(metodo)


def clear_sheet(**changes):
    sheet = {"category": "fantasia", "type": "objeto", "orders": ["o1"], "request": "un hacha", "use": "escena",
             "approves": "persona", "references": ["persona: como la vieja"], "base": "vieja", "improve": "el filo",
             "path": "A", "doubts": [], "design_ok": "", "attempts": [], "result": {}, "closed": False,
             "design": {"parts": [{"name": "filo", "count": 1, "purpose": "cortar", "material": "hierro"}],
                        "build": "x", "light": "x", "detail": "x", "calm": "x", "avoid": ["x"]}}
    sheet.update(changes)
    return sheet


class Metodo(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "fichas").mkdir()
        self.bases(9)
        metodo.save(self.root / "reglas.json", [{"id": "r1", "category": "fantasia", "type": "todos", "when": "cerrar",
                                                 "text": "t", "why": "w", "dates": ["2026-12-31"], "check": "agente"}])

    def bases(self, score):
        metodo.save(self.root / "bases.json", [{"category": "fantasia", "type": "objeto", "piece": "vieja",
                                                "score": score, "recipe": "A", "why": "", "next": "", "history": []}])

    def put(self, key, sheet):
        metodo.save(self.root / "fichas" / f"{key}.json", sheet)
        return sheet

    def lacks(self, **changes):
        return metodo.missing(self.root, "k", self.put("k", clear_sheet(**changes)))

    def test_clear_sheet_can_be_painted(self):
        self.assertEqual(self.lacks(), [])

    def test_open_doubt_is_asked_first(self):
        self.assertIn("se pregunta antes de empezar: ¿rota?", self.lacks(doubts=[{"q": "¿rota?"}])[0])
        self.assertEqual(self.lacks(doubts=[{"q": "¿rota?", "a": "sí"}]), [])

    def test_part_without_purpose_stays_out(self):
        design = dict(clear_sheet()["design"], parts=[{"name": "hueso", "count": 3, "material": "hueso"}])
        self.assertEqual(self.lacks(design=design), ["la parte «hueso» no dice purpose: sin función no entra"])

    def test_missing_reference_file(self):
        self.assertIn("la referencia no existe", self.lacks(references=["/no/existe.png"])[0])

    def test_unproven_type_needs_the_design_approved(self):
        self.bases(6)
        self.assertIn("la persona aprueba el diseño antes", self.lacks()[0])
        self.assertEqual(self.lacks(design_ok="persona 2026-12-31"), [])

    def test_two_failures_on_one_path_ask_for_another(self):
        fails = [{"id": n, "failed": True, "cause": "c", "path": "A"} for n in "12"]
        self.assertIn("se cambia el camino", self.lacks(attempts=fails)[0])
        self.assertEqual(self.lacks(attempts=fails, path="B"), [])
        self.assertIn("no dice la causa", self.lacks(attempts=[{"id": "1", "failed": True, "path": "A"}])[0])

    def test_judged_piece_is_closed_before_the_next(self):
        self.put("otra", clear_sheet(attempts=[{"id": "1", "person": 8}]))
        self.assertIn("«otra» ya tiene nota", self.lacks()[0])

    def test_nothing_is_shown_without_score_and_comparison(self):
        bare = clear_sheet(attempts=[{"id": "1", "is": "resultado", "file": "x.png"}])
        self.assertEqual([x.split(":")[0] for x in metodo.unshowable(bare, "1", files=False)],
                         ["«own»", "«compared»", "«loses»"])
        model = clear_sheet(attempts=[{"id": "1", "is": "maqueta sin pintar", "file": "x.png"}])
        self.assertEqual(metodo.unshowable(model, "1", files=False), [])

    def close(self, score, **result):
        result = dict({"status": "aprobada", "learned": "en grande"}, **result)
        self.put("k", clear_sheet(attempts=[{"id": "1", "person": score, "path": "B"}], result=result))
        with contextlib.redirect_stdout(io.StringIO()):
            return metodo.close(self.root, "o1")

    def test_better_piece_becomes_the_starting_point(self):
        self.assertEqual(self.close(9.5), [])
        base = json.loads((self.root / "bases.json").read_text())[0]
        self.assertEqual((base["piece"], base["recipe"], base["history"]), ("k", "B", [{"piece": "vieja", "score": 9}]))

    def test_worse_piece_closes_and_leaves_the_base(self):
        self.assertEqual(self.close(8), [])
        self.assertEqual(json.loads((self.root / "bases.json").read_text())[0]["piece"], "vieja")

    def test_comment_must_become_a_rule_or_stay_in_the_piece(self):
        self.assertIn("no tiene su regla", self.close(9.5, comments=[{"text": "c", "scope": "general"}])[0])
        self.assertIn("no dice si es", self.close(9.5, comments=[{"text": "c"}])[0])
        self.assertEqual(self.close(9.5, comments=[{"text": "c", "scope": "categoria", "rule": "r1"}]), [])

    def test_approval_without_a_number_closes_and_leaves_the_base(self):
        result = {"status": "aprobada", "learned": "x", "comments": []}
        attempts = [{"id": "1", "person": "aprobado, sin nota", "path": "B"}]
        self.put("k", clear_sheet(attempts=attempts, result=result))
        before = (self.root / "bases.json").read_text()
        self.assertEqual(metodo.close(self.root, "k"), [])
        self.assertEqual((self.root / "bases.json").read_text(), before)

    def test_closing_needs_the_lesson(self):
        self.assertEqual(self.close(9.5, learned=""), ["result.learned: qué se aprendió"])

    def test_the_repo_data_is_valid(self):
        self.assertEqual(metodo.check(DOCS), [])


if __name__ == "__main__":
    unittest.main()
