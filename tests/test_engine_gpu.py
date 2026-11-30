"""GPU telemetry of the real engine: AMD hwmon readings in the log record, from a fake sysfs root."""
import tempfile
import unittest
from pathlib import Path

from gimg import engine, engine_sdcpp, log
from tests.test_engine_protections import ProtBase

MACHINE = {"name": "steam-deck"}
SPEC = {"seed": 1, "prompt": "p", "params": {"width": 64, "height": 64, "steps": 2, "model": "m"}}


def fake_sysfs(root: Path, name="amdgpu", **files) -> Path:
    hw = root / "class" / "drm" / "card1" / "device" / "hwmon" / "hwmon3"
    hw.mkdir(parents=True)
    (hw / "name").write_text(name + "\n")
    for k, v in files.items():
        (hw / k).write_text(str(v))
    return hw


class GpuTests(ProtBase):
    def sysfs(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return Path(tmp.name)

    def run_engine(self, root, reader=None):
        self.env(FAKE_SD_SLEEP="0.4")
        eng = self.make(free=reader or 20000, sysfs_root=str(root))
        return eng.generate(self.job(), lambda: False)

    def test_fields_are_converted_and_reach_the_log(self):
        root = self.sysfs()
        fake_sysfs(root, temp1_input=63500, freq1_input=1600000000, power1_cap=15000000)
        res = self.run_engine(root)
        self.assertEqual(res.gpu, {"gpu_temp_max_c": 63.5, "gpu_mhz_min": 1600, "gpu_mhz_avg": 1600,
                                   "gpu_power_cap_w": 15.0})
        rec = log.record_for("a/b", "banner", SPEC, MACHINE, "sd-cpp", result=res, ts="2026-01-01T00:00:00Z")
        self.assertEqual(rec["app.image.gpu_temp_max_c"], 63.5)
        self.assertEqual(rec["app.image.gpu_mhz_min"], 1600)
        self.assertEqual(rec["app.image.gpu_mhz_avg"], 1600)
        self.assertEqual(rec["app.image.gpu_power_cap_w"], 15.0)

    def test_max_min_and_mean_accumulate_per_tick(self):
        root = self.sysfs()
        hw = fake_sysfs(root, temp1_input=50000, freq1_input=1000000000, power1_cap=15000000)
        seq = iter([(60000, 1000), (70000, 400), (65000, 1600)])

        def reader():
            try:
                t, f = next(seq)
            except StopIteration:
                t, f = 65000, 1600
            (hw / "temp1_input").write_text(str(t))
            (hw / "freq1_input").write_text(str(f * 1000000))
            return 20000

        res = self.run_engine(root, reader)
        self.assertEqual(res.gpu["gpu_temp_max_c"], 70.0)
        self.assertEqual(res.gpu["gpu_mhz_min"], 400)
        self.assertTrue(400 < res.gpu["gpu_mhz_avg"] < 1600)

    def test_without_sysfs_nothing_appears_and_the_generation_goes_on(self):
        res = self.run_engine(self.sysfs())
        self.assertIsNone(res.gpu)
        rec = log.record_for("a/b", "banner", SPEC, MACHINE, "sd-cpp", result=res, ts="2026-01-01T00:00:00Z")
        self.assertFalse([k for k in rec if "gpu" in k])

    def test_unreadable_file_leaves_only_that_field_out(self):
        root = self.sysfs()
        hw = fake_sysfs(root, temp1_input=50000, power1_cap=15000000)
        (hw / "freq1_input").mkdir()  # a folder cannot be read
        res = self.run_engine(root)
        self.assertEqual(res.gpu, {"gpu_temp_max_c": 50.0, "gpu_power_cap_w": 15.0})

    def test_another_driver_is_not_used(self):
        root = self.sysfs()
        fake_sysfs(root, name="k10temp", temp1_input=50000)
        self.assertIsNone(engine_sdcpp.find_gpu_hwmon(str(root)))
        self.assertIsNone(self.run_engine(root).gpu)


class FakeEngineTests(unittest.TestCase):
    def test_the_fake_engine_writes_no_gpu_field(self):
        res = engine.EngineResult(duration_ms=1, engine_version="fake-1")
        rec = log.record_for("a/b", "banner", SPEC, MACHINE, "fake", result=res, ts="2026-01-01T00:00:00Z")
        self.assertFalse([k for k in rec if "gpu" in k])


if __name__ == "__main__":
    unittest.main()
