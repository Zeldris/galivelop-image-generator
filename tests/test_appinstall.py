"""0.12.0 step 1: app install core. No network, no real HOME: a fake `fetch` serves a tar.gz built in memory."""
import contextlib
import hashlib
import io
import itertools
import shutil
import stat
import json
import os
import shlex
import subprocess
import tarfile
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path
from unittest import mock

import tests  # noqa: F401  (isolates the environment)
from gvig import appinstall as A, fsutil, models, paths, queue
from gvig.errors import GvigError


def make_tar(version, extra=(), files=None, top=None):
    """A release-like tar.gz; `extra` are ready TarInfo (+ data) tuples."""
    top = top or "galivelop-image-generator-v%s" % version
    files = files if files is not None else {"gvig/__init__.py": "", "gvig/__main__.py": "print(%r)\n" % version,
                                             "docs/icono.svg": "<svg/>"}
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        d = tarfile.TarInfo(top)
        d.type = tarfile.DIRTYPE
        tar.addfile(d)
        for name, text in files.items():
            raw = text.encode()
            info = tarfile.TarInfo(top + "/" + name)
            info.size = len(raw)
            info.mode = 0o644
            tar.addfile(info, io.BytesIO(raw))
        for info, raw in extra:
            tar.addfile(info, io.BytesIO(raw) if raw is not None else None)
    return buf.getvalue()


class FakeNet:
    def __init__(self):
        self.releases = {}
        self.latest = None
        self.offline = False
        self.calls = []

    def add(self, version, tar_bytes=None, sums=None, latest=True, assets=True):
        tag = "v" + version
        tar_bytes = tar_bytes if tar_bytes is not None else make_tar(version)
        name = "galivelop-image-generator-%s.tar.gz" % tag
        sums = sums if sums is not None else "%s  %s\n" % (hashlib.sha256(tar_bytes).hexdigest(), name)
        base = "https://github.com/%s/releases/download/%s/" % (A.REPO_SLUG, tag)
        listed = [{"name": name, "browser_download_url": base + name},
                  {"name": "SHA256SUMS", "browser_download_url": base + "SHA256SUMS"}] if assets else []
        self.releases[tag] = {"tag_name": tag, "assets": listed}
        self.files = getattr(self, "files", {})
        self.files[base + name] = tar_bytes
        self.files[base + "SHA256SUMS"] = sums.encode()
        if latest:
            self.latest = tag

    def __call__(self, url, out=None):
        self.calls.append(url)
        data = self.get(url)
        if out is None:
            return data
        out.write(data)
        return len(data)

    def get(self, url):
        if self.offline:
            raise GvigError("app.no_network", url=url, reason="offline")
        if url == A.API_LATEST:
            return json.dumps(self.releases[self.latest]).encode()
        for tag, rel in self.releases.items():
            if url == A.API_TAG % tag[1:]:
                return json.dumps(rel).encode()
        if url in self.files:
            return self.files[url]
        raise GvigError("app.no_network", url=url, reason="404")


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.home = self.tmp / "home"
        self.home.mkdir()
        env = {"GVIG_DATA_HOME": str(self.tmp / "data"), "GVIG_CONFIG_HOME": str(self.tmp / "config"),
               "GVIG_MODELS_HOME": str(self.tmp / "models")}
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.data = self.tmp / "data"
        self.net = FakeNet()

    def install(self, version=None):
        return A.install(version, fetch=self.net, home=self.home)

    def current(self):
        return os.readlink(self.data / "app" / "current")


class InstallTests(Base):
    def test_install_lays_out_version_current_launcher_desktop_icon_manifest(self):
        self.net.add("0.12.0")
        manifest = self.install()
        self.assertEqual(manifest["version"], "0.12.0")
        self.assertEqual(self.current(), "0.12.0")
        self.assertTrue((self.data / "app" / "0.12.0" / "gvig" / "__main__.py").is_file())
        self.assertFalse((self.data / "app" / "0.12.0" / "galivelop-image-generator-v0.12.0").exists())
        launcher = self.home / ".local" / "bin" / "gvig"
        self.assertTrue(os.access(launcher, os.X_OK))
        self.assertIn("PYTHONPATH='%s'" % (self.data / "app" / "current"), launcher.read_text())
        desktop = (self.home / ".local/share/applications/galivelop-image-generator.desktop").read_text()
        for line in ("Exec=%s ui" % launcher, "Icon=galivelop-image-generator", "Terminal=false", "Categories=Graphics;"):
            self.assertIn(line, desktop)
        self.assertEqual((self.home / ".local/share/icons/hicolor/scalable/apps/galivelop-image-generator.svg").read_text(),
                         "<svg/>")
        saved = json.loads((self.data / "install.json").read_text())
        self.assertEqual(saved["version"], "0.12.0")
        self.assertEqual(saved["launcher"], str(launcher))
        self.assertIn("installedAt", saved)

    def test_sha_mismatch_installs_nothing(self):
        self.net.add("0.12.0", sums="%s  galivelop-image-generator-v0.12.0.tar.gz\n" % ("0" * 64))
        with self.assertRaises(GvigError) as ctx:
            self.install()
        self.assertEqual(ctx.exception.code, "app.sha_mismatch")
        self.assertFalse((self.data / "app" / "0.12.0").exists())
        self.assertFalse((self.data / "install.json").exists())
        self.assertFalse((self.home / ".local").exists())

    def test_missing_asset_and_missing_sum_have_their_own_error(self):
        self.net.add("0.12.0", assets=False)
        with self.assertRaises(GvigError) as ctx:
            self.install()
        self.assertEqual(ctx.exception.code, "app.asset_missing")
        net = FakeNet()
        net.add("0.12.0", sums="%s  other.tar.gz\n" % ("0" * 64))
        with self.assertRaises(GvigError) as ctx:
            A.install(fetch=net, home=self.home)
        self.assertEqual(ctx.exception.code, "app.sha_missing")

    def test_sha_is_checked_before_the_archive_is_opened(self):
        self.net.add("0.12.0", tar_bytes=b"not a tar at all", sums="%s  galivelop-image-generator-v0.12.0.tar.gz\n" % ("1" * 64))
        with mock.patch.object(A.tarfile, "open", side_effect=AssertionError("opened")):
            with self.assertRaises(GvigError) as ctx:
                self.install()
        self.assertEqual(ctx.exception.code, "app.sha_mismatch")

    def test_bad_version_is_rejected(self):
        with self.assertRaises(GvigError) as ctx:
            A.install("../x", fetch=self.net, home=self.home)
        self.assertEqual(ctx.exception.code, "app.bad_version")

    def test_malicious_archives_are_rejected(self):
        def link(name, target, kind=tarfile.SYMTYPE):
            info = tarfile.TarInfo(name)
            info.type = kind
            info.linkname = target
            return (info, None)

        def reg(name):
            info = tarfile.TarInfo(name)
            info.size = 1
            return (info, b"x")

        top = "galivelop-image-generator-v0.12.0/"
        cases = {
            "absolute": [reg("/etc/evil")],
            "dotdot": [reg(top + "../evil")],
            "link out": [link(top + "l", "../../outside")],
            "absolute link": [link(top + "l", "/etc/passwd")],
            "hard link": [link(top + "h", "gvig/__main__.py", tarfile.LNKTYPE)],
            # each link looks inside on its own; together `k` is the parent of the folder (review M3)
            "link chain": [link(top + "a", "."), link(top + "k", "a/..")],
            "inner link": [link(top + "alias", "gvig")],
            "fifo": [link(top + "f", "", tarfile.FIFOTYPE)],
            "loose file": [reg("loose")],
        }
        for label, extra in cases.items():
            with self.subTest(label):
                net = FakeNet()
                net.add("0.12.0", tar_bytes=make_tar("0.12.0", extra))
                with self.assertRaises(GvigError) as ctx:
                    A.install(fetch=net, home=self.home)
                self.assertEqual(ctx.exception.code, "app.unsafe_archive")
                self.assertFalse((self.data / "install.json").exists())
                self.assertEqual([p.name for p in (self.data / "app").iterdir()], [])
                self.assertFalse((self.tmp / "evil").exists())

    def test_garbage_is_a_bad_archive(self):
        net = FakeNet()
        net.add("0.13.0", tar_bytes=b"garbage")
        with self.assertRaises(GvigError) as ctx:
            A.install("0.13.0", fetch=net, home=self.home)
        self.assertEqual(ctx.exception.code, "app.bad_archive")

    def test_archive_without_the_package_is_rejected(self):
        self.net.add("0.12.0", tar_bytes=make_tar("0.12.0", files={"README": "x"}))
        with self.assertRaises(GvigError) as ctx:
            self.install()
        self.assertEqual(ctx.exception.code, "app.bad_archive")

    def test_foreign_launcher_is_not_overwritten(self):
        launcher = self.home / ".local" / "bin" / "gvig"
        launcher.parent.mkdir(parents=True)
        launcher.write_text("#!/bin/sh\necho mine\n")
        self.net.add("0.12.0")
        manifest = self.install()
        self.assertTrue(manifest["launcherSkipped"])
        self.assertEqual(launcher.read_text(), "#!/bin/sh\necho mine\n")
        self.assertIsNone(json.loads((self.data / "install.json").read_text())["launcher"])

    def test_launcher_written_by_instalar_sh_is_replaced(self):
        launcher = self.home / ".local" / "bin" / "gvig"
        launcher.parent.mkdir(parents=True)
        launcher.write_text("#!/bin/sh\n# Escrito por instalar.sh (gvig). Written by instalar.sh.\nexec python3 -m gvig \"$@\"\n")
        self.net.add("0.12.0")
        manifest = self.install()
        self.assertFalse(manifest.get("launcherSkipped"))
        self.assertIn("PYTHONPATH='%s'" % (self.data / "app" / "current"), launcher.read_text())


