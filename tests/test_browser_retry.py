"""One retry when the test browser exits during startup (tests/browser.py ``Browser``), with a fake browser."""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from unittest import mock

from tests import browser

# counts its launches in the file given first and exits with code 1, as a browser that dies while starting
DIES = "import sys; open(sys.argv[1], 'a').write('x'); sys.exit(1)"


class StartupRetry(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.count = os.path.join(tmp.name, "launches")
        env = mock.patch.dict(os.environ, {"GIMG_TEST_TMP": tmp.name})
        env.start()
        self.addCleanup(env.stop)

    def launch(self, kind):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaisesRegex(browser.CdpError, r"the browser exited \(1\)"):
            browser.Browser([sys.executable, "-c", DIES, self.count, kind])
        with open(self.count) as f:
            return len(f.read()), err.getvalue()

    def test_firefox_is_tried_twice_with_a_warning(self):
        launches, err = self.launch("firefox")
        self.assertEqual(launches, 2)
        self.assertEqual(err.count("retrying once"), 1)

    def test_chrome_is_tried_twice_with_a_warning(self):
        launches, err = self.launch("chrome")
        self.assertEqual(launches, 2)
        self.assertEqual(err.count("retrying once"), 1)

    def test_the_second_launch_is_returned(self):
        started = object()
        with mock.patch.object(browser, "CdpBrowser", side_effect=[browser.CdpError("the browser exited (1)"), started]), \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertIs(browser.Browser(["chrome"]), started)

    def test_other_failures_are_not_retried(self):
        with mock.patch.object(browser, "CdpBrowser", side_effect=browser.CdpError("handshake refused")) as launch, \
                self.assertRaisesRegex(browser.CdpError, "handshake refused"):
            browser.Browser(["chrome"])
        self.assertEqual(launch.call_count, 1)


if __name__ == "__main__":
    unittest.main()
