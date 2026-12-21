"""0.12.0 step 4: `GET /api/app` and `POST /api/app/update`. Fake network (the default fetch is patched), HOME and the
gvig folders in a temporary folder: nothing real is read, downloaded or written."""
import json
import os
import shutil
import threading
import unittest
from pathlib import Path
from unittest import mock

from gvig import __version__, appinstall, server
from tests.test_appinstall import FakeNet
from tests.test_server import ServerBase

ROOT = Path(__file__).resolve().parent.parent
JSON = {"Content-Type": "application/json"}


def place_server(version_folder: Path) -> Path:
    """A copy of the real gvig/server.py in an installed version folder; returns its path."""
    copy = version_folder / "gvig" / "server.py"
    shutil.copyfile(ROOT / "gvig" / "server.py", copy)
    return copy


class AppBase(ServerBase):
    def setUp(self):
        super().setUp()
        self.home = self.tmp / "home"
        self.home.mkdir()
        env = mock.patch.dict(os.environ, {"HOME": str(self.home), "GIMG_MODELS_HOME": str(self.tmp / "models")})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("XDG_DATA_HOME", None)
        self.net = FakeNet()
        fetch = mock.patch("gvig.appinstall.fetch_url", side_effect=self.net)
        fetch.start()
        self.addCleanup(fetch.stop)

    def from_app(self, where="app"):
        patcher = mock.patch.object(server, "_installed_from", return_value=where)
        patcher.start()
        self.addCleanup(patcher.stop)

    def install(self, version="0.12.0"):
        self.net.add(version)
        appinstall.install(fetch=self.net, home=self.home)
        self.net.calls.clear()

    def get(self, path="/api/app"):
        resp, payload = self.call("GET", path)
        self.assertEqual(resp.status, 200, payload)
        return json.loads(payload)

    def update(self, path="/api/app/update", body=None, headers=None):
        return self.call("POST", path, headers=dict(JSON, **(headers or {})), body={} if body is None else body)

    def current(self):
        return os.readlink(appinstall.app_dir() / "current")


class Status(AppBase):
    def test_a_repository_without_network_shows_no_version_and_does_not_fail(self):
        self.net.offline = True
        got = self.get()
        self.assertEqual(got, {"installed": False, "version": None, "installedAt": None, "published": None,
                               "upToDate": None, "installedFrom": "repo", "runningVersion": __version__})

    def test_a_repository_with_a_published_release_says_which(self):
        self.net.add("9.9.9")
        got = self.get()
        self.assertEqual((got["installed"], got["published"], got["upToDate"], got["installedFrom"]),
                         (False, "9.9.9", None, "repo"))
        self.assertNotIn("serviceVersionsInUse", got)

    def test_the_installed_app_is_compared_with_the_published_one(self):
        self.install("0.12.0")
        self.net.add("0.12.1")
        self.from_app()
        with mock.patch.object(appinstall, "versions_in_use", return_value={"0.12.1", "0.12.0"}):
            got = self.get()
        self.assertEqual((got["installed"], got["version"], got["published"], got["upToDate"], got["installedFrom"]),
                         (True, "0.12.0", "0.12.1", False, "app"))
        self.assertEqual(got["serviceVersionsInUse"], ["0.12.0", "0.12.1"])
        for probe in (None, OSError("damaged queue file")):  # any version may be in use, or unknown
            with mock.patch.object(appinstall, "versions_in_use", return_value=None, side_effect=probe):
                self.assertIsNone(self.get()["serviceVersionsInUse"])

    def test_the_installed_app_offline_keeps_its_version(self):
        self.install("0.12.0")
        self.net.offline = True
        self.from_app()
        got = self.get()
        self.assertEqual((got["version"], got["published"], got["upToDate"]), ("0.12.0", None, None))

    def test_installed_from_is_app_only_inside_the_app_folder(self):
        self.assertEqual(server._installed_from(), "repo")
        with mock.patch.object(appinstall, "app_dir", return_value=ROOT):
            self.assertEqual(server._installed_from(), "app")
        with mock.patch.object(appinstall, "app_dir", return_value=ROOT / "docs"):
            self.assertEqual(server._installed_from(), "repo")

    def test_installed_from_is_app_for_the_real_installed_tree(self):
        # `_installed_from` itself, not patched: server.py copied into a tree `appinstall.install` laid out
        self.install("0.12.0")
        app = appinstall.app_dir()
        copy = place_server(app / "0.12.0")
        with mock.patch.object(server, "__file__", str(copy)):
            self.assertEqual(server._installed_from(), "app")
        with mock.patch.object(server, "__file__", str(ROOT / "gvig" / "server.py")):
            self.assertEqual(server._installed_from(), "repo")

    def test_installed_from_is_app_through_the_current_link(self):
        self.install("0.12.0")
        app = appinstall.app_dir()
        place_server(app / "0.12.0")
        self.assertTrue((app / "current").is_symlink())
        with mock.patch.object(server, "__file__", str(app / "current" / "gvig" / "server.py")):
            self.assertEqual(server._installed_from(), "app")

    def test_installed_from_is_app_when_the_app_folder_itself_is_a_link(self):
        real = self.tmp / "elsewhere" / "app"
        real.mkdir(parents=True)
        data = Path(os.environ["GIMG_DATA_HOME"])
        data.mkdir(parents=True, exist_ok=True)
        os.symlink(real, data / "app")
        self.install("0.12.0")
        self.assertTrue((real / "0.12.0" / "gvig" / "__main__.py").is_file())
        place_server(real / "0.12.0")
        for path in (data / "app" / "current", data / "app" / "0.12.0", real / "current", real / "0.12.0"):
            with mock.patch.object(server, "__file__", str(path / "gvig" / "server.py")):
                self.assertEqual(server._installed_from(), "app", path)

    def test_a_non_network_error_of_the_query_is_a_502_with_its_text(self):
        # an unexpected app.* code from the status goes out as the error it is, not as a half answer
        from gvig.errors import GvigError
        with mock.patch.object(appinstall, "status", side_effect=GvigError("app.bad_url", url="http://x")):
            resp, payload = self.call("GET", "/api/app?lang=en")
        err = self.err(resp, payload, 502, "app.bad_url")
        self.assertIn("not GitHub over https", err["message"])


