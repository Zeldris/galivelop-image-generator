"""check_next accepts the next-step trailer of docs.primary and of public.primary (commits are public, in English)."""
import importlib.util
import unittest
from pathlib import Path

import tests  # noqa: F401  (isolates the environment)

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("commit_message", ROOT / ".claude/gw/scripts/commit-message.py")


def load():
    mod = importlib.util.module_from_spec(SPEC)
    SPEC.loader.exec_module(mod)
    return mod


def run(mod, word, docs="es", public="en"):
    config = {"languages": {"docs": {"primary": docs, "others": []}, "public": {"primary": public, "others": []}}}
    mod.check_next(config, "fix: x\n\nbody\n", [(word, "next step")], "msg")


class NextTrailerTests(unittest.TestCase):
    def test_both_words_pass_when_docs_is_es_and_public_is_en(self):
        mod = load()
        run(mod, "Siguiente")
        run(mod, "Next")

    def test_a_missing_trailer_is_refused_and_names_both_words(self):
        mod = load()
        with self.assertRaisesRegex(mod.Reject, r"`Siguiente:` or `Next:`"):
            run(mod, "Otro")

    def test_next_is_refused_when_both_languages_are_es(self):
        mod = load()
        with self.assertRaisesRegex(mod.Reject, r"no `Siguiente:` trailer"):
            run(mod, "Next", docs="es", public="es")


if __name__ == "__main__":
    unittest.main()
