"""0.8.1, interfaz de marca: nada se encola ni se copia con la comprobación del prompt sin responder. Lectura del código
(corre sin navegador); el comportamiento está en ``tests.test_ui_browser.BrandPromptHeld``."""
import unittest
from pathlib import Path

import tests  # noqa: F401  (isolates the environment)

COMPONENTS = Path(__file__).resolve().parent.parent / "gvig" / "ui" / "js" / "components"


def part(name, start, end):
    text = (COMPONENTS / name).read_text(encoding="utf-8")
    text = text[text.index(start):]
    return text[:text.index(end)]


class BrandCheckHeld(unittest.TestCase):
    def test_vary_in_a_brand_order_queues_only_after_a_ready_check(self):
        vary = part("retouch-panel.js", "vary(attempt) {", "setChosen()")
        for needle in ("await builder.flush()", "if (builder.state().status !== 'ready') return;"):
            self.assertIn(needle, vary, "vary queues without waiting for the check")
        self.assertLess(vary.index("builder.state().status"), vary.index("onSubmit("), "vary queues before the check")

    def test_to_free_in_the_retouch_sends_the_whole_spec_without_subject_or_zone(self):
        button = part("retouch-panel.js", "const toFree = brandMode", "sendable.push")
        self.assertIn("onSubmit(spec({ mode: 'free', prompt: built", button, "to-free drops the parameters")
        spec = part("retouch-panel.js", "const spec = ", "const another")
        self.assertIn("s.mode === 'free' ? order : builder.state()", spec, "a free body would carry subject or zone")

    def test_to_free_is_off_outside_ready_and_blocked_in_both_panels(self):
        for name, start, end in (("retouch-panel.js", "const syncButtons", "const builder"),
                                 ("new-order.js", "function onBuilder", "function showError")):
            body = part(name, start, end)
            self.assertIn("['ready', 'blocked'", body, name + ": to-free offers a stale prompt")
            self.assertNotIn("'loading'", body, name)
            self.assertIn("toFree.disabled = ", body, name)

    def test_to_free_in_the_retouch_keeps_a_way_out_when_the_check_fails(self):
        body = part("retouch-panel.js", "const syncButtons", "const builder")
        self.assertIn("['ready', 'blocked', 'error'].includes(s.status)", body, "a failed check locks the order in brand")
        button = part("retouch-panel.js", "const toFree = brandMode", "sendable.push")
        self.assertIn("s.status === 'error' ? (order.prompt || '') : s.prompt", button, "a failed check sends a stale prompt")

    def test_the_piece_changes_the_profile_after_the_check_and_keeps_the_copy(self):
        builder = part("new-order.js", "function onBuilder", "function showError")
        self.assertIn("if (checked && d.profile", builder, "the profile follows stale defaults")
        self.assertIn("loadProfile({ fromPiece: true })", builder, "the piece wipes the copy")
        load = part("new-order.js", "function loadProfile", "function copyFrom")
        self.assertLess(load.index("if (!fromPiece) {"), load.index("copiedParams = null;"), "the piece wipes the copy")


if __name__ == "__main__":
    unittest.main()
