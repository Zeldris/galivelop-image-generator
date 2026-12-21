"""`install.sh` (0.12.0, step 3): the release asset that installs gvig without cloning. Everything runs against a fake
release served by a local HTTP server (`GVIG_RELEASE_BASE`, tests only) with a temporary HOME and `TMPDIR`: nothing
reaches GitHub, and the fake `gvig/__main__.py` and `instalar.sh` of the archive only log how they were called."""
import hashlib
import http.server
import io
import json
import os
import re
import shutil
import subprocess
import tarfile
import tempfile
import threading
import unittest
from pathlib import Path

import tests  # noqa: F401  (isolates the environment)

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "install.sh"
VERSION = "1.2.3"
TOP = "galivelop-image-generator-v" + VERSION
NAME = TOP + ".tar.gz"
REAL_TAR = shutil.which("tar")

FAKE_MAIN = """import json, os, sys
with open(os.environ["FAKE_LOG"], "a") as f:
    f.write(json.dumps({"tool": "gvig", "argv": sys.argv[1:], "cwd": os.getcwd(), "pythonpath": os.environ.get("PYTHONPATH"),
                        "data": os.environ.get("GVIG_DATA_HOME")}) + "\\n")
sys.exit(int(os.environ.get("FAKE_GVIG_EXIT", "0")))
"""
FAKE_INSTALAR = """#!/bin/sh
printf '{"tool": "instalar", "args": "%s"}\\n' "$*" >> "$FAKE_LOG"
exit "${FAKE_INSTALAR_EXIT:-0}"
"""
FAKE_TAR = """#!/bin/sh
echo "$*" >> "$FAKE_TAR_LOG"
exec "%s" "$@"
""" % REAL_TAR


def add(tar, name, data=b"", mode=0o644, kind=tarfile.REGTYPE, linkname=""):
    info = tarfile.TarInfo(name)
    info.type, info.mode, info.linkname = kind, mode, linkname
    info.size = len(data) if kind == tarfile.REGTYPE else 0
    tar.addfile(info, io.BytesIO(data) if kind == tarfile.REGTYPE else None)


