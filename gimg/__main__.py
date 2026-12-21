"""`python3 -m gimg ARGS`: one warning line on stderr (stdout stays clean for --json), then `python3 -m gvig ARGS`."""
import runpy
import sys

WARNING = {"es": "Aviso: `gimg` ahora se llama `gvig`; el nombre `gimg` se retira en la 1.0.0.",
           "en": "Warning: `gimg` is now `gvig`; the name `gimg` is removed in 1.0.0."}


def _lang() -> str:
    try:
        from gvig.i18n import default_lang
        return "es" if default_lang().startswith("es") else "en"
    except Exception:  # the warning must never stop the command
        return "en"


sys.stderr.write(WARNING[_lang()] + "\n")
sys.stderr.flush()
runpy.run_module("gvig", run_name="__main__", alter_sys=True)
