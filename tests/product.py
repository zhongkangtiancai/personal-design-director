"""Offline behavior checks. Run python -B tests/product.py from the checkout."""
import contextlib
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

SCRIPTS = Path("skills/personal-design-director/scripts").resolve()
sys.path.insert(0, str(SCRIPTS))
import check_copy as copy
import profiles
import proof


def parse(*args):
    return proof.arguments(["studio", "--font", "f.otf", "--out", "trial", *args])


class DirectionTests(unittest.TestCase):
    def rejecting(self, *args):
        with contextlib.redirect_stderr(StringIO()), self.assertRaises((ValueError, SystemExit)):
            parse(*args)

    def test_no_default_copy(self):
        self.rejecting()
        for bad in ("", "甲||乙", "甲\n", "甲\r乙", "甲｜，乙"):
            self.rejecting("--text", bad)

    def test_style_is_independent(self):
        for style in ("static", "lift", "cut", "pulse"):
            opt, parts, frames = parse("--text", "One| 二| 3", "--style", style,
                "--width", "720", "--height", "1280", "--background", "#0a2c35",
                "--foreground", "FFFFFF", "--accent", "ffce98", "--accent-group", "2")
            self.assertEqual((opt.background, opt.foreground, opt.accent, opt.accent_group),
                             ("#0A2C35", "#FFFFFF", "#FFCE98", 2))
            self.assertEqual((opt.width, opt.height), (720, 1280))
            self.assertEqual("".join(parts), "One 二 3")
            self.assertEqual(frames == [0, 0, 0], style == "static")
        self.assertIsNone(parse("--text", "A|B")[0].accent)

    def test_single_variable(self):
        args = ["--text", "a|b|c", "--style", "lift", "--times", "0.1"]
        a, _, ta = parse(*args, "0.6", "1.6")
        b, _, tb = parse(*args, "0.8", "1.6")
        self.assertEqual([i for i, pair in enumerate(zip(ta, tb)) if pair[0] != pair[1]], [1])
        for key in vars(a).keys() - {"times"}:
            self.assertEqual(getattr(a, key), getattr(b, key))

    def test_reject_ambiguous_settings(self):
        for args in [("--width", "719"), ("--height", "0"), ("--accent", "#abcdef00"),
                     ("--accent-group", "1"), ("--accent", "123456", "--accent-group", "3"),
                     ("--style", "static", "--times", "0", "1"), ("--entrance", "1"),
                     ("--background", "191919"), ("--hold", "nan"), ("--hold", "4.1"),
                     ("--style", "pulse", "--entrance", "inf"), ("--times", "0", "3.24")]:
            with self.subTest(args=args):
                self.rejecting("--text", "a|b", *args)

    def test_read_window_after_motion(self):
        self.assertEqual(parse("--text", "a|b", "--times", "0", "3.21")[2], [0, 96])
        args = ["--text", "a|b", "--fps", "24", "--seconds", "3", "--hold", "1.25",
                "--style", "lift", "--entrance", ".5", "--times", "0"]
        self.assertEqual(parse(*args, "1.25")[2], [0, 30])
        self.rejecting(*args, "1.30")

    def test_reuse_matching_runtime_and_prefer_new(self):
        with TemporaryDirectory(dir=".") as tmp:
            home = Path(tmp)
            fresh = profiles.profile("studio", home)
            self.assertEqual(fresh.parent.name, "3.4.0")
            self.assertFalse(fresh.parent.exists())
            prior = home / ".personal-design-director" / "3.2.0" / "studio"
            prior.mkdir(parents=True)
            self.assertEqual(profiles.profile("studio", home), prior)
            self.assertEqual(profiles.profile("web", home).parent, fresh.parent)
            recent = prior.parents[1] / "3.3.0" / "studio"
            recent.mkdir(parents=True)
            self.assertEqual(profiles.profile("studio", home), recent)
            fresh.mkdir(parents=True)
            self.assertEqual(profiles.profile("studio", home), fresh)
            self.assertTrue(prior.is_dir() and recent.is_dir())
            clash = fresh.parent / "office"
            clash.write_bytes(b"custom")
            with self.assertRaises(ValueError):
                profiles.profile("office", home)
            self.assertEqual(clash.read_bytes(), b"custom")
            with self.assertRaises(ValueError):
                profiles.profile("../outside", home)


