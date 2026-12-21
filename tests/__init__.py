import atexit
import os
import shutil
import tempfile

# The tests never see the GVIG_* of the shell that runs them (a `git push` with GVIG_CONFIG_HOME/GVIG_DATA_HOME
# exported failed the pre-push, 2026-11-11): each test sets the ones it needs.
# GIMG_TEST_* are the harness's own settings (tests/browser.py) and stay.
for _name in [n for n in os.environ if n.startswith(("GVIG_", "GIMG_")) and not n.startswith("GIMG_TEST_")]:
    del os.environ[_name]

# No test starts the local service by accident (F3.5); the ones that want it set GVIG_AUTOSTART=1 themselves.
os.environ["GVIG_AUTOSTART"] = "0"

# `grun` (gvig/_vendor) keeps the machine's locks and records in GALIVELOP_STATE_HOME: the tests get their own, so they
# never wait for the real GPU nor show up in `grun status`; its Ollama is a closed port, not the one of the machine.
for _name in [n for n in os.environ if n.startswith(("GRUN_", "GALIVELOP_"))]:
    del os.environ[_name]
_state = tempfile.mkdtemp(prefix="gvig-tests-state-")
_owner = os.getpid()
atexit.register(lambda: os.getpid() == _owner and shutil.rmtree(_state, ignore_errors=True))
os.environ["GALIVELOP_STATE_HOME"] = _state
os.environ["GRUN_OLLAMA_URL"] = "http://127.0.0.1:1"