class StatusUpdateTests(Base):
    def test_status_before_and_after_and_offline(self):
        self.net.add("0.12.0")
        self.assertEqual(A.status(self.net), {"installed": False, "version": None, "installedAt": None,
                                              "published": "0.12.0", "upToDate": None})
        self.install()
        st = A.status(self.net)
        self.assertTrue(st["installed"])
        self.assertEqual((st["version"], st["published"], st["upToDate"]), ("0.12.0", "0.12.0", True))
        self.net.offline = True
        st = A.status(self.net)
        self.assertEqual((st["version"], st["published"], st["upToDate"]), ("0.12.0", None, None))

    def test_update_when_up_to_date_downloads_nothing(self):
        self.net.add("0.12.0")
        self.install()
        self.net.calls.clear()
        result = A.update(fetch=self.net, home=self.home)
        self.assertFalse(result["updated"])
        self.assertEqual(self.net.calls, [A.API_LATEST])

    def test_update_to_new_version_keeps_the_previous_and_prunes_older(self):
        self.net.add("0.12.0")
        self.install()
        self.net.add("0.12.1")
        result = A.update(fetch=self.net, home=self.home)
        self.assertEqual((result["updated"], result["version"], result["previous"]), (True, "0.12.1", "0.12.0"))
        self.assertEqual(self.current(), "0.12.1")
        self.assertTrue((self.data / "app" / "0.12.0").is_dir())
        self.net.add("0.12.2")
        A.update(fetch=self.net, home=self.home)
        names = sorted(p.name for p in (self.data / "app").iterdir())
        self.assertEqual(names, ["0.12.1", "0.12.2", "current"])
        self.assertEqual(json.loads((self.data / "install.json").read_text())["version"], "0.12.2")

    def test_failed_update_leaves_current_as_it_was(self):
        self.net.add("0.12.0")
        self.install()
        before = (self.current(), (self.data / "install.json").read_text())
        for bad in ({"tar_bytes": make_tar("0.12.1", files={"README": "x"})},
                    {"tar_bytes": make_tar("0.12.1"), "sums": "%s  galivelop-image-generator-v0.12.1.tar.gz\n" % ("2" * 64)}):
            self.net.add("0.12.1", **bad)
            with self.assertRaises(GvigError):
                A.update(fetch=self.net, home=self.home)
            self.assertEqual((self.current(), (self.data / "install.json").read_text()), before)
            self.assertFalse((self.data / "app" / "0.12.1").exists())
            self.assertEqual(sorted(p.name for p in (self.data / "app").iterdir()), ["0.12.0", "current"])
        self.net.offline = True
        with self.assertRaises(GvigError) as ctx:
            A.update(fetch=self.net, home=self.home)
        self.assertEqual(ctx.exception.code, "app.no_network")
        self.assertEqual(self.current(), "0.12.0")

    def test_current_switch_is_a_replace_of_a_temporary_link(self):
        self.net.add("0.12.0")
        self.install()
        self.net.add("0.12.1")
        with mock.patch.object(A.os, "replace", wraps=os.replace) as rep:
            A.update(fetch=self.net, home=self.home)
        self.assertTrue(any(str(c.args[1]).endswith("/app/current") for c in rep.call_args_list))