class Update(AppBase):
    def test_a_server_running_from_the_repository_never_updates_itself(self):
        self.net.add("0.12.1")
        resp, payload = self.update()
        self.err(resp, payload, 409, "app.not_installed")
        self.assertEqual(self.net.calls, [])  # not even asked GitHub
        self.assertFalse(appinstall.app_dir().exists())

    def test_the_refusal_is_in_both_languages(self):
        for lang, text in (("es", "no se actualiza a sí mismo"), ("en", "does not update itself")):
            resp, payload = self.update("/api/app/update?lang=" + lang)
            self.assertIn(text, self.err(resp, payload, 409, "app.not_installed")["message"])

    def test_it_installs_the_newer_release_and_asks_for_a_restart(self):
        self.install("0.12.0")
        self.net.add("0.12.1")
        self.from_app()
        resp, payload = self.update()
        self.assertEqual(resp.status, 200, payload)
        got = json.loads(payload)
        self.assertEqual((got["updated"], got["version"], got["previous"], got["restartService"]),
                         (True, "0.12.1", "0.12.0", True))
        self.assertEqual((got["installedFrom"], got["runningVersion"]), ("app", __version__))
        self.assertEqual(self.current(), "0.12.1")
        self.assertEqual(appinstall.read_manifest()["version"], "0.12.1")
        again = self.get()
        self.assertEqual((again["version"], again["upToDate"]), ("0.12.1", True))

    def test_two_updates_in_a_row_never_prune_the_folder_this_server_runs_from(self):
        # the service state may be missing or stale (no version in use): the server names its own folder itself.
        # 0.11.9 is not this code's __version__, so only the folder of server.py keeps it
        self.install("0.11.9")
        running = place_server(appinstall.app_dir() / "0.11.9")
        with mock.patch.object(server, "__file__", str(running)), \
                mock.patch.object(appinstall, "versions_in_use", return_value=set()):
            for version in ("0.12.0", "0.12.1"):
                self.net.add(version)
                resp, payload = self.update()
                self.assertEqual(resp.status, 200, payload)
                self.assertEqual(json.loads(payload)["version"], version)
        self.assertEqual(self.current(), "0.12.1")
        self.assertTrue(running.is_file())
        self.assertEqual(sorted(p.name for p in appinstall.app_dir().iterdir()), ["0.11.9", "0.12.0", "0.12.1", "current"])
        self.assertEqual(server._running_folders(), {__version__})  # back in the repository: only its version

    def test_up_to_date_changes_nothing_and_needs_no_restart(self):
        self.install("0.12.0")
        self.from_app()
        resp, payload = self.update()
        self.assertEqual(json.loads(payload), {"updated": False, "version": "0.12.0", "previous": None,
                                               "installedFrom": "app", "runningVersion": __version__})
        self.assertEqual(self.current(), "0.12.0")

    def test_a_failed_download_is_a_502_with_its_code_and_leaves_the_install_as_it_was(self):
        self.install("0.12.0")
        self.net.add("0.12.1", sums="%s  galivelop-image-generator-v0.12.1.tar.gz\n" % ("0" * 64))
        self.from_app()
        resp, payload = self.update("/api/app/update?lang=en")
        err = self.err(resp, payload, 502, "app.sha_mismatch")
        self.assertIn("does not match SHA256SUMS", err["message"])
        self.assertEqual((self.current(), appinstall.read_manifest()["version"]), ("0.12.0", "0.12.0"))
        self.net.offline = True
        resp, payload = self.update()
        self.err(resp, payload, 502, "app.no_network")
        self.assertEqual(self.current(), "0.12.0")

    def test_an_unknown_body_field_is_refused_before_anything_is_asked(self):
        self.install("0.12.0")
        self.from_app()
        resp, payload = self.update(body={"version": "0.1.0"})
        self.err(resp, payload, 400, "api.bad_param")
        self.assertEqual(self.net.calls, [])

    def test_another_origin_cannot_start_an_update(self):
        self.install("0.12.0")
        self.net.add("0.12.1")
        self.from_app()
        resp, payload = self.update(headers={"Origin": "http://evil.example"})
        self.err(resp, payload, 403, "api.bad_origin")
        resp, payload = self.update(headers={"Sec-Fetch-Site": "cross-site"})
        self.err(resp, payload, 403, "api.bad_origin")
        self.assertEqual((self.net.calls, self.current()), ([], "0.12.0"))
        resp, payload = self.call("POST", "/api/app/update", body={})  # no Content-Type: a form cannot send this
        self.err(resp, payload, 415, "api.content_type")

    def test_a_second_update_while_one_runs_is_a_409_at_once_and_the_first_finishes(self):
        self.install("0.12.0")
        self.net.add("0.12.1")
        self.from_app()
        inside, release = threading.Event(), threading.Event()
        real = self.net.__call__

        def slow(url, out=None):
            if url == appinstall.API_LATEST:
                inside.set()
                self.assertTrue(release.wait(10), "the test did not release the first update")
            return real(url, out)

        results = []
        with mock.patch("gvig.appinstall.fetch_url", side_effect=slow):
            first = threading.Thread(target=lambda: results.append(self.update()), daemon=True)
            first.start()
            self.assertTrue(inside.wait(10))
            resp, payload = self.update()
            self.err(resp, payload, 409, "app.busy")
            release.set()
            first.join(30)
        self.assertEqual(results[0][0].status, 200, results[0][1])
        self.assertTrue(json.loads(results[0][1])["updated"])
        resp, payload = self.update()  # the lock is free again
        self.assertEqual(resp.status, 200, payload)

    def test_the_lock_is_freed_when_the_update_fails(self):
        self.install("0.12.0")
        self.from_app()
        self.net.offline = True
        resp, payload = self.update()
        self.err(resp, payload, 502, "app.no_network")
        self.net.offline = False
        resp, payload = self.update()
        self.assertEqual(resp.status, 200, payload)


class Codes(unittest.TestCase):
    def test_the_two_new_codes_are_409_and_have_text_in_both_languages(self):
        self.assertEqual((server.status_for("app.not_installed"), server.status_for("app.busy")), (409, 409))
        for lang in ("es", "en"):
            texts = json.loads((ROOT / "gvig" / "locales" / (lang + ".json")).read_text(encoding="utf-8"))
            for code in ("app.not_installed", "app.busy"):
                self.assertTrue(texts.get("error." + code), (lang, code))


if __name__ == "__main__":
    unittest.main()