def build_tar(extra=(), top=TOP, package="gvig"):
    """`package`: ``gimg`` for a release from before 0.15.0."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        add(tar, top + "/", kind=tarfile.DIRTYPE, mode=0o755)
        add(tar, top + "/%s/" % package, kind=tarfile.DIRTYPE, mode=0o755)
        add(tar, top + "/%s/__init__.py" % package)
        add(tar, top + "/%s/__main__.py" % package, FAKE_MAIN.encode())
        add(tar, top + "/instalar.sh", FAKE_INSTALAR.encode(), mode=0o755)
        for args in extra:
            add(tar, *args)
    return buf.getvalue()


def sums_for(archive, name=NAME):
    return ("%s  %s\n%s  galivelop-product.json\n%s  install.sh\n"
            % (hashlib.sha256(archive).hexdigest(), name, "1" * 64, "2" * 64)).encode()


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self):
        super().__init__(("127.0.0.1", 0), Handler)
        self.routes, self.requests = {}, []


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.requests.append(self.path)
        data = self.server.routes.get(self.path)
        self.send_response(200 if data is not None else 404)
        self.send_header("Content-Length", str(len(data or b"")))
        self.end_headers()
        self.wfile.write(data or b"")

    def log_message(self, *args):
        pass


@unittest.skipUnless(shutil.which("sh") and REAL_TAR and shutil.which("curl"), "needs sh, tar and curl")
class InstallBase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.home, self.tmpdir, self.fakebin = self.tmp / "home", self.tmp / "tmpdir", self.tmp / "fakebin"
        for d in (self.home, self.tmpdir, self.fakebin):
            d.mkdir()
        self.log, self.tar_log = self.tmp / "calls.log", self.tmp / "tar.log"
        self.server = Server()
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop)
        self.base = "http://127.0.0.1:%d/releases" % self.server.server_address[1]

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(5)

    def publish(self, archive=None, sums=None, version=VERSION):
        archive = build_tar() if archive is None else archive
        sums = sums_for(archive) if sums is None else sums
        for directory in ("/releases/latest/download/", "/releases/download/v%s/" % version):
            self.server.routes[directory + NAME] = archive
            self.server.routes[directory + "SHA256SUMS"] = sums
        return archive

    def env(self, **extra):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GVIG_", "XDG_", "FAKE_"))}
        env.update(HOME=str(self.home), TMPDIR=str(self.tmpdir), GVIG_LANG="en", GVIG_RELEASE_BASE=self.base,
                   GVIG_DATA_HOME=str(self.tmp / "data"), FAKE_LOG=str(self.log), FAKE_TAR_LOG=str(self.tar_log))
        env.update(extra)
        return env

    def run_script(self, *args, stdin=None, **extra):
        cmd = ["sh", str(SCRIPT), *args] if stdin is None else ["sh", "-s", "--", *args]
        return subprocess.run(cmd, capture_output=True, text=True, env=self.env(**extra), cwd=str(self.tmp), input=stdin,
                              timeout=120)

    def calls(self):
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()] if self.log.exists() else []

    def wrap_tar(self):
        (self.fakebin / "tar").write_text(FAKE_TAR, encoding="utf-8")
        os.chmod(self.fakebin / "tar", 0o755)
        return "%s:%s" % (self.fakebin, os.environ["PATH"])

    def extractions(self):
        return [c for c in (self.tar_log.read_text().splitlines() if self.tar_log.exists() else []) if " -x" in " " + c]

    def assertNothingLeft(self):
        self.assertEqual(list(self.tmpdir.iterdir()), [], "the temporary folder was not removed")
        self.assertEqual(list(self.home.iterdir()), [], "install.sh wrote into HOME")


class ScriptTextTests(unittest.TestCase):
    TEXT = SCRIPT.read_text(encoding="utf-8")

    def test_it_parses_is_executable_and_shellcheck_has_no_warnings(self):
        self.assertTrue(os.access(SCRIPT, os.X_OK))
        self.assertTrue(self.TEXT.startswith("#!/bin/sh\n"))
        subprocess.run(["sh", "-n", str(SCRIPT)], check=True)
        if shutil.which("shellcheck"):
            done = subprocess.run(["shellcheck", "-s", "sh", "-S", "warning", str(SCRIPT)], capture_output=True, text=True)
            self.assertEqual((done.returncode, done.stdout), (0, ""))

    def test_nothing_runs_until_the_last_line_calls_main(self):
        lines = self.TEXT.rstrip("\n").split("\n")
        self.assertEqual(lines[-1], '{ main "$@"; }')  # in braces: any cut of it is a syntax error
        self.assertEqual(self.TEXT.count('main "$@"'), 1)
        for line in lines[:-1]:  # at column 0 only comments, assignments, function heads, `}` and the LANG `case`
            if line and not line.startswith((" ", "#")):
                self.assertRegex(line, r'^([A-Za-z_]+=|[a-z_]+\(\) \{( #.*)?$|\}$|case |esac$)', line)

    def test_the_documented_test_variable_and_the_public_url_are_in_the_header(self):
        header = "\n".join(self.TEXT.split("\n")[:25])
        self.assertIn("GVIG_RELEASE_BASE", header)
        self.assertIn("curl -fsSL https://github.com/Zeldris/galivelop-image-generator/releases/latest/download/install.sh | sh", header)


class RunTests(InstallBase):
    def test_latest_installs_the_app_from_the_verified_archive_then_the_engine_without_a_launcher(self):
        self.publish()
        done = self.run_script()
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertEqual(self.server.requests, ["/releases/latest/download/SHA256SUMS", "/releases/latest/download/" + NAME])
        app, engine = self.calls()
        self.assertEqual(app["argv"], ["app", "install", "--version", VERSION])
        self.assertTrue(app["cwd"].endswith("/" + TOP), app["cwd"])  # runs the extracted copy
        self.assertEqual(app["pythonpath"], app["cwd"])
        self.assertEqual(app["data"], str(self.tmp / "data"))  # the folders of the caller reach gvig
        self.assertEqual(engine, {"tool": "instalar", "args": "--skip-launcher"})
        for step in ("[1/4]", "[2/4]", "[3/4]", "[4/4]", "Done: gvig %s installed" % VERSION):
            self.assertIn(step, done.stdout)
        self.assertIn("TEST MODE: GVIG_RELEASE_BASE=%s replaces GitHub" % self.base, done.stdout)
        self.assertLess(done.stdout.index("TEST MODE"), done.stdout.index("[1/4]"))  # before anything is downloaded
        self.assertNothingLeft()

    def test_it_works_piped_into_sh_like_the_documented_command(self):
        self.publish()
        done = self.run_script(stdin=SCRIPT.read_text(encoding="utf-8"))
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertEqual([c["tool"] for c in self.calls()], ["gvig", "instalar"])
        self.assertNothingLeft()

    def test_a_version_and_models_are_passed_on_and_a_leading_v_is_accepted(self):
        self.publish()
        done = self.run_script("--version", "v" + VERSION, "--with", "flux3-klein-q8", "--with", "other-1", GVIG_LANG="es")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertEqual(self.server.requests, ["/releases/download/v%s/SHA256SUMS" % VERSION, "/releases/download/v%s/%s" % (VERSION, NAME)])
        self.assertEqual(self.calls()[1]["args"], "--skip-launcher --with flux3-klein-q8 --with other-1")
        self.assertIn("Buscando la release (%s)" % VERSION, done.stdout)
        self.assertIn("MODO DE PRUEBA: GVIG_RELEASE_BASE=%s" % self.base, done.stdout)
        self.assertIn("Hecho: gvig %s instalado" % VERSION, done.stdout)

    def test_no_engine_installs_only_the_app_and_never_calls_the_engine_script(self):
        self.publish()
        done = self.run_script("--no-engine")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertEqual([c["tool"] for c in self.calls()], ["gvig"])
        self.assertEqual(len(self.server.requests), 2)  # SHA256SUMS and the archive: nothing else is downloaded
        self.assertIn("No engine or models (--no-engine)", done.stdout)
        self.assertNothingLeft()

    def test_without_curl_it_uses_wget(self):
        if not shutil.which("wget"):
            self.skipTest("needs wget")
        self.publish()
        bare = self.tmp / "bin-without-curl"
        bare.mkdir()
        for bindir in ("/usr/bin", "/bin"):
            for entry in os.listdir(bindir):
                if entry != "curl" and not os.path.lexists(bare / entry):
                    os.symlink(os.path.join(bindir, entry), bare / entry)
        done = self.run_script("--no-engine", PATH=str(bare))
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertEqual([c["tool"] for c in self.calls()], ["gvig"])


class TruncatedDownloadTests(InstallBase):
    def test_a_script_cut_short_runs_nothing(self):
        self.publish()
        text = SCRIPT.read_text(encoding="utf-8")
        last = text.rindex('{ main "$@"; }')
        cuts = {i + 1 for i, ch in enumerate(text[:last]) if ch == "\n"}  # every line boundary before `main`
        cuts |= {len(text) // 4, len(text) // 2, 3 * len(text) // 4, last - 1}
        cuts |= set(range(last, len(text) - 1))  # every cut of the last line, `{ main` (right after the word) included
        self.assertIn(last + len("{ main"), cuts)
        self.assertGreater(len(cuts), 100)
        for cut in sorted(cuts):
            done = self.run_script(stdin=text[:cut])
            self.assertEqual(self.server.requests, [], "cut at %d ran something: %s" % (cut, done.stderr))
            self.assertFalse(self.log.exists(), cut)
            self.assertEqual(list(self.tmpdir.iterdir()) + list(self.home.iterdir()), [], cut)
        # the same text complete does run (the control of the loop above)
        done = self.run_script(stdin=text)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.server.requests), 2)

    def test_a_cut_inside_a_function_is_a_syntax_error_not_a_partial_run(self):
        text = SCRIPT.read_text(encoding="utf-8")
        done = self.run_script(stdin=text[:text.index("  # ---- 3.")], LC_ALL="C", LANGUAGE="C")
        self.assertNotEqual(done.returncode, 0)
        self.assertRegex(done.stderr, r"(?i)syntax|unexpected|end of file")
        self.assertEqual(self.server.requests, [])


class VerificationTests(InstallBase):
    def test_a_sha256_that_does_not_match_stops_before_extracting_anything(self):
        archive = build_tar()
        self.publish(archive, sums=sums_for(archive + b"x"))
        done = self.run_script(PATH=self.wrap_tar())
        self.assertEqual(done.returncode, 1)
        self.assertIn("the sha256 of %s does not match SHA256SUMS" % NAME, done.stderr)
        self.assertIn("nothing was extracted", done.stderr)
        self.assertEqual(self.extractions(), [])
        self.assertFalse(self.log.exists())
        self.assertNothingLeft()

    def test_a_sums_file_without_the_archive_or_with_two_is_refused(self):
        archive = build_tar()
        self.publish(archive, sums=b"%s  install.sh\n" % (b"3" * 64))
        done = self.run_script()
        self.assertEqual(done.returncode, 1)
        self.assertIn("SHA256SUMS must list exactly one galivelop-image-generator-vX.Y.Z.tar.gz (it has 0)", done.stderr)
        other = sums_for(archive) + sums_for(archive, "galivelop-image-generator-v9.9.9.tar.gz")
        self.publish(archive, sums=other)
        done = self.run_script()
        self.assertIn("(it has 2)", done.stderr)
        self.assertFalse(self.log.exists())

    def test_a_sums_file_of_another_version_than_the_requested_one_is_refused(self):
        archive = build_tar()
        other = "galivelop-image-generator-v9.9.9.tar.gz"
        self.server.routes["/releases/download/v%s/SHA256SUMS" % VERSION] = sums_for(archive, other)
        done = self.run_script("--version", VERSION)
        self.assertEqual(done.returncode, 1)
        self.assertIn("SHA256SUMS is for version 9.9.9, not the requested %s" % VERSION, done.stderr)
        self.assertEqual(self.server.requests, ["/releases/download/v%s/SHA256SUMS" % VERSION])

    def test_an_archive_with_parent_paths_is_refused_before_extracting(self):
        archive = build_tar([(TOP + "/../evil.txt", b"x")])
        self.publish(archive)
        done = self.run_script(PATH=self.wrap_tar())
        self.assertEqual(done.returncode, 1)
        self.assertIn("%s has absolute or `..` paths; not extracting" % NAME, done.stderr)
        self.assertEqual(self.extractions(), [])
        self.assertFalse(self.log.exists())
        self.assertFalse((self.tmp / "evil.txt").exists() or (self.tmpdir / "evil.txt").exists())
        self.assertNothingLeft()

    def test_an_archive_with_absolute_paths_is_refused(self):
        self.publish(build_tar([("/abs-evil.txt", b"x")]))
        done = self.run_script(PATH=self.wrap_tar())
        self.assertEqual(done.returncode, 1)
        self.assertIn("has absolute or `..` paths; not extracting", done.stderr)
        self.assertEqual(self.extractions(), [])

    def test_an_archive_with_links_is_refused(self):
        self.publish(build_tar([(TOP + "/sneaky", b"", 0o777, tarfile.SYMTYPE, "/etc")]))
        done = self.run_script(PATH=self.wrap_tar())
        self.assertEqual(done.returncode, 1)
        self.assertIn("has links or special files; not extracting", done.stderr)
        self.assertEqual(self.extractions(), [])
        self.assertFalse(self.log.exists())

    def test_an_archive_with_files_outside_its_top_folder_is_refused(self):
        self.publish(build_tar([("other-folder/file.txt", b"x")]))
        done = self.run_script(PATH=self.wrap_tar())
        self.assertEqual(done.returncode, 1)
        self.assertIn("has files outside %s/; not extracting" % TOP, done.stderr)
        self.assertEqual(self.extractions(), [])

    def test_an_archive_that_is_not_a_tarball_or_has_no_gvig_is_refused(self):
        self.publish(b"not a tarball")
        done = self.run_script()
        self.assertEqual(done.returncode, 1)
        self.assertIn("%s is not a valid tar.gz" % NAME, done.stderr)
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tar:
            add(tar, TOP + "/README.md", b"x")
        self.publish(buf.getvalue())
        done = self.run_script()
        self.assertEqual(done.returncode, 1)
        self.assertIn("%s has no gvig/__main__.py" % NAME, done.stderr)
        self.assertFalse(self.log.exists())
        self.assertNothingLeft()


class FailureTests(InstallBase):
    def test_a_download_that_fails_says_which_url(self):
        done = self.run_script()  # nothing is published: 404
        self.assertEqual(done.returncode, 1)
        self.assertIn("could not download %s/latest/download/SHA256SUMS" % self.base, done.stderr)
        self.assertNothingLeft()
        self.publish()
        del self.server.routes["/releases/latest/download/" + NAME]
        done = self.run_script("--no-engine", GVIG_LANG="es")
        self.assertEqual(done.returncode, 1)
        self.assertIn("no se pudo descargar %s/latest/download/%s" % (self.base, NAME), done.stderr)
        self.assertFalse(self.log.exists())

    def test_a_failing_app_install_stops_before_the_engine(self):
        self.publish()
        done = self.run_script(FAKE_GVIG_EXIT="3")
        self.assertEqual(done.returncode, 1)
        self.assertIn("`gvig app install` failed; the engine and models were not touched", done.stderr)
        self.assertEqual([c["tool"] for c in self.calls()], ["gvig"])
        self.assertNothingLeft()

    def test_a_failing_engine_script_says_the_app_is_installed_and_how_to_retry(self):
        self.publish()
        done = self.run_script("--version", VERSION, FAKE_INSTALAR_EXIT="1")
        self.assertEqual(done.returncode, 1)
        self.assertIn("the app is installed, but the engine or models failed; retry with `sh install.sh --version %s`" % VERSION,
                      done.stderr)
        self.assertNotIn("Done:", done.stdout)

    def test_bad_arguments_fail_with_their_reason_and_before_any_download(self):
        for args, message in ((["--nope"], "unknown option: --nope"), (["--with"], "--with needs a model id"),
                              (["--with", "a b;c"], "invalid model id in --with: a b;c"),
                              (["--version"], "--version needs a version (X.Y.Z)"),
                              (["--version", "1.2"], "invalid version: 1.2 (expected X.Y.Z)"),
                              (["--version", "../../x"], "invalid version"),
                              (["--no-engine", "--with", "m"], "--with makes no sense with --no-engine")):
            done = self.run_script(*args)
            self.assertEqual(done.returncode, 1, args)
            self.assertIn(message, done.stderr)
        self.assertEqual(self.server.requests, [])
        done = self.run_script("--nope", GVIG_LANG="es")
        self.assertIn("opción desconocida: --nope", done.stderr)

    def test_help_prints_the_usage(self):
        # also piped into sh, where $0 is `sh` and there is no file to read it from
        for stdin in (None, SCRIPT.read_text(encoding="utf-8")):
            done = self.run_script("--help", stdin=stdin)
            self.assertEqual((done.returncode, done.stderr), (0, ""))
            for needle in ("--version X.Y.Z", "--no-engine", "--with <id>",
                           "curl -fsSL https://github.com/Zeldris/galivelop-image-generator/releases/latest/download/install.sh | sh"):
                self.assertIn(needle, done.stdout, stdin is not None)
        self.assertEqual(self.server.requests, [])

    def test_python_older_than_3_10_or_missing_tools_stop_with_a_reason(self):
        old = self.fakebin / "python3"
        old.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        os.chmod(old, 0o755)
        done = self.run_script(PATH="%s:%s" % (self.fakebin, os.environ["PATH"]))
        self.assertEqual(done.returncode, 1)
        self.assertIn("Python 3.10 or newer (python3) is required", done.stderr)
        done = self.run_script(PATH="%s:%s" % (self.fakebin, os.environ["PATH"]), GVIG_LANG="es")
        self.assertIn("hace falta Python 3.10 o más", done.stderr)
        for missing, message in (("curl wget", "curl (or wget) is missing"), ("sha256sum shasum", "sha256sum (or shasum) is missing"),
                                 ("unzip", "unzip is missing and the engine needs it")):
            folder = self.tmp / ("without-" + missing.replace(" ", "-"))
            folder.mkdir()
            for bindir in ("/usr/bin", "/bin", "/usr/bin/core_perl"):
                for entry in os.listdir(bindir) if os.path.isdir(bindir) else ():
                    if entry not in missing.split() and not os.path.lexists(folder / entry):
                        os.symlink(os.path.join(bindir, entry), folder / entry)
            done = self.run_script(PATH=str(folder))
            self.assertEqual(done.returncode, 1, missing)
            self.assertIn(message, done.stderr)
        self.assertEqual(self.server.requests, [])


class ReleaseAssetsTests(unittest.TestCase):
    def test_the_repository_slug_is_the_same_in_appinstall_install_sh_and_the_product_manifest(self):
        from gvig import appinstall
        url = "https://github.com/%s" % appinstall.REPO_SLUG
        repo_url = re.search(r'^REPO_URL="([^"]*)"$', SCRIPT.read_text(encoding="utf-8"), re.M)
        self.assertIsNotNone(repo_url, "install.sh has no REPO_URL")
        self.assertEqual(repo_url.group(1), url + "/releases")
        product = json.loads((ROOT / "galivelop-product.json").read_text(encoding="utf-8"))
        self.assertEqual(product["website"], url)
        for lang, text in product["platforms"]["linux-x64"][0]["instructions"].items():
            self.assertIn(url + "/releases/latest/download/install.sh", text, lang)

    def test_release_workflow_uploads_install_sh_and_lists_it_in_sha256sums(self):
        wf = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
        self.assertIn('cp install.sh "$RUNNER_TEMP/install.sh"', wf)
        sums = re.search(r'sha256sum ([^>\n]*) > SHA256SUMS', wf)
        self.assertIsNotNone(sums, "release.yml has no `sha256sum ... > SHA256SUMS`")
        self.assertEqual(sums.group(1).split(), ['"$archive"', "galivelop-product.json", "install.sh"])
        upload = re.search(r'gh release upload .*', wf).group(0)
        for asset in ('"$RUNNER_TEMP/$archive"', '"$RUNNER_TEMP/galivelop-product.json"', '"$RUNNER_TEMP/install.sh"',
                      '"$RUNNER_TEMP/SHA256SUMS"'):
            self.assertIn(asset, upload)

    def test_the_product_manifest_points_to_install_sh_without_cloning(self):
        product = json.loads((ROOT / "galivelop-product.json").read_text(encoding="utf-8"))
        self.assertEqual(product["schemaVersion"], 1)
        steps = product["platforms"]["linux-x64"]
        self.assertEqual([s["type"] for s in steps], ["script"])
        url = "https://github.com/Zeldris/galivelop-image-generator/releases/latest/download/install.sh"
        self.assertEqual(sorted(steps[0]["instructions"]), ["en", "es", "gl"])
        for lang, text in steps[0]["instructions"].items():
            self.assertIn("curl -fsSL %s | sh" % url, text, lang)
            self.assertIn("Vulkan", text, lang)
            self.assertIn("3.10", text, lang)
            self.assertNotIn("git", text.replace("github", ""), lang)




SITECUSTOMIZE = """import os
api = os.environ.get("FAKE_API")
if api:
    from gvig import appinstall as A
    A.check_url = lambda url: url
    A.API_LATEST = api + "/latest"
    A.API_TAG = api + "/tag/v%s"
