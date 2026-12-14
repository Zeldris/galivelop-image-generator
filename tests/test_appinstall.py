"""0.12.0 step 1: app install core. No network, no real HOME: a fake `fetch` serves a tar.gz built in memory."""
import hashlib
import io
import json
import os
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gimg import appinstall as A, paths
from gimg.errors import GimgError


def make_tar(version, extra=(), files=None, top=None):
    """A release-like tar.gz; `extra` are ready TarInfo (+ data) tuples."""
    top = top or "galivelop-image-generator-v%s" % version
    files = files if files is not None else {"gimg/__main__.py": "print(%r)\n" % version,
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
        base = "https://dl.test/%s/" % tag
        listed = [{"name": name, "browser_download_url": base + name},
                  {"name": "SHA256SUMS", "browser_download_url": base + "SHA256SUMS"}] if assets else []
        self.releases[tag] = {"tag_name": tag, "assets": listed}
        self.files = getattr(self, "files", {})
        self.files[base + name] = tar_bytes
        self.files[base + "SHA256SUMS"] = sums.encode()
        if latest:
            self.latest = tag

    def __call__(self, url):
        self.calls.append(url)
        if self.offline:
            raise GimgError("app.no_network", url=url, reason="offline")
        if url == A.API_LATEST:
            return json.dumps(self.releases[self.latest]).encode()
        for tag, rel in self.releases.items():
            if url == A.API_TAG % tag[1:]:
                return json.dumps(rel).encode()
        if url in self.files:
            return self.files[url]
        raise GimgError("app.no_network", url=url, reason="404")


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.home = self.tmp / "home"
        self.home.mkdir()
        env = {"GIMG_DATA_HOME": str(self.tmp / "data"), "GIMG_CONFIG_HOME": str(self.tmp / "config"),
               "GIMG_MODELS_HOME": str(self.tmp / "models")}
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
        self.assertTrue((self.data / "app" / "0.12.0" / "gimg" / "__main__.py").is_file())
        self.assertFalse((self.data / "app" / "0.12.0" / "galivelop-image-generator-v0.12.0").exists())
        launcher = self.home / ".local" / "bin" / "gimg"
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
        with self.assertRaises(GimgError) as ctx:
            self.install()
        self.assertEqual(ctx.exception.code, "app.sha_mismatch")
        self.assertFalse((self.data / "app" / "0.12.0").exists())
        self.assertFalse((self.data / "install.json").exists())
        self.assertFalse((self.home / ".local").exists())

    def test_missing_asset_and_missing_sum_have_their_own_error(self):
        self.net.add("0.12.0", assets=False)
        with self.assertRaises(GimgError) as ctx:
            self.install()
        self.assertEqual(ctx.exception.code, "app.asset_missing")
        net = FakeNet()
        net.add("0.12.0", sums="%s  other.tar.gz\n" % ("0" * 64))
        with self.assertRaises(GimgError) as ctx:
            A.install(fetch=net, home=self.home)
        self.assertEqual(ctx.exception.code, "app.sha_missing")

    def test_sha_is_checked_before_the_archive_is_opened(self):
        self.net.add("0.12.0", tar_bytes=b"not a tar at all", sums="%s  galivelop-image-generator-v0.12.0.tar.gz\n" % ("1" * 64))
        with mock.patch.object(A.tarfile, "open", side_effect=AssertionError("opened")):
            with self.assertRaises(GimgError) as ctx:
                self.install()
        self.assertEqual(ctx.exception.code, "app.sha_mismatch")

    def test_bad_version_is_rejected(self):
        with self.assertRaises(GimgError) as ctx:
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
            "hard link": [link(top + "h", "gimg/__main__.py", tarfile.LNKTYPE)],
            "fifo": [link(top + "f", "", tarfile.FIFOTYPE)],
            "loose file": [reg("loose")],
        }
        for label, extra in cases.items():
            with self.subTest(label):
                net = FakeNet()
                net.add("0.12.0", tar_bytes=make_tar("0.12.0", extra))
                with self.assertRaises(GimgError) as ctx:
                    A.install(fetch=net, home=self.home)
                self.assertEqual(ctx.exception.code, "app.unsafe_archive")
                self.assertFalse((self.data / "install.json").exists())
                self.assertEqual([p.name for p in (self.data / "app").iterdir()], [])
                self.assertFalse((self.tmp / "evil").exists())

    def test_inner_symlink_is_allowed_and_garbage_is_a_bad_archive(self):
        info = tarfile.TarInfo("galivelop-image-generator-v0.12.0/alias")
        info.type = tarfile.SYMTYPE
        info.linkname = "gimg"
        self.net.add("0.12.0", tar_bytes=make_tar("0.12.0", [(info, None)]))
        self.install()
        self.assertTrue((self.data / "app" / "0.12.0" / "alias" / "__main__.py").is_file())
        net = FakeNet()
        net.add("0.13.0", tar_bytes=b"garbage")
        with self.assertRaises(GimgError) as ctx:
            A.install("0.13.0", fetch=net, home=self.home)
        self.assertEqual(ctx.exception.code, "app.bad_archive")

    def test_archive_without_the_package_is_rejected(self):
        self.net.add("0.12.0", tar_bytes=make_tar("0.12.0", files={"README": "x"}))
        with self.assertRaises(GimgError) as ctx:
            self.install()
        self.assertEqual(ctx.exception.code, "app.bad_archive")

    def test_foreign_launcher_is_not_overwritten(self):
        launcher = self.home / ".local" / "bin" / "gimg"
        launcher.parent.mkdir(parents=True)
        launcher.write_text("#!/bin/sh\necho mine\n")
        self.net.add("0.12.0")
        manifest = self.install()
        self.assertTrue(manifest["launcherSkipped"])
        self.assertEqual(launcher.read_text(), "#!/bin/sh\necho mine\n")
        self.assertIsNone(json.loads((self.data / "install.json").read_text())["launcher"])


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
            with self.assertRaises(GimgError):
                A.update(fetch=self.net, home=self.home)
            self.assertEqual((self.current(), (self.data / "install.json").read_text()), before)
            self.assertFalse((self.data / "app" / "0.12.1").exists())
            self.assertEqual(sorted(p.name for p in (self.data / "app").iterdir()), ["0.12.0", "current"])
        self.net.offline = True
        with self.assertRaises(GimgError) as ctx:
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
        self.assertFalse((self.home / ".local/bin/gimg").exists())
        self.assertFalse((self.home / ".local/share/applications/galivelop-image-generator.desktop").exists())
        self.assertFalse((self.home / ".local/share/icons/hicolor/scalable/apps/galivelop-image-generator.svg").exists())
        self.assertTrue((self.data / "projects" / "p" / "x.json").exists())
        self.assertTrue((self.tmp / "models" / "m.gguf").exists())
        self.assertTrue((self.tmp / "config" / "config.json").exists())

    def test_purge_needs_confirm_and_then_deletes_everything(self):
        with self.assertRaises(GimgError) as ctx:
            A.uninstall(purge=True, home=self.home)
        self.assertEqual(ctx.exception.code, "app.purge_unconfirmed")
        self.assertTrue((self.data / "app").exists())  # nothing was touched
        self.assertTrue((self.home / ".local/bin/gimg").exists())
        A.uninstall(purge=True, confirm=True, home=self.home)
        for gone in (self.data, self.tmp / "models", self.tmp / "config"):
            self.assertFalse(gone.exists(), gone)

    def test_purge_refuses_the_home_folder(self):
        with mock.patch.dict(os.environ, {"GIMG_DATA_HOME": str(self.home)}):
            with self.assertRaises(GimgError) as ctx:
                A.uninstall(purge=True, confirm=True, home=self.home)
        self.assertEqual(ctx.exception.code, "app.unsafe_purge")
        self.assertTrue(self.home.exists())

    def test_foreign_launcher_and_desktop_are_kept(self):
        launcher = self.home / ".local/bin/gimg"
        desktop = self.home / ".local/share/applications/galivelop-image-generator.desktop"
        launcher.write_text("#!/bin/sh\necho theirs\n")
        desktop.write_text("[Desktop Entry]\nName=theirs\n")
        result = A.uninstall(home=self.home)
        self.assertEqual(sorted(result["kept"]), sorted([str(launcher), str(desktop)]))
        self.assertEqual(launcher.read_text(), "#!/bin/sh\necho theirs\n")
        self.assertTrue(desktop.exists())
        self.assertFalse((self.data / "app").exists())


class DefaultFetchTests(unittest.TestCase):
    def test_user_agent_and_timeout_and_error_mapping(self):
        seen = {}

        class Resp(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        def fake_open(request, timeout):
            seen["ua"] = request.get_header("User-agent")
            seen["timeout"] = timeout
            return Resp(b"ok")

        with mock.patch.object(A.urllib.request, "urlopen", fake_open):
            self.assertEqual(A.fetch_url("https://x.test/"), b"ok")
        self.assertEqual(seen, {"ua": "gimg", "timeout": A.TIMEOUT})
        with mock.patch.object(A.urllib.request, "urlopen", side_effect=A.urllib.error.URLError("down")):
            with self.assertRaises(GimgError) as ctx:
                A.fetch_url("https://x.test/")
        self.assertEqual(ctx.exception.code, "app.no_network")


if __name__ == "__main__":
    unittest.main()
