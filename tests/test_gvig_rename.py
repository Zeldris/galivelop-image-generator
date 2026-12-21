"""Guard for the gimg -> gvig rename: any `gimg` left in the code must be on the alias list below.

Each entry is (path regex, line regex, reason, step that removes it). Steps: "alias" = old name kept until 1.0.0
(step 3 of 0.15.0: aliases and migration), "texts" = user-facing texts (step 4), "format" = on-disk/wire format,
never removed.
"""
import re
import tests  # noqa: F401  (isolates the environment)
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCANNED = ("gvig/", "gimg/", "tests/", "install.sh", "instalar.sh", "arrancar.sh", "releases.py", "examples/pilot/", ".claude/gw.json")
SKIPPED = ("gvig/_vendor/", "gvig/locales/", "tests/test_gvig_rename.py")

ALIASES = [
    # Old GIMG_* environment names: read as a fallback (gvig/envvars.py) until 1.0.0.
    (r"gvig/envvars\.py", r"(?i)gimg", "the GIMG_ fallback itself", "alias"),
    (r"arrancar\.sh", r"GIMG_(CONFIG|DATA)_HOME|GIMG_\*", "old env name as fallback", "alias"),
    (r"(install|instalar)\.sh", r"GIMG_LANG", "old env name as fallback", "alias"),
    (r"gvig/schemas/machine-profile\.schema\.json", r"GIMG_OLLAMA_URL", "old env name still honoured", "alias"),
    (r"tests/test_env_isolation\.py", r"GIMG_", "tests the cleaning of GIMG_*", "alias"),
    (r"tests/test_arrancar\.py", r"(?i)gimg", "tests the GIMG_* fallback of arrancar.sh", "alias"),
    (r"tests/__init__\.py", r"GIMG_", "clears the old GIMG_* names too", "alias"),
    (r"tests/test_paths\.py", r"gimg|GIMG_", "tests the GIMG_ fallback", "alias"),
    (r"gvig/compose\.py", r"gimg", "templates saved before 0.15 are still read", "format"),
    (r"tests/test_compose\.py", r"gimg-title|data-gimg|0\.15", "test of a pre-0.15 template", "format"),
    (r"gvig/tile\.py", r"gimg", "backups left by a pre-0.15 run", "format"),
    (r"tests/test_tile\.py", r"gimg", "test of pre-0.15 backups", "format"),
    # The `gimg` alias launcher and the bridge package (0.15.0 to 1.0.0), and the marks of the installs before 0.15.0.
    (r"gimg/__init__\.py|gimg/__main__\.py", r"(?i)gimg", "the bridge package itself", "alias"),
    (r"gvig/appinstall\.py", r'OLD_(LAUNCHER|INSTALAR)_MARK = "|OLD_DESKTOP_MARK = "X-Gimg', "marks of the installs before 0.15", "alias"),
    (r"gvig/appinstall\.py", r'"bin" / "gimg"|"gimg"\)|"gimg" / "__main__\.py"|\("gvig", "gimg"\)|\("gimg", "gvig"\)|share/gimg|`gimg`|``gimg``|\bgimg/|\|\| m=gimg', "alias launcher, bridge and trees before 0.15", "alias"),
    (r"(install|instalar)\.sh", r'ALIAS="\$LAUNCHER_DIR/gimg"|\(gvig\|gimg\)|MODULE=gimg|gimg/__main__\.py|put_launcher "\$ALIAS" gimg|`gimg`', "alias launcher and trees before 0.15", "alias"),
    (r"gvig/doctor\.py", r"The `gimg` alias", "the alias is not checked", "alias"),
    # Step 3: the old folder name (moved by gvig/migrate.py, used until then) and the grun name of a 0.14 worker.
    (r"gvig/paths\.py", r'OLD_NAME = "gimg"|GIMG_\*', "old default folder, used until migrated", "alias"),
    (r"gvig/migrate\.py", r"(?i)gimg", "the gimg -> gvig folder move itself", "alias"),
    (r"gvig/(cli|doctor)\.py", r"Move the gimg folders|The gimg -> gvig folder move", "describes the folder move", "alias"),
    (r"arrancar\.sh", r"las viejas de gimg", "old folders used until migrated", "alias"),
    (r"gvig/worker\.py", r'OWN_APPS = \("gvig", "gimg"\)', "grun name of a 0.14 worker that may still hold", "alias"),
    (r"tests/test_migrate\.py", r"(?i)gimg", "tests the folder move", "alias"),
    (r"tests/test_gpu_lock\.py", r'"gimg"|of_a_0_14_gimg', "a 0.14 worker holding the GPU as gimg", "alias"),
    # Step 4: user-facing texts.
    (r"gvig/brandsheet\.py", r"<!-- gimg brand md", "marker text of the md block", "texts"),
    (r"(install|instalar)\.sh", r"gimg (app install|doctor|\$VER)|`gimg ", "say/die texts", "texts"),
    (r"tests/test_brandsheet_md\.py", r"gimg brand md", "marker and fix text", "texts"),
    (r"tests/test_cli_app\.py", r"gimg (app update|serve)", "message text", "texts"),
    (r"tests/test_doctor\.py", r"gimg (will wait|esperará|brand md)", "message text", "texts"),
    (r"tests/test_hooks_sesion\.py", r"gimg sheet|gimg-captura", "hook texts and temp names", "texts"),
    (r"tests/test_instalar\.py", r"would run: gimg doctor", "say text", "texts"),
    (r"tests/test_install_sh\.py", r"Done: gimg|Hecho: gimg|`gimg app install`", "say/die texts", "texts"),
    (r"tests/test_ollama_wait\.py", r"gimg queue resume", "message text", "texts"),
    (r"tests/test_server_sheet\.py", r"gimg brand init", "fix text", "texts"),
    # Format: never removed.
    (r"gvig/(compose|worker)\.py", r'"gimg"', "key of the PNG text chunk", "format"),
    (r"tests/test_(compose|compose_worker|draft|img2img|png|progress|recompose)\.py", r'"gimg"', "key of the PNG text chunk", "format"),
    (r"tests/test_compose\.py", r"gimg:", "prefix of the compose message about the chunk", "format"),
    (r"tests/test_doc_options\.py", r"gimg\|gvig", "accepts both command names in docs", "format"),
    # Last, so the entries above match first: the rest of the tests of the alias, the bridge and the old marks.
    (r"tests/test_(appinstall|instalar|install_sh)\.py", r"gimg", "tests of the alias, the bridge and the old marks", "alias"),
]