"""


def real_tar():
    """A release archive with the REAL `gvig` package of this checkout, plus a `sitecustomize.py` that only points the
    GitHub URLs of `gvig.appinstall` at the local server (that module accepts https on GitHub and nothing else)."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        add(tar, TOP + "/", kind=tarfile.DIRTYPE, mode=0o755)
        add(tar, TOP + "/sitecustomize.py", SITECUSTOMIZE.encode())
        for path in sorted((ROOT / "gvig").rglob("*")):
            name = TOP + "/" + path.relative_to(ROOT).as_posix()
            if path.is_dir():
                if path.name != "__pycache__":
                    add(tar, name + "/", kind=tarfile.DIRTYPE, mode=0o755)
            elif "__pycache__" not in path.parts:
                add(tar, name, path.read_bytes())
    return buf.getvalue()


class RealAppInstallTests(InstallBase):
    """`install.sh` -> the real `gvig app install` of the archive, against the local server."""

    def publish_real(self, archive=None, sums=None):
        archive = self.publish(real_tar() if archive is None else archive, sums)
        dl = self.base + "/download/v%s/" % VERSION
        doc = json.dumps({"tag_name": "v" + VERSION, "assets": [
            {"name": NAME, "browser_download_url": dl + NAME},
            {"name": "SHA256SUMS", "browser_download_url": dl + "SHA256SUMS"}]}).encode()
        self.server.routes["/api/latest"] = self.server.routes["/api/tag/v" + VERSION] = doc
        return archive

    def run_real(self, *args, **extra):
        return self.run_script("--no-engine", *args, FAKE_API=self.base.replace("/releases", "/api"), **extra)

    def test_a_release_from_before_the_rename_installs_with_its_gimg_package(self):
        # `--version 0.14.0`: its tree has `gimg/` instead of `gvig/`
        self.publish(build_tar(package="gimg"))
        done = self.run_script("--no-engine")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual([c["argv"][:2] for c in self.calls()], [["app", "install"]])
        # the closing text names the command that release really has
        self.assertIn("%s doctor" % ("gim" + "g"), done.stdout + done.stderr)
        self.assertNotIn("gvig doctor", done.stdout + done.stderr)
        self.publish(build_tar(package="other"))
        done = self.run_script("--no-engine")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("has no gvig/__main__.py", done.stderr)

    def test_the_real_app_install_leaves_current_the_manifest_and_the_launcher(self):
        self.publish_real()
        done = self.run_real()
        self.assertEqual((done.returncode, done.stderr), (0, ""), done.stdout)
        app = self.tmp / "data" / "app"
        self.assertTrue((app / "current" / "gvig" / "__main__.py").is_file())
        self.assertEqual(os.path.realpath(app / "current"), os.path.realpath(app / VERSION))
        manifest = json.loads((self.tmp / "data" / "install.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["version"], VERSION)
        launchers = [p for p in self.home.rglob("*") if p.is_file() and "gvig-app-install" in p.read_text(errors="ignore")]
        self.assertTrue(launchers, "no launcher written under HOME")

    def test_a_pinned_version_installs_too(self):
        self.publish_real()
        done = self.run_real("--version", VERSION)
        self.assertEqual((done.returncode, done.stderr), (0, ""), done.stdout)
        self.assertTrue((self.tmp / "data" / "install.json").is_file())

    def test_a_sha256_that_does_not_match_installs_nothing(self):
        archive = self.publish_real()
        self.publish(archive, sums_for(archive + b"x"))
        done = self.run_real()
        self.assertEqual(done.returncode, 1)
        self.assertIn("does not match SHA256SUMS", done.stderr)
        self.assertFalse((self.tmp / "data" / "app").exists())

    def test_a_server_without_the_release_fails_saying_the_url(self):
        done = self.run_real()
        self.assertEqual(done.returncode, 1)
        self.assertIn("could not download", done.stderr)
        self.assertIn("/releases/latest/download/SHA256SUMS", done.stderr)
        self.assertFalse((self.tmp / "data").exists())

    def test_a_missing_api_release_makes_app_install_fail_and_install_sh_says_so(self):
        self.publish()  # files exist, but the API answers 404
        archive = real_tar()
        self.publish(archive)
        done = self.run_real()
        self.assertEqual(done.returncode, 1)
        self.assertIn("`gvig app install` failed", done.stderr)
        self.assertFalse((self.tmp / "data" / "install.json").exists())


if __name__ == "__main__":
    unittest.main()