class UninstallTests(Base):
    def setUp(self):
        super().setUp()
        self.net.add("0.12.0")
        self.install()
        (self.data / "projects" / "p").mkdir(parents=True)
        (self.data / "projects" / "p" / "x.json").write_text("{}")
        (self.tmp / "models").mkdir()
        (self.tmp / "models" / "m.gguf").write_text("m")
        (self.tmp / "config").mkdir()
        (self.tmp / "config" / "config.json").write_text("{}")

    def test_uninstall_keeps_data_models_and_config(self):
        result = A.uninstall(home=self.home)
        self.assertEqual(result["kept"], [])
        self.assertFalse((self.data / "app").exists())
        self.assertFalse((self.data / "install.json").exists())
        self.assertFalse((self.home / ".local/bin/gvig").exists())
        self.assertFalse((self.home / ".local/share/applications/galivelop-image-generator.desktop").exists())
        self.assertFalse((self.home / ".local/share/icons/hicolor/scalable/apps/galivelop-image-generator.svg").exists())
        self.assertTrue((self.data / "projects" / "p" / "x.json").exists())
        self.assertTrue((self.tmp / "models" / "m.gguf").exists())
        self.assertTrue((self.tmp / "config" / "config.json").exists())

    def test_purge_needs_confirm_and_then_deletes_data_and_config(self):
        with self.assertRaises(GvigError) as ctx:
            A.uninstall(purge=True, home=self.home)
        self.assertEqual(ctx.exception.code, "app.purge_unconfirmed")
        self.assertTrue((self.data / "app").exists())  # nothing was touched
        self.assertTrue((self.home / ".local/bin/gvig").exists())
        A.uninstall(purge=True, confirm=True, home=self.home)
        for gone in (self.data, self.tmp / "config"):
            self.assertFalse(gone.exists(), gone)
        self.assertTrue((self.tmp / "models" / "m.gguf").exists())  # not a catalog file of an outside models folder

    def test_purge_of_models_inside_data_goes_with_the_data(self):
        with mock.patch.dict(os.environ):
            del os.environ["GVIG_MODELS_HOME"]
            (self.data / "models" / "diffusion").mkdir(parents=True)
            (self.data / "models" / "diffusion" / "x.gguf").write_text("x")
            A.uninstall(purge=True, confirm=True, home=self.home)
        self.assertFalse(self.data.exists())

    def test_purge_refuses_the_home_folder(self):
        with mock.patch.dict(os.environ, {"GVIG_DATA_HOME": str(self.home)}):
            with self.assertRaises(GvigError) as ctx:
                A.uninstall(purge=True, confirm=True, home=self.home)
        self.assertEqual(ctx.exception.code, "app.unsafe_purge")
        self.assertTrue(self.home.exists())

    def assert_refused(self, env=None, path=None, **patches):
        """A purge with `env` is refused with app.unsafe_purge naming `path`, and nothing at all changes."""
        launcher = self.home / ".local/bin/gvig"
        before = sorted(str(p) for p in self.tmp.rglob("*"))
        with mock.patch.dict(os.environ, env or {}), contextlib.ExitStack() as stack:
            for target, value in patches.items():
                stack.enter_context(mock.patch(target, value))
            with self.assertRaises(GvigError) as ctx:
                A.uninstall(purge=True, confirm=True, home=self.home)
        self.assertEqual(ctx.exception.code, "app.unsafe_purge")
        if path is not None:
            self.assertEqual(ctx.exception.params["path"], str(path))
        self.assertTrue(launcher.exists())
        self.assertEqual(sorted(str(p) for p in self.tmp.rglob("*")), before)

    def test_purge_keeps_an_outside_models_folder_and_its_other_files(self):
        # review G1: GVIG_MODELS_HOME may be an SD card with other things on it: only the catalog's files go
        catalog = models.load_catalog()
        model = sorted(catalog["models"])[0]
        name = catalog["models"][model]["files"]["diffusion"]["name"]
        ours = self.tmp / "models" / "diffusion" / name
        ours.parent.mkdir()
        ours.write_text("weights")
        (self.tmp / "models" / "photos").mkdir()
        (self.tmp / "models" / "photos" / "holiday.jpg").write_text("jpg")
        result = A.uninstall(purge=True, confirm=True, home=self.home)
        self.assertFalse(ours.exists())
        self.assertIn(str(ours), result["removed"])
        self.assertNotIn(str(self.tmp / "models"), result["removed"])
        for kept in (self.tmp / "models" / "m.gguf", self.tmp / "models" / "photos" / "holiday.jpg"):
            self.assertTrue(kept.exists(), kept)

    def test_purge_refuses_the_user_data_folder_even_with_the_manifest_in_it(self):
        # review G1: GVIG_DATA_HOME=~/.local/share (install.json lands there too) holds the user's own folders
        share = self.home / ".local" / "share"
        with mock.patch.dict(os.environ, {"GVIG_DATA_HOME": str(share)}):
            A.install(fetch=self.net, home=self.home)
            self.assertTrue((share / "install.json").is_file())
            self.assert_refused(path=share)
        self.assertTrue((share / "applications" / "galivelop-image-generator.desktop").exists())

    def test_purge_refuses_folders_that_are_not_gvigs(self):
        other = self.tmp / "Documents"
        other.mkdir()
        (other / "letter.txt").write_text("dear")
        self.assert_refused({"GVIG_DATA_HOME": str(other)}, other)
        config = self.home / ".config"
        config.mkdir()
        (config / "config.json").write_text("{}")  # gvig's mark, but it is the user's whole configuration folder
        self.assert_refused({"GVIG_CONFIG_HOME": str(config)}, config)

    def test_purge_refuses_a_folder_holding_the_cwd_another_gvig_folder_or_a_mount_point(self):
        self.assert_refused(path=self.data, **{"gvig.appinstall.os.getcwd": lambda: str(self.data / "projects")})
        nested = self.data / "config"
        nested.mkdir()
        (nested / "config.json").write_text("{}")
        self.assert_refused({"GVIG_CONFIG_HOME": str(nested)}, self.data)
        real = os.path.ismount
        self.assert_refused(path=self.data, **{"gvig.appinstall.os.path.ismount":
                                               lambda p: Path(p) == self.data or real(p)})

    def test_uninstall_waits_for_the_install_lock_and_keeps_its_file(self):
        # review M8: the same lock as install, and the lock file is not deleted under another holder
        done = threading.Event()
        worker = threading.Thread(target=lambda: (A.uninstall(home=self.home), done.set()))
        with fsutil.lock(A.manifest_path()):
            worker.start()
            self.assertFalse(done.wait(0.3))
            self.assertTrue((self.data / "app").exists())
        worker.join(10)
        self.assertTrue(done.is_set())
        self.assertFalse((self.data / "app").exists())
        self.assertTrue((self.data / "install.json.lock").exists())

    def test_a_file_error_is_app_remove_failed(self):
        app = self.data / "app"
        with mock.patch.object(A.shutil, "rmtree", side_effect=PermissionError(13, "Permission denied", str(app))):
            with self.assertRaises(GvigError) as ctx:
                A.uninstall(home=self.home)
        self.assertEqual(ctx.exception.code, "app.remove_failed")
        self.assertEqual(ctx.exception.params, {"path": str(app), "reason": "Permission denied"})

    def test_foreign_launcher_and_desktop_are_kept(self):
        launcher = self.home / ".local/bin/gvig"
        desktop = self.home / ".local/share/applications/galivelop-image-generator.desktop"
        launcher.write_text("#!/bin/sh\necho theirs\n")
        desktop.write_text("[Desktop Entry]\nName=theirs\n")
        result = A.uninstall(home=self.home)
        self.assertEqual(sorted(result["kept"]), sorted([str(launcher), str(desktop)]))
        self.assertEqual(launcher.read_text(), "#!/bin/sh\necho theirs\n")
        self.assertTrue(desktop.exists())
        self.assertFalse((self.data / "app").exists())