def scan(files):
    """Yield (path, line number, text, entry index or None) for each gimg in `files` (path -> text)."""
    for path, text in files.items():
        for number, line in enumerate(text.splitlines(), 1):
            if not re.search("gimg", line, re.I):
                continue
            hit = next((i for i, (p, rx, _, _) in enumerate(ALIASES)
                        if re.fullmatch(p, path) and re.search(rx, line)), None)
            yield path, number, line.strip(), hit


def tracked():
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
    files = {}
    for path in out:
        if not path or not path.startswith(SCANNED) or path.startswith(SKIPPED):
            continue
        if path.startswith("examples/pilot/") and not path.endswith((".sh", ".py")):
            continue
        try:
            files[path] = (ROOT / path).read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError):
            continue
    return files


class GvigRename(unittest.TestCase):
    def test_no_gimg_outside_the_alias_list(self):
        bad = ["%s:%d: %s" % (p, n, t[:120]) for p, n, t, hit in scan(tracked()) if hit is None]
        self.assertEqual(bad, [], "gimg outside the alias list:\n" + "\n".join(bad))

    def test_alias_list_has_no_dead_entries(self):
        used = {hit for _, _, _, hit in scan(tracked())}
        dead = [ALIASES[i][:2] for i in range(len(ALIASES)) if i not in used]
        self.assertEqual(dead, [], "alias entries that match nothing")

    def test_a_new_gimg_is_detected(self):
        found = list(scan({"gvig/new.py": "x = 1\nprint('gimg doctor')\n", "gvig/worker.py": 'x = "gimg"\n'}))
        self.assertEqual([(p, n) for p, n, _, hit in found if hit is None], [("gvig/new.py", 2)])
        self.assertEqual([hit is not None for p, _, _, hit in found if p == "gvig/worker.py"], [True])

    def test_case_is_ignored(self):
        self.assertEqual([h for *_, h in scan({"gvig/x.py": "# GIMG_FOO and Gimg\n"})], [None])


if __name__ == "__main__":
    unittest.main()
