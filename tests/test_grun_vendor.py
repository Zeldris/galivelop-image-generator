"""La copia de `grun` (galivelop-runtime) en `gvig/_vendor/` está intacta y es la fijada (P-9b9n0p).

Se actualiza entera, nunca a mano: desde un clon limpio de galivelop-runtime en el commit publicado,
`python3 -m grun vendor --dest <este repo>/gvig/_vendor`, y se cambia `PINNED` por la `fingerprint` nueva."""
import os
import unittest
from pathlib import Path

import tests  # noqa: F401  (isolates the environment)
from gvig._vendor.grun import paths, vendor

COPY = Path(__file__).resolve().parent.parent / "gvig" / "_vendor" / "grun"
PINNED = "9063b9fd184c10895967e7191dcbc483f81bc763c83602cef993fa49542f3fb7"  # bb11404d365b, version 0.1.0


class GrunVendorTests(unittest.TestCase):
    def test_the_copy_is_intact_and_pinned(self):
        self.assertEqual(vendor.verify(COPY, pinned=PINNED), [])

    def test_another_pin_is_noticed(self):
        codes = [p["code"] for p in vendor.verify(COPY, pinned="0" * 64)]
        self.assertEqual(codes, ["vendor.pinned"])

    def test_the_tests_do_not_use_the_state_of_the_machine(self):
        self.assertEqual(str(paths.state_dir()), os.environ["GALIVELOP_STATE_HOME"])
        self.assertIn("gvig-tests-state-", os.environ["GALIVELOP_STATE_HOME"])
