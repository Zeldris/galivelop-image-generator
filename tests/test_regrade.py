"""0.10.0 (Q-17): recalculating grades after the brand sheet changes: one attempt, an order or the whole project, by API and
CLI. Only the score changes: no state, failure, stop or discard."""
import json
import os
from unittest import mock

from gimg import brandsheet, cli, grade, orders, server, worker
from tests.test_batches import free
from tests.test_brand_orders import CoreBase
from tests.test_server import ServerBase
from tests.test_worker_grade import result


class RegradeBase(CoreBase):
    """Two graded free attempts of `libre` and one of `otra`, then marked as graded with an older sheet."""

    def setUp(self):
        super().setUp()
        self.submit(free(count=2))
        self.submit({**free(count=1), "key": "otra"})
        with self.graded(6.0):
            worker.run()
        self.version = brandsheet.resolve("proj")["version"]
        for key, attempt in (("libre", 1), ("libre", 2), ("otra", 1)):
            self.age(key, attempt)

    def graded(self, score):
        return mock.patch.object(grade, "grade", lambda *a, **kw: result(score))

    def age(self, key, attempt):
        score = {**self.attempt(key, attempt)["score"], "sheetVersion": "old"}
        orders.set_score("proj", key, "banner", attempt, score)

    def attempt(self, key="libre", attempt=1):
        return orders.get("proj", key, "banner")["attempts"][attempt - 1]

    def config(self, change):
        path = self.tmp / "proj" / "galivelop-images.json"
        cfg = json.loads(path.read_text())
        change(cfg["brand"])
        path.write_text(json.dumps(cfg))


class Regrade(RegradeBase):
    def test_one_attempt_gets_a_new_score_and_nothing_else_changes(self):
        self.config(lambda b: b.update(gradeCalibrated=True))
        orders.set_auto_discard("proj", True)
        before = orders.get("proj", "libre", "banner")
        with self.graded(1.0):
            item = orders.regrade("proj", "libre", "banner", 1)
        self.assertEqual((item["score"]["value"], item["score"]["sheetVersion"], item["state"]), (1.0, self.version, "new"))
        order = orders.get("proj", "libre", "banner")
        self.assertEqual((order.get("failures"), order.get("batches")), (before.get("failures"), before.get("batches")))

    def test_stale_grades_of_an_order_and_of_the_project(self):
        self.assertEqual(orders.stale_grades("proj", "otra", "banner"), [{"key": "otra", "profile": "banner", "id": 1}])
        self.assertEqual(len(orders.stale_grades("proj")), 3)

    def test_recalculating_an_order_leaves_the_others_stale(self):
        with self.graded(8.0):
            done, failed = orders.regrade_stale("proj", "libre", "banner")
        self.assertEqual(([i["id"] for i in done], failed), ([1, 2], []))
        self.assertEqual([i["key"] for i in orders.stale_grades("proj")], ["otra"])

    def test_one_that_cannot_be_graded_is_listed_and_the_rest_goes_on(self):
        with mock.patch.object(grade, "grade", side_effect=[result(None), result(8.0), result(8.0)]):
            done, failed = orders.regrade_stale("proj")
        self.assertEqual((len(done), [(i["id"], e.code) for i, e in failed]), (2, [(1, "grade.no_score")]))
        self.assertEqual(self.attempt()["score"]["value"], 6.0)

    def test_without_a_sheet_nothing_is_stale_and_a_free_attempt_is_not_gradable(self):
        self.config(lambda b: b.pop("sheet"))
        self.assertEqual(orders.stale_grades("proj"), [])
        with self.assertRaises(orders.GimgError) as err:
            orders.regrade("proj", "libre", "banner", 1)
        self.assertEqual(err.exception.code, "grade.not_gradable")

    def test_cli(self):
        def run(*argv):
            with self.graded(7.5), mock.patch("sys.stdout") as out, mock.patch.dict(os.environ, {"GIMG_LANG": "en"}):
                code = cli.main(list(argv))
            return code, "".join(c.args[0] for c in out.write.call_args_list)

        self.assertEqual(run("attempt", "score", "proj", "libre", "banner", "1"), (0, "q1: grade 7.5\n"))
        code, text = run("order", "regrade", "proj", "--check")
        self.assertEqual((code, text.splitlines()[0], len(text.splitlines())), (0, "Stale grades: 2.", 3))
        code, text = run("order", "regrade", "proj", "--order", "otra", "banner", "--json")
        self.assertEqual((code, [i["key"] for i in json.loads(text)["recalculated"]]), (0, ["otra"]))
        code, text = run("order", "regrade", "proj")
        self.assertEqual((code, text), (0, "Grades recalculated: 1; failed: 0.\n"))


class RegradeApi(RegradeBase):
    call = ServerBase.call

    def setUp(self):
        super().setUp()
        srv = server.make_server(0)
        self.port = srv.port
        server.start_thread(srv)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        self.order = "/api/projects/proj/orders/banner/libre"

    def send(self, method, path, score=8.0):
        with self.graded(score):
            resp, payload = self.call(method, path, headers={"Content-Type": "application/json"},
                                      body={} if method == "POST" else None)
        return resp.status, json.loads(payload)

    def test_endpoints(self):
        status, got = self.send("POST", self.order + "/attempts/1/score")
        self.assertEqual((status, got["score"]["value"]), (200, 8.0))
        self.assertEqual(self.send("GET", self.order + "/scores")[1],
                         {"stale": [{"key": "libre", "profile": "banner", "id": 2}]})
        self.assertEqual(len(self.send("GET", "/api/projects/proj/scores")[1]["stale"]), 2)
        self.assertEqual(self.send("POST", self.order + "/scores")[1],
                         {"recalculated": [{"key": "libre", "profile": "banner", "id": 2}], "failed": []})
        got = self.send("POST", "/api/projects/proj/scores", None)[1]
        self.assertEqual([(i["key"], i["error"]["code"]) for i in got["failed"]], [("otra", "grade.no_score")])

    def test_busy_heavy_slot_is_409(self):
        with mock.patch.object(server, "HEAVY_WAIT_S", 0.05), server._heavy():
            for path in (self.order + "/attempts/1/score", self.order + "/scores"):
                status, got = self.send("POST", path)
                self.assertEqual((status, got["error"]["code"]), (409, "api.heavy_busy"), path)