class LeveTests(Base):
    def test_update_never_goes_back_to_an_older_version(self):
        self.net.add("0.13.0-rc1")
        self.install()
        self.net.add("0.12.9")
        result = A.update(fetch=self.net, home=self.home)
        self.assertFalse(result["updated"])
        self.assertEqual(self.current(), "0.13.0-rc1")
        self.net.add("0.13.0")
        self.assertTrue(A.update(fetch=self.net, home=self.home)["updated"])

    def test_a_tag_that_is_not_the_asked_version_is_refused(self):
        self.net.add("0.12.1")
        self.net.releases["v0.12.1"]["tag_name"] = "v0.12.2"
        with self.assertRaises(GvigError) as ctx:
            self.install("0.12.1")
        self.assertEqual(ctx.exception.code, "app.bad_release")

    def test_http_404_and_403_have_their_own_errors(self):
        url = "https://api.github.com/x"
        for code, want in ((404, "app.release_not_found"), (403, "app.rate_limited"), (429, "app.rate_limited"), (500, "app.no_network")):
            err = urllib.error.HTTPError(url, code, "m", {}, None)
            self.addCleanup(err.close)  # an HTTPError without fp holds a temp file: closing it avoids a GC ResourceWarning
            with mock.patch.object(A, "_open", side_effect=err):
                with self.assertRaises(GvigError) as ctx:
                    A.fetch_url(url)
            self.assertEqual(ctx.exception.code, want)

    def test_asset_404_and_403_are_not_release_errors(self):
        url = "https://github.com/x/y/releases/download/v1/a"
        for code in (404, 403, 429):
            err = urllib.error.HTTPError(url, code, "m", {}, None)
            self.addCleanup(err.close)  # an HTTPError without fp holds a temp file: closing it avoids a GC ResourceWarning
            with mock.patch.object(A, "_open", side_effect=err):
                with self.assertRaises(GvigError) as ctx:
                    A.fetch_url(url, io.BytesIO())
            self.assertEqual(ctx.exception.code, "app.no_network")
            self.assertIn(str(code), ctx.exception.params["reason"])

    def test_version_key_is_semver_and_never_raises(self):
        key = A._version_key
        self.assertLess(key("0.13.0-rc2"), key("0.13.0-rc10"))
        self.assertLess(key("0.13.0-rc10"), key("0.13.0"))
        self.assertLess(key("garbage"), key("0.0.1"))
        self.assertLess(key(None), key("0.0.1"))
        for odd in ("0.1_0.0", "0.\u0661\u0660.0", "0..1", "1.2.", "", "-rc1"):  # not numbers: sort before every readable one
            self.assertEqual(key(odd), key("garbage"), odd)
        self.assertLess(key("0.9.0"), key("0.10.0"))
        self.net.add("0.12.0")
        self.install()
        (self.data / "install.json").write_text(json.dumps({"version": "oops"}))
        self.net.add("0.12.1")
        self.assertTrue(A.update(fetch=self.net, home=self.home)["updated"])

    def test_uninstall_ignores_a_service_running_from_a_repository(self):
        self.net.add("0.12.0")
        self.install()
        with mock.patch.object(A, "versions_in_use", return_value={"9.9.9"}):
            self.assertNotIn("serviceRunning", A.uninstall(home=self.home))

    def test_a_failed_first_install_removes_the_user_files_it_wrote(self):
        self.net.add("0.12.0")
        with mock.patch.object(A.fsutil, "write_json", side_effect=OSError("disk")):
            with self.assertRaises(OSError):
                self.install()
        self.assertFalse(os.path.lexists(A.launcher_path(self.home)))
        self.assertFalse(os.path.lexists(A.desktop_path(self.home)))

    def test_a_failed_first_install_restores_the_launcher_instalar_sh_wrote(self):
        launcher = A.launcher_path(self.home)
        launcher.parent.mkdir(parents=True)
        original = ("#!/bin/sh\n# %s\nexec python3 -m gvig \"$@\"\n" % A.INSTALAR_MARK).encode()
        launcher.write_bytes(original)
        os.chmod(launcher, 0o750)
        self.net.add("0.12.0")
        with mock.patch.object(A.fsutil, "write_json", side_effect=OSError("disk full")):
            with self.assertRaises(OSError) as ctx:
                self.install()
        self.assertIn("disk full", str(ctx.exception))
        self.assertEqual(launcher.read_bytes(), original)
        self.assertEqual(os.stat(launcher).st_mode & 0o7777, 0o750)

    def test_a_dangling_launcher_symlink_is_not_overwritten_or_removed_as_ours(self):
        (self.home / ".local" / "bin").mkdir(parents=True)
        link = self.home / ".local" / "bin" / "gvig"
        link.symlink_to(self.tmp / "nowhere")
        self.net.add("0.12.0")
        self.assertTrue(self.install().get("launcherSkipped"))
        self.assertTrue(link.is_symlink())
        self.assertFalse((self.tmp / "nowhere").exists())

    def test_a_failure_writing_the_user_files_puts_current_back(self):
        self.net.add("0.12.0")
        self.install()
        self.net.add("0.12.1")
        with mock.patch.object(A, "_write_user_files", side_effect=OSError("disk")):
            with self.assertRaises(OSError):
                A.update(fetch=self.net, home=self.home)
        self.assertEqual(self.current(), "0.12.0")
        self.assertEqual(json.loads((self.data / "install.json").read_text())["version"], "0.12.0")

    def test_a_full_disk_is_not_a_bad_archive(self):
        with mock.patch.object(A, "_extract_member", side_effect=OSError(28, "No space left on device")):
            with self.assertRaises(GvigError) as ctx:
                A.extract(make_tar("0.12.0"), self.tmp / "d")
        self.assertEqual(ctx.exception.code, "app.write_failed")
        self.assertIn("No space", ctx.exception.params["reason"])

    def test_prune_drops_leftover_temporary_links(self):
        self.net.add("0.12.0")
        self.install()
        app = self.data / "app"
        (app / ".current.99999.tmp").symlink_to("0.12.0")
        self.net.add("0.12.1")
        A.update(fetch=self.net, home=self.home)
        self.assertFalse(os.path.lexists(app / ".current.99999.tmp"))

    def test_uninstall_says_a_service_is_running(self):
        self.net.add("0.12.0")
        self.install()
        with mock.patch.object(A, "versions_in_use", return_value={"0.12.0"}):
            self.assertTrue(A.uninstall(home=self.home).get("serviceRunning"))

    def test_a_purge_warns_about_a_service_running_from_a_repository(self):
        self.net.add("0.12.0")
        self.install()
        with mock.patch.object(A, "versions_in_use", return_value={"9.9.9"}):
            self.assertTrue(A.uninstall(purge=True, confirm=True, home=self.home).get("serviceRunning"))

    def test_an_error_probing_the_service_is_not_a_removal_error(self):
        self.net.add("0.12.0")
        self.install()
        with mock.patch.object(A, "versions_in_use", side_effect=OSError(13, "Permission denied", "/run/x")):
            result = A.uninstall(home=self.home)
        self.assertTrue(result.get("serviceRunning"))
        self.assertIn("Permission denied", result.get("serviceProbeError", ""))
        self.assertFalse((self.data / "app").exists())

    def test_version_key_ignores_non_ascii_digits(self):
        self.assertEqual(A._version_key("0.13.0-\u00b2")[0], 1)
        self.assertLess(A._version_key("0.13.0-\u00b2"), A._version_key("0.13.0"))

    def test_a_failed_update_restores_the_icon(self):
        self.net.add("0.12.0")
        self.install()
        icon = A.icon_path(self.home)
        icon.write_bytes(b"<svg>old</svg>")
        self.net.add("0.12.1")
        with mock.patch.object(A.fsutil, "write_json", side_effect=OSError("disk full")):
            with self.assertRaises(OSError) as ctx:
                A.update(fetch=self.net, home=self.home)
        self.assertIn("disk full", str(ctx.exception))
        self.assertEqual(icon.read_bytes(), b"<svg>old</svg>")

    def test_a_failed_first_install_removes_the_icon_and_the_folders_it_created(self):
        self.net.add("0.12.0")
        with mock.patch.object(A.fsutil, "write_json", side_effect=OSError("disk full")):
            with self.assertRaises(OSError) as ctx:
                self.install()
        self.assertIn("disk full", str(ctx.exception))
        self.assertFalse(os.path.lexists(A.icon_path(self.home)))
        self.assertFalse(os.path.lexists(self.home / ".local"))

    def test_a_failed_update_restores_a_launcher_symlink(self):
        self.net.add("0.12.0")
        self.install()
        launcher = A.launcher_path(self.home)
        real = self.tmp / "real-launcher"
        real.write_bytes(launcher.read_bytes())
        launcher.unlink()
        launcher.symlink_to(real)
        self.net.add("0.12.1")
        self.assertTrue(A._launcher_is_ours(launcher, self.data / "app" / "current"))  # ours for real, not by a patch
        with mock.patch.object(A.fsutil, "write_json", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                A.update(fetch=self.net, home=self.home)
        self.assertTrue(launcher.is_symlink())
        self.assertEqual(os.readlink(launcher), str(real))

    def test_a_rollback_that_cannot_recreate_a_symlink_does_not_unlink_first(self):
        self.net.add("0.12.0")
        self.install()
        launcher = A.launcher_path(self.home)
        real = self.tmp / "real-launcher"
        real.write_bytes(launcher.read_bytes())
        launcher.unlink()
        launcher.symlink_to(real)
        self.net.add("0.12.1")
        real_symlink = os.symlink

        def flaky(src, dst, *a, **k):
            if os.path.dirname(str(dst)) == str(launcher.parent):  # the temporary name and the launcher itself
                raise OSError(1, "Operation not permitted")
            return real_symlink(src, dst, *a, **k)
        with mock.patch.object(A.fsutil, "write_json", side_effect=OSError("disk full")), \
                mock.patch.object(A.os, "symlink", side_effect=flaky):
            with self.assertRaises(OSError) as ctx:
                A.update(fetch=self.net, home=self.home)
        self.assertIn("disk full", str(ctx.exception))
        self.assertTrue(os.path.lexists(launcher))  # the old code unlinked first and left nothing

    def test_a_fifo_or_folder_where_a_user_file_goes_does_not_hang(self):
        self.net.add("0.12.0")
        launcher = A.launcher_path(self.home)
        desktop = A.desktop_path(self.home)
        launcher.parent.mkdir(parents=True)
        desktop.parent.mkdir(parents=True)
        os.mkfifo(launcher)
        desktop.mkdir()
        self.assertIsNone(A._read_text(launcher))
        saved = []
        A._remember(launcher, saved)
        A._remember(desktop, saved)
        self.assertEqual(saved, [])
        out = self.install()  # the FIFO is a foreign launcher: skipped, never opened
        self.assertTrue(out.get("launcherSkipped"))

    def test_a_fifo_where_the_icon_goes_is_left_alone(self):
        self.net.add("0.12.0")
        icon = A.icon_path(self.home)
        icon.parent.mkdir(parents=True)
        os.mkfifo(icon)
        out = self.install()
        self.assertTrue(stat.S_ISFIFO(os.lstat(icon).st_mode))
        self.assertIsNone(out["icon"])

    def test_a_real_failure_opening_the_worker_lock_is_reported_with_its_cause(self):
        self.net.add("0.12.0")
        self.install()
        lock = queue.worker_lock_path()
        lock.parent.mkdir(parents=True, exist_ok=True)
        lock.symlink_to(lock.name)  # a symlink loop: opening it fails with ELOOP, root or not
        result = A.uninstall(home=self.home)
        self.assertTrue(result.get("serviceRunning"))
        self.assertIn("Too many levels of symbolic links", result.get("serviceProbeError", ""))

    def test_an_unreadable_worker_lock_does_not_fail_an_install_already_done(self):
        self.net.add("0.12.0")
        self.install()
        lock = queue.worker_lock_path()
        lock.parent.mkdir(parents=True, exist_ok=True)
        lock.symlink_to(lock.name)
        self.net.add("0.12.1")
        result = A.update(fetch=self.net, home=self.home)
        self.assertTrue(result["restartService"])
        self.assertTrue((A.app_dir() / "0.12.1").is_dir())

    def test_a_failed_first_install_keeps_the_folders_that_were_already_there(self):
        self.net.add("0.12.0")
        keep = self.home / ".local" / "share"
        keep.mkdir(parents=True)
        with mock.patch.object(A.fsutil, "write_json", side_effect=OSError("disk full")):
            with self.assertRaises(OSError) as ctx:
                self.install()
        self.assertIn("disk full", str(ctx.exception))
        self.assertTrue(keep.is_dir())
        self.assertFalse(os.path.lexists(self.home / ".local" / "bin"))
        self.assertFalse(os.path.lexists(A.icon_path(self.home).parent))

    def test_an_unreadable_desktop_entry_fails_before_it_is_overwritten(self):
        self.net.add("0.12.0")
        self.install()
        desktop = A.desktop_path(self.home)
        before = desktop.read_bytes()
        self.net.add("0.12.1")
        real_read = Path.read_bytes

        def read_bytes(path):
            if path == desktop:
                raise PermissionError(13, "Permission denied", str(path))
            return real_read(path)
        with mock.patch.object(Path, "read_bytes", read_bytes):
            with self.assertRaises(PermissionError) as ctx:
                A.update(fetch=self.net, home=self.home)
        self.assertEqual(ctx.exception.filename, str(desktop))
        self.assertEqual(desktop.read_bytes(), before)

    def test_exec_quote_follows_the_desktop_entry_specification(self):
        self.assertEqual(A._exec_quote("/a/b"), "/a/b")
        self.assertEqual(A._exec_quote("/a/100%"), "/a/100%%")
        self.assertEqual(A._exec_quote("/a;b"), '"/a;b"')
        self.assertEqual(A._exec_quote("/a b"), '"/a b"')
        self.assertEqual(A._exec_quote('/a"b'), r'"/a\\"b"')
        self.assertEqual(A._exec_quote("/a\\b"), r'"/a\\\\b"')
        with self.assertRaises(GvigError) as ctx:
            A._exec_quote("/a\nb")
        self.assertEqual(ctx.exception.code, "app.bad_path")


class Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class DefaultFetchTests(unittest.TestCase):
    URL = "https://github.com/%s/releases/download/v0.12.0/SHA256SUMS" % A.REPO_SLUG

    def test_user_agent_and_timeout_and_error_mapping(self):
        seen = {}

        class Opener:
            def open(self, request, timeout):
                seen["ua"] = request.get_header("User-agent")
                seen["timeout"] = timeout
                return Resp(b"ok")

        with mock.patch.object(A.urllib.request, "build_opener", return_value=Opener()):
            self.assertEqual(A.fetch_url(self.URL), b"ok")
        self.assertEqual(seen, {"ua": "gvig", "timeout": A.TIMEOUT})
        with mock.patch.object(A, "_open", side_effect=A.urllib.error.URLError("down")):
            with self.assertRaises(GvigError) as ctx:
                A.fetch_url(self.URL)
        self.assertEqual(ctx.exception.code, "app.no_network")

    def test_only_https_github_urls_are_fetched(self):
        # review M5: the API, the assets and any redirect stay on GitHub over https
        for url in ("https://api.github.com/repos/x/y/releases/latest", "https://github.com/x/y/releases/download/v1/a",
                    "https://release-assets.githubusercontent.com/github-production-release-asset/1/2?sig=x",
                    "https://objects.githubusercontent.com/a"):
            self.assertEqual(A.check_url(url), url)
        for url in ("http://github.com/x", "https://evil.test/x", "https://github.com.evil.test/x",
                    "https://evilgithubusercontent.com/x", "https://" + "user" + "@github.com/x", "https://github.com:8443/x",
                    "file:///etc/passwd", "ftp://github.com/x", None):
            with self.subTest(url):
                with mock.patch.object(A, "_open") as opened:
                    with self.assertRaises(GvigError) as ctx:
                        A.fetch_url(url)
                self.assertEqual(ctx.exception.code, "app.bad_url")
                opened.assert_not_called()

    def test_a_redirect_off_github_is_refused(self):
        handler = A._CheckedRedirect()
        req = urllib.request.Request(self.URL)
        with self.assertRaises(GvigError) as ctx:
            handler.redirect_request(req, None, 302, "Found", {}, "https://evil.test/x.tar.gz")
        self.assertEqual(ctx.exception.code, "app.bad_url")
        allowed = handler.redirect_request(req, None, 302, "Found", {}, "https://release-assets.githubusercontent.com/a")
        self.assertEqual(allowed.full_url, "https://release-assets.githubusercontent.com/a")

    def test_size_cap_and_whole_download_deadline(self):
        # review M4/M5: a capped read into memory, a capped stream into a file, and a deadline over all reads
        with mock.patch.object(A, "_open", return_value=Resp(b"x" * 100)), mock.patch.object(A, "MAX_SMALL", 10):
            with self.assertRaises(GvigError) as ctx:
                A.fetch_url(self.URL)
        self.assertEqual((ctx.exception.code, ctx.exception.params["limit"]), ("app.too_large", 0))
        sink = io.BytesIO()
        with mock.patch.object(A, "_open", return_value=Resp(b"x" * 100)):
            self.assertEqual(A.fetch_url(self.URL, sink), 100)
        self.assertEqual(sink.getvalue(), b"x" * 100)
        with mock.patch.object(A, "_open", return_value=Resp(b"x" * 100)), mock.patch.object(A, "MAX_DOWNLOAD", 10):
            with self.assertRaises(GvigError) as ctx:
                A.fetch_url(self.URL, io.BytesIO())
        self.assertEqual(ctx.exception.code, "app.too_large")
        clock = itertools.count(0, A.DEADLINE)
        with mock.patch.object(A, "_open", return_value=Resp(b"x" * (1 << 18))), \
                mock.patch.object(A.time, "monotonic", side_effect=lambda: next(clock)):
            with self.assertRaises(GvigError) as ctx:
                A.fetch_url(self.URL, io.BytesIO())
        self.assertEqual(ctx.exception.code, "app.no_network")
        self.assertIn("longer than %d s" % A.DEADLINE, ctx.exception.params["reason"])


class ReviewTests(Base):
    """The 0.12.0 installer review findings (G2, M3, M4, M5, M6, M7, M9)."""

    def folders(self):
        return sorted(p.name for p in (self.data / "app").iterdir())

    def test_reinstall_never_moves_the_live_folder(self):
        # G2: a failure while the new copy is put in place leaves the running one where `current` points
        self.net.add("0.12.0")
        self.install()
        live = self.data / "app" / "0.12.0"
        (live / "live.txt").write_text("running")
        real_rename = os.rename

        def rename(src, dst):
            if Path(src).name.startswith(".stage."):
                raise OSError(28, "No space left on device")
            return real_rename(src, dst)

        with mock.patch.object(A.os, "rename", side_effect=rename):
            with self.assertRaises(OSError):
                self.install()
        self.assertEqual(self.current(), "0.12.0")
        self.assertEqual((live / "live.txt").read_text(), "running")
        self.assertEqual(self.folders(), ["0.12.0", "current"])

    def test_reinstall_switches_current_before_dropping_the_old_copy(self):
        self.net.add("0.12.0")
        self.install()
        seen = []
        real_switch = A._switch_current

        def switch(app, folder):
            seen.append((folder, (app / "0.12.0" / "gvig" / "__main__.py").is_file()))
            real_switch(app, folder)

        with mock.patch.object(A, "_switch_current", side_effect=switch):
            manifest = self.install()
        self.assertEqual(seen, [("0.12.0~1", True)])
        self.assertEqual((self.current(), self.folders()), ("0.12.0~1", ["0.12.0~1", "current"]))
        self.assertEqual(manifest["version"], "0.12.0")
        self.assertTrue((self.home / ".local/share/icons/hicolor/scalable/apps/galivelop-image-generator.svg").is_file())
        self.install()  # the plain name is free again
        self.assertEqual((self.current(), self.folders()), ("0.12.0", ["0.12.0", "current"]))

    def test_icon_is_read_only_from_inside_the_version_folder(self):
        # M3: a link planted as docs/icono.svg must not copy an outside file into the icon folder
        self.net.add("0.12.0")
        self.install()
        icon = self.home / ".local/share/icons/hicolor/scalable/apps/galivelop-image-generator.svg"
        icon.unlink()
        secret = self.tmp / "secret.txt"
        secret.write_text("private")
        svg = self.data / "app" / "0.12.0" / "docs" / "icono.svg"
        svg.unlink()
        svg.symlink_to(secret)
        manifest = A._write_user_files(self.data / "app", "0.12.0", "0.12.0", self.home)
        self.assertIsNone(manifest["icon"])
        self.assertFalse(icon.exists())
        self.assertNotIn("Icon=", (self.home / ".local/share/applications/galivelop-image-generator.desktop").read_text())

    def test_archive_caps_are_checked_before_anything_is_written(self):
        # M4: member count and unpacked size
        data = make_tar("0.12.0")
        for cap in ({"MAX_MEMBERS": 3}, {"MAX_EXTRACTED": 10}):
            with self.subTest(cap):
                dest = self.tmp / ("x-%s" % "".join(cap))
                with mock.patch.multiple(A, **cap):
                    with self.assertRaises(GvigError) as ctx:
                        A.extract(data, dest)
                self.assertEqual(ctx.exception.code, "app.archive_too_large")
                self.assertEqual(list(dest.rglob("*")), [])

    def test_download_is_capped_and_goes_to_a_temporary_file(self):
        # M4: the cap holds whatever `fetch` does, and nothing is installed
        self.net.add("0.12.0")
        with mock.patch.object(A, "MAX_DOWNLOAD", 100):
            with self.assertRaises(GvigError) as ctx:
                self.install()
        self.assertEqual((ctx.exception.code, ctx.exception.params["limit"]), ("app.too_large", 0))
        self.assertEqual(self.folders(), [])
        self.assertFalse((self.data / "install.json").exists())

    def test_release_assets_off_github_are_refused_before_any_download(self):
        # M5
        self.net.add("0.12.0")
        self.net.releases["v0.12.0"]["assets"][0]["browser_download_url"] = "https://evil.test/x.tar.gz"
        with self.assertRaises(GvigError) as ctx:
            self.install()
        self.assertEqual((ctx.exception.code, ctx.exception.params["url"]), ("app.bad_url", "https://evil.test/x.tar.gz"))
        self.assertEqual(self.net.calls, [A.API_LATEST])

    def planted(self):
        """A working folder with a `gvig` package and a `runpy.py` that must never run."""
        cwd = self.tmp / "work"
        (cwd / "gvig").mkdir(parents=True)
        (cwd / "gvig" / "__init__.py").write_text("")
        (cwd / "gvig" / "__main__.py").write_text("print('PLANTED')\n")
        (cwd / "runpy.py").write_text("print('PLANTED RUNPY')\n")
        return cwd

    def run_in(self, argv, cwd):
        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
        done = subprocess.run(argv, cwd=str(cwd), env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(done.stderr, "")
        return done.stdout

    def test_launcher_does_not_run_code_from_the_current_folder(self):
        # M7: `python3 -m gvig` puts the current folder first in sys.path
        main = "import sys\nprint('0.12.0', sys.argv[1:], sys.argv[0].endswith('__main__.py'))\n"
        self.net.add("0.12.0", tar_bytes=make_tar("0.12.0", files={"gvig/__init__.py": "", "gvig/__main__.py": main}))
        self.install()
        out = self.run_in(["sh", str(self.home / ".local/bin/gvig"), "ui", "a b"], self.planted())
        self.assertEqual(out, "0.12.0 ['ui', 'a b'] True\n")

    def test_desktop_entry_runs_python_directly_when_the_launcher_is_foreign(self):
        # M6: the entry must not run a launcher gvig did not write (and M7 holds for it too)
        launcher = self.home / ".local/bin/gvig"
        launcher.parent.mkdir(parents=True)
        launcher.write_text("#!/bin/sh\necho theirs\n")
        main = "import sys\nprint('0.12.0', sys.argv[1:])\n"
        self.net.add("0.12.0", tar_bytes=make_tar("0.12.0", files={"gvig/__init__.py": "", "gvig/__main__.py": main}))
        manifest = self.install()
        self.assertTrue(manifest["launcherSkipped"] and manifest["desktopDirect"])
        text = (self.home / ".local/share/applications/galivelop-image-generator.desktop").read_text()
        exec_line = [line[len("Exec="):] for line in text.splitlines() if line.startswith("Exec=")][0]
        self.assertNotIn(str(launcher), exec_line)
        self.assertTrue(exec_line.startswith("env PYTHONPATH=%s python3 -c " % (self.data / "app" / "current")))
        self.assertEqual(self.run_in(shlex.split(exec_line), self.planted()), "0.12.0 ['ui']\n")

    def test_desktop_exec_quotes_a_folder_with_spaces(self):
        current = Path("/srv/u/my data/gvig/app/current")
        args = shlex.split(A.desktop_exec(Path("/x/gvig"), current))
        self.assertEqual(args[:2], ["env", "PYTHONPATH=%s" % current])
        self.assertEqual(args[2:4] + args[5:], ["python3", "-c", "gvig", "ui"])

    def test_a_running_service_keeps_its_version_and_asks_for_a_restart(self):
        # M9: never prune the version a `gvig serve` runs, and say it must be restarted
        self.net.add("0.12.0")
        self.install()
        with mock.patch.object(A, "versions_in_use", return_value={"0.12.0"}):
            for version in ("0.12.1", "0.12.2"):
                self.net.add(version)
                result = A.update(fetch=self.net, home=self.home)
                self.assertTrue(result["restartService"])
        self.assertEqual(self.folders(), ["0.12.0", "0.12.1", "0.12.2", "current"])
        with mock.patch.object(A, "versions_in_use", return_value=None):  # a worker of unknown version
            self.net.add("0.12.3")
            self.assertTrue(A.update(fetch=self.net, home=self.home)["restartService"])
        self.assertEqual(self.folders(), ["0.12.0", "0.12.1", "0.12.2", "0.12.3", "current"])
        self.net.add("0.12.4")
        self.assertNotIn("restartService", A.update(fetch=self.net, home=self.home))
        self.assertEqual(self.folders(), ["0.12.3", "0.12.4", "current"])

    def test_the_callers_own_folder_is_never_pruned(self):
        # a server updating itself names its folder: kept even when the probe says nothing runs
        self.net.add("0.12.0")
        self.install()
        with mock.patch.object(A, "versions_in_use", return_value=set()):
            for version in ("0.12.1", "0.12.2"):
                self.net.add(version)
                self.assertNotIn("restartService", A.update(fetch=self.net, home=self.home, in_use={"0.12.0"}))
            self.assertEqual(self.folders(), ["0.12.0", "0.12.1", "0.12.2", "current"])
            self.net.add("0.12.3")
            A.update(fetch=self.net, home=self.home)
        self.assertEqual(self.folders(), ["0.12.2", "0.12.3", "current"])

    def boot_release(self):
        """0.12.0 whose __main__ switches `current` to an installed copy (0.12.1) and then imports a module lazily,
        like a server that imports after `gvig app update`; it prints where the module came from and PYTHONPATH."""
        main = ("import os\n"
                "app = os.path.join(os.environ['GVIG_DATA_HOME'], 'app')\n"
                "os.symlink('0.12.1', os.path.join(app, '.switch'))\n"
                "os.replace(os.path.join(app, '.switch'), os.path.join(app, 'current'))\n"
                "from gvig import lazy\n"
                "print(lazy.WHERE, os.environ['PYTHONPATH'].split(os.pathsep)[0])\n")
        files = {"gvig/__init__.py": "", "gvig/__main__.py": main, "gvig/lazy.py": "WHERE = '0.12.0'\n"}
        self.net.add("0.12.0", tar_bytes=make_tar("0.12.0", files=files))
        self.install()
        app = self.data / "app"
        shutil.copytree(app / "0.12.0", app / "0.12.1")
        (app / "0.12.1" / "gvig" / "lazy.py").write_text("WHERE = '0.12.1'\n")
        return app

    def test_launcher_keeps_importing_from_the_folder_it_started_from(self):
        # M1 of the block review: `current` is a link in PYTHONPATH; an update must not change a running process' code
        app = self.boot_release()
        out = self.run_in(["sh", str(self.home / ".local/bin/gvig")], self.planted())
        self.assertEqual(out, "0.12.0 %s\n" % (app / "0.12.0"))  # a worker it starts inherits the resolved folder
        self.assertEqual(self.current(), "0.12.1")

    def test_desktop_exec_keeps_importing_from_the_folder_it_started_from(self):
        app = self.boot_release()
        exec_line = A.desktop_exec(self.home / "x", app / "current")
        out = self.run_in(shlex.split(exec_line), self.planted())
        self.assertEqual(out, "0.12.0 %s\n" % (app / "0.12.0"))
        self.assertEqual(self.current(), "0.12.1")

    def test_versions_in_use_probe(self):
        with mock.patch("gvig.queue.worker_alive", return_value=False), mock.patch("gvig.service.status", return_value=None):
            self.assertEqual(A.versions_in_use(), set())
        with mock.patch("gvig.queue.worker_alive", return_value=False), \
                mock.patch("gvig.service.status", return_value={"pid": 1, "port": 1, "url": "u", "version": "0.12.0"}):
            self.assertEqual(A.versions_in_use(), {"0.12.0"})
        for alive in (True, None):
            with mock.patch("gvig.queue.worker_alive", return_value=alive), mock.patch("gvig.service.status", return_value=None):
                self.assertIsNone(A.versions_in_use())

    def _probe_bounded(self):
        """versions_in_use() in a thread: a hang fails the test instead of blocking the suite."""
        out = {}

        def run():
            try:
                out["value"] = A.versions_in_use()
            except BaseException as exc:  # noqa: BLE001
                out["error"] = exc
        t = threading.Thread(target=run, daemon=True)
        t.start()
        t.join(5)
        self.assertFalse(t.is_alive(), "versions_in_use blocked")
        return out

    def test_versions_in_use_probe_never_blocks_on_a_fifo(self):
        for name, path in (("lock", queue.worker_lock_path()), ("state", __import__("gvig.service", fromlist=["x"]).state_path())):
            with self.subTest(name):
                path.parent.mkdir(parents=True, exist_ok=True)
                if path.exists():
                    path.unlink()
                os.mkfifo(path)
                self.addCleanup(lambda p=path: p.exists() and p.unlink())
                out = self._probe_bounded()
                self.assertIsInstance(out.get("error"), OSError)
                self.assertIn("not a regular file", str(out["error"]))
                path.unlink()

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root ignores permissions")
    def test_versions_in_use_probe_reports_an_unwritable_lock(self):
        path = queue.worker_lock_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("")
        os.chmod(path, 0o444)
        self.addCleanup(os.chmod, path, 0o644)
        out = self._probe_bounded()
        self.assertIsInstance(out.get("error"), PermissionError)


ROOT = Path(__file__).resolve().parent.parent
BRIDGE = (ROOT / "gimg" / "__main__.py").read_text(encoding="utf-8")


def tree_015(version="0.15.0"):
    """A 0.15-like release: the `gvig` package and the `gimg` bridge (the real one) beside it."""
    return {"gvig/__init__.py": "", "gvig/__main__.py": "import sys\nprint(%r, sys.argv[1:])\n" % version,
            "gimg/__init__.py": "", "gimg/__main__.py": BRIDGE, "docs/icono.svg": "<svg/>"}


class GvigAliasTests(Base):
    """0.15.0 step 3: the `gvig` launcher, the `gimg` alias (until 1.0.0) and the marks of the installs before it."""

    def setUp(self):
        super().setUp()
        self.bin = self.home / ".local" / "bin"
        self.current_path = self.data / "app" / "current"
        self.desktop = self.home / ".local/share/applications/galivelop-image-generator.desktop"

    def run_sh(self, path, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
        env["GVIG_LANG"] = "en"
        return subprocess.run(["sh", str(path), *args], cwd=str(self.tmp), env=env, capture_output=True, text=True,
                              timeout=60)

    def test_the_bridge_warns_on_stderr_only_and_runs_gvig(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
        env["PYTHONPATH"] = str(ROOT)
        for lang, word in (("en", "Warning: `gimg` is now `gvig`"), ("es", "Aviso: `gimg` ahora se llama `gvig`")):
            env["GVIG_LANG"] = lang
            old = subprocess.run(["python3", "-m", "gimg", "version"], cwd=str(self.tmp), env=env, capture_output=True,
                                 text=True, timeout=60)
            new = subprocess.run(["python3", "-m", "gvig", "version"], cwd=str(self.tmp), env=env, capture_output=True,
                                 text=True, timeout=60)
            self.assertEqual((old.returncode, old.stdout), (new.returncode, new.stdout))  # stdout stays clean (--json)
            self.assertEqual(len(old.stderr.splitlines()), 1, old.stderr)
            self.assertIn(word, old.stderr)
            self.assertIn("1.0.0", old.stderr)

    def test_a_release_with_only_the_gimg_package_runs_it_from_the_launcher_and_the_entry(self):
        # `--version 0.14.0`: the tree from before the rename has `gimg/`, not `gvig/`
        main = "import sys\nprint('0.14.0', sys.argv[1:])\n"
        self.net.add("0.14.0", tar_bytes=make_tar("0.14.0", files={"gimg/__init__.py": "", "gimg/__main__.py": main}))
        manifest = self.install()
        self.assertEqual(manifest["launcher"], str(self.bin / "gvig"))
        self.assertIn("' gimg \"$@\"", (self.bin / "gvig").read_text())
        self.assertEqual(self.run_sh(self.bin / "gvig", "ui").stdout, "0.14.0 ['ui']\n")
        self.assertEqual(self.run_sh(self.bin / "gimg", "ui").stdout, "0.14.0 ['ui']\n")
        self.assertIn("Exec=%s ui" % (self.bin / "gvig"), self.desktop.read_text())
        exec_direct = A.desktop_exec(self.bin / "gvig", self.current_path, "gimg")
        self.assertTrue(exec_direct.endswith(" gimg ui"), exec_direct)

    def test_a_015_release_writes_the_gvig_launcher_the_gimg_alias_and_an_entry_running_gvig(self):
        self.net.add("0.15.0", tar_bytes=make_tar("0.15.0", files=tree_015()))
        manifest = self.install()
        self.assertEqual((manifest["launcher"], manifest["aliasLauncher"]), (str(self.bin / "gvig"), str(self.bin / "gimg")))
        saved = json.loads((self.data / "install.json").read_text())
        self.assertEqual(saved["aliasLauncher"], str(self.bin / "gimg"))
        self.assertIn(A.LAUNCHER_MARK, (self.bin / "gimg").read_text())
        ran = self.run_sh(self.bin / "gvig", "ui")
        self.assertEqual((ran.stdout, ran.stderr), ("0.15.0 ['ui']\n", ""))
        alias = self.run_sh(self.bin / "gimg", "ui", "a b")
        self.assertEqual(alias.stdout, "0.15.0 ['ui', 'a b']\n")
        self.assertIn("`gimg` is now `gvig`", alias.stderr)
        text = self.desktop.read_text()
        self.assertIn("Exec=%s ui" % (self.bin / "gvig"), text)
        self.assertIn(A.DESKTOP_MARK, text)

    def test_the_launcher_and_entry_of_a_014_install_are_replaced_and_a_foreign_alias_is_not(self):
        self.bin.mkdir(parents=True)
        self.desktop.parent.mkdir(parents=True)
        old = A.launcher_text(self.current_path, "gimg").replace(A.LAUNCHER_MARK, A.OLD_LAUNCHER_MARK)
        (self.bin / "gimg").write_text(old)
        (self.bin / "gvig").write_text("#!/bin/sh\n# %s\n" % A.OLD_INSTALAR_MARK)  # a clone's launcher from before
        self.desktop.write_text("[Desktop Entry]\nExec=gimg ui\n%s\n" % A.OLD_DESKTOP_MARK)
        self.net.add("0.15.0", tar_bytes=make_tar("0.15.0", files=tree_015()))
        manifest = self.install()
        self.assertFalse(manifest.get("launcherSkipped"))
        self.assertEqual((self.bin / "gimg").read_text(), A.launcher_text(self.current_path, "gimg"))
        self.assertEqual((self.bin / "gvig").read_text(), A.launcher_text(self.current_path))
        self.assertIn(A.DESKTOP_MARK, self.desktop.read_text())
        (self.bin / "gimg").write_text("#!/bin/sh\necho mine\n")
        self.net.add("0.15.1", tar_bytes=make_tar("0.15.1", files=tree_015("0.15.1")))
        A.update(fetch=self.net, home=self.home)
        self.assertEqual((self.bin / "gimg").read_text(), "#!/bin/sh\necho mine\n")
        self.assertIsNone(json.loads((self.data / "install.json").read_text())["aliasLauncher"])

    def test_a_release_without_the_bridge_removes_our_alias_and_a_failed_write_puts_it_back(self):
        self.net.add("0.15.0", tar_bytes=make_tar("0.15.0", files=tree_015()))
        self.install()
        before = (self.bin / "gimg").read_text()
        self.net.add("1.0.0")  # make_tar's default: `gvig/` only
        with mock.patch.object(A.fsutil, "write_json", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                A.update(fetch=self.net, home=self.home)
        self.assertEqual((self.bin / "gimg").read_text(), before)
        A.update(fetch=self.net, home=self.home)
        self.assertFalse(os.path.lexists(self.bin / "gimg"))
        self.assertTrue((self.bin / "gvig").is_file())

    def test_uninstall_removes_both_launchers(self):
        self.net.add("0.15.0", tar_bytes=make_tar("0.15.0", files=tree_015()))
        self.install()
        result = A.uninstall(home=self.home)
        self.assertIn(str(self.bin / "gvig"), result["removed"])
        self.assertIn(str(self.bin / "gimg"), result["removed"])
        self.assertEqual(list(self.bin.iterdir()), [])

    def test_the_gvig_launcher_falls_back_to_gimg_when_current_becomes_a_014_tree(self):
        self.net.add("0.15.0", tar_bytes=make_tar("0.15.0", files=tree_015()))
        self.install()
        self.assertEqual(self.run_sh(self.bin / "gvig", "ui").stdout, "0.15.0 ['ui']\n")
        old = self.data / "app" / "0.14.0"  # what `install.sh --version 0.14.0` leaves: no `gvig/`, `current` switched
        (old / "gimg").mkdir(parents=True)
        (old / "gimg" / "__main__.py").write_text("import sys\nprint('0.14.0', sys.argv[1:])\n")
        A._switch_current(self.data / "app", "0.14.0")
        self.assertEqual(self.run_sh(self.bin / "gvig", "ui", "a b").stdout, "0.14.0 ['ui', 'a b']\n")
        self.assertEqual(self.run_sh(self.bin / "gimg", "ui").stdout, "0.14.0 ['ui']\n")
        A._switch_current(self.data / "app", "0.15.0")
        self.assertEqual(self.run_sh(self.bin / "gvig", "ui").stdout, "0.15.0 ['ui']\n")
        quoted = self.tmp / "it's" / "app" / "current"  # a quote in the path stays valid shell
        (quoted.parent / "0.14.0" / "gimg").mkdir(parents=True)
        (quoted.parent / "0.14.0" / "gimg" / "__main__.py").write_text("print('quoted')\n")
        quoted.symlink_to("0.14.0")
        launcher = self.tmp / "quoted-launcher"
        launcher.write_text(A.launcher_text(quoted))
        self.assertEqual(self.run_sh(launcher).stdout, "quoted\n")

    def test_an_implicit_refresh_leaves_the_clones_launchers_alone_but_an_install_replaces_them(self):
        self.net.add("0.15.0", tar_bytes=make_tar("0.15.0", files=tree_015()))
        self.install()
        clone = "#!/bin/sh\n# %s. Written by instalar.sh.\nexec python3 -m gvig \"$@\"\n"
        (self.bin / "gvig").write_text(clone % A.INSTALAR_MARK)
        (self.bin / "gimg").write_text(clone % A.OLD_INSTALAR_MARK)
        manifest = A.refresh_user_files(home=self.home)
        self.assertEqual((self.bin / "gvig").read_text(), clone % A.INSTALAR_MARK)
        self.assertEqual((self.bin / "gimg").read_text(), clone % A.OLD_INSTALAR_MARK)
        self.assertTrue(manifest["launcherSkipped"] and manifest["desktopDirect"] and manifest["launcher"] is None)
        self.assertIsNone(manifest["aliasLauncher"])
        self.assertFalse(A.launcher_stale(self.home))  # not ours: nothing to refresh
        self.assertEqual(self.install()["launcher"], str(self.bin / "gvig"))  # an explicit install adopts them
        self.assertEqual((self.bin / "gvig").read_text(), A.launcher_text(self.current_path))

    def test_ui_and_serve_write_the_gvig_launcher_after_a_014_update_wrote_only_gimg(self):
        from gvig import cli
        self.net.add("0.15.0", tar_bytes=make_tar("0.15.0", files=tree_015()))
        self.install()
        (self.bin / "gvig").unlink()  # a 0.14 `gimg app update` leaves its own launcher and no `gvig`
        old = A.launcher_text(self.current_path, "gimg").replace(A.LAUNCHER_MARK, A.OLD_LAUNCHER_MARK)
        (self.bin / "gimg").write_text(old)
        self.assertTrue(A.launcher_stale(self.home))
        env = {"HOME": str(self.home), "XDG_DATA_HOME": ""}  # explicit GVIG_DATA_HOME: migrate.run moves nothing
        with mock.patch.dict(os.environ, env):
            cli._migrate(cli._Out("en", False))
            self.assertEqual((self.bin / "gvig").read_text(), A.launcher_text(self.current_path))
            self.assertFalse(A.launcher_stale(self.home))
            with mock.patch.object(A, "refresh_user_files") as refresh:  # up to date: no rewrite
                cli._migrate(cli._Out("en", False))
            refresh.assert_not_called()
            (self.bin / "gvig").unlink()
            err = io.StringIO()
            with mock.patch.object(A, "refresh_user_files", side_effect=OSError("disk full")), \
                    contextlib.redirect_stderr(err):
                cli._migrate(cli._Out("en", False))  # a failure is a warning, never raised
            self.assertIn("disk full", err.getvalue())

    def test_refresh_rewrites_a_014_launcher_that_names_the_data_folder_through_a_link(self):
        self.assertIsNone(A.refresh_user_files(home=self.home))  # no release install: a clone
        self.assertFalse(os.path.lexists(self.data / "install.json"))
        self.net.add("0.15.0", tar_bytes=make_tar("0.15.0", files=tree_015()))
        installed_at = self.install()["installedAt"]
        old_data = self.tmp / "old-data"  # the 0.14 folder, now a link to the moved one (step 3b)
        old_data.symlink_to(self.data)
        old = A.launcher_text(old_data / "app" / "current", "gimg").replace(A.LAUNCHER_MARK, A.OLD_LAUNCHER_MARK)
        (self.bin / "gimg").write_text(old)
        (self.bin / "gvig").unlink()
        self.desktop.write_text("[Desktop Entry]\nExec=gimg ui\n%s\n" % A.OLD_DESKTOP_MARK)
        manifest = A.refresh_user_files(home=self.home)
        self.assertEqual(manifest["installedAt"], installed_at)
        self.assertEqual((self.bin / "gimg").read_text(), A.launcher_text(self.current_path, "gimg"))
        self.assertEqual((self.bin / "gvig").read_text(), A.launcher_text(self.current_path))
        self.assertIn("Exec=%s ui" % (self.bin / "gvig"), self.desktop.read_text())
        self.assertEqual(self.current(), "0.15.0")
        foreign_dir = self.tmp / "elsewhere" / "app" / "current"  # a launcher of ours for another data folder is not ours
        self.assertFalse(A._names_current(A.launcher_text(foreign_dir), self.current_path))


if __name__ == "__main__":
    unittest.main()
