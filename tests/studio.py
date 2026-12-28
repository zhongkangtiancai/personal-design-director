"""Offline unit and routing checks. Run python -B tests/studio.py from the root."""
import importlib.util
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

scripts = Path("skills/personal-design-director/scripts").resolve()


sys.path.insert(0, str(scripts))


def module(name):
    spec = importlib.util.spec_from_file_location("pdd_" + name, scripts / (name + ".py"))
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


studio = module("studio")
proof = module("proof")


class StudioTest(unittest.TestCase):
    def test_plan_only(self):
        result = subprocess.check_output([sys.executable, "-B", str(scripts / "setup.py"), "install", "studio"])
        self.assertIn(b"PLAN ONLY", result)
        self.assertIn(studio.URL.encode(), result)

    def test_archive_rejected_before_writing(self):
        with TemporaryDirectory(dir=".") as tmp, patch.object(studio, "preflight"):
            source = Path(tmp) / "bad.zip"
            source.write_bytes(b"not the release")
            target = Path(tmp).resolve() / "studio"
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                studio.install(target, source)
            self.assertFalse(target.exists())

    def test_no_overwrite(self):
        with TemporaryDirectory(dir=".") as tmp, patch.object(studio, "check") as check:
            target = Path(tmp).resolve()
            marker = target / "marker"
            marker.write_text("keep")
            studio.install(target)
            check.assert_called_once_with(target)
            self.assertEqual(marker.read_text(), "keep")

    def test_cjk(self):
        groups = proof.split_line("这里，｜现在|现在")
        self.assertEqual("".join(groups), "这里，现在现在")
        self.assertEqual(proof.timing(groups, [.1, .55, 1.1], 60, 4), [6, 33, 66])
        for bad in ("|测试", "试||镜", "中文|，测试", "试镜|  ", "两行\n字"):
            with self.assertRaises(ValueError):
                proof.split_line(bad)

    def test_timing(self):
        self.assertEqual(proof.timing(["甲", "乙"], [0, 2.8], 30, 4), [0, 84])
        for bad in ([.1], [.1, .101], [.2, .1], [-1, .3], [0, 3.2], [0, 3.8], [0, float("nan")]):
            with self.assertRaises(ValueError):
                proof.timing(["甲", "乙"], bad, 30, 4)


if __name__ == "__main__":
    unittest.main()