def deck(path):
    # Small XML fixture. Physical file ordering and the presentation ordering differ.
    with ZipFile(path, "x") as z:
        z.writestr("ppt/presentation.xml",
                   '<p:presentation xmlns:p="a" xmlns:r="r"><p:sldIdLst>'
                   '<p:sldId r:id="rB"/><p:sldId r:id="rA"/></p:sldIdLst></p:presentation>')
        z.writestr("ppt/_rels/presentation.xml.rels",
                   '<Relationships><Relationship Id="rA" Type="x/slide" Target="slides/slide1.xml"/>'
                   '<Relationship Id="rB" Type="x/slide" Target="/ppt/slides/slide2.xml"/></Relationships>')
        for number, text in [(1, "19%"), (2, "9%")]:
            z.writestr(f"ppt/slides/slide{number}.xml",
                       '<p:sld xmlns:p="a" xmlns:a="b"><a:p><a:r><a:t>试</a:t></a:r>'
                       f'<a:r><a:t>用 {text}</a:t></a:r></a:p></p:sld>')


class CopyTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(dir=".")
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.manifest = self.base / "case.json"
        self.source = self.base / "page.html"
        self.source.write_text("<script>bad</script><p>试<b>用</b> 9%</p>", "utf8")
        (self.base / "captions.vtt").write_text("WEBVTT\n\n00:00.000 --> 00:02.000\n试用 9%", "utf8")
        deck(self.base / "d.pptx")
        self.data = {"require": ["试用", "9%"], "forbid": ["bad"], "targets": [
            {"id": "deck", "file": "d.pptx", "slide": 1},
            {"id": "site", "file": "page.html"},
            {"id": "copy", "file": "captions.vtt"}]}

    def run_check(self):
        self.manifest.write_text(json.dumps(self.data), "utf8")
        return copy.check(self.manifest)

    def test_consistency_and_slide_order(self):
        self.assertEqual(self.run_check(), (3, []))
        self.data["targets"][0]["slide"] = 2
        self.assertEqual(self.run_check(), (3, [("deck", "require", 2)]))

    def test_omitted_and_obsolete(self):
        self.source.write_text("<p>bad</p><template>试用 9%</template>", "utf8")
        self.assertEqual(self.run_check()[1], [("site", "require", 1), ("site", "require", 2),
                                             ("site", "forbid", 1)])

    def test_ignore_partial_number(self):
        for other in ("19%", "1.9%", "0,9%"):
            self.assertFalse(copy.present("9%", [other]))
        self.assertTrue(copy.present("9%", ["折扣9%"]))

    def test_subtitle_cues_are_not_copy(self):
        self.data = {"targets": [{"id": "captions", "file": "captions.vtt",
                                  "require": ["9%"], "forbid": ["WEBVTT", "00:02.000"]}]}
        self.assertEqual(self.run_check(), (1, []))
        (self.base/"c.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\n23\n", "utf8")
        self.data = {"targets": [{"id": "subtitle", "file": "c.srt",
                                  "require": ["23"], "forbid": ["1"]}]}
        self.assertEqual(self.run_check(), (1, []))

    def test_input_errors(self):
        first = self.data["targets"][0]
        for update in [{"slide": 0}, {"slide": 3}, {"file": "../page.html"},
                       {"file": "https://example.com"}, {"id": "copy"}, {"required": ["typo"]}]:
            self.data["targets"][0] = dict(first, **update)
            with self.assertRaises(ValueError):
                self.run_check()

    def test_cli_privacy_and_exit_codes(self):
        def run(expected):
            self.manifest.write_text(json.dumps(self.data), "utf8")
            result = subprocess.run([sys.executable, "-B", str(SCRIPTS / "check_copy.py"), str(self.manifest)],
                                    capture_output=True)
            self.assertEqual(result.returncode, expected, result.stderr)
            self.assertNotIn(b"private-value", result.stdout + result.stderr)
        run(0)
        self.data["targets"][1]["require"] = ["private-value"]
        run(1)
        self.data["targets"][1]["file"] = "private-value.txt"
        run(2)


if __name__ == "__main__":
    unittest.main()
