"""Exercise first-viewport checks with an existing Studio Chromium. No HTTP server."""
import argparse
import json
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

launcher = Path("skills/personal-design-director/scripts/studio.py").resolve()


def exercise(root):
    page = root/"internal-page.html"
    (root/"typography.css").write_text("body{margin:0}h1{font-size:30px}", "utf8")
    (root/"local image.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 50" width="100" height="50">'
        '<rect width="100" height="50" fill="#ef6a47"/></svg>', "utf8")
    header = ('<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="typography.css">'
              '<img src="local%20image.svg" alt="">')
    h = '<h1>一份内部标题</h1>'
    opts = ["--asset", "typography.css", "--asset", "local image.svg"]
    def run(name, status, *args):
        out = root/name
        result = sp.run([sys.executable, "-B", "-X", "utf8", launcher, "viewport", page,
                         "--out", out, *args], capture_output=True)
        assert result.returncode == status, (result.returncode, result.stdout[-300:], result.stderr[-280:])
        assert b"internal-page" not in result.stdout + result.stderr
        if status != 2:
            data = (out/"result.json").read_text("utf8")
            assert "internal-page" not in data and "内部标题" not in data
            report = json.loads(data)
            assert report["exit"] == status
            for item in report["captures"]:
                png = (out/item["file"]).read_bytes()
                assert png[:4] == b"\x89PNG" and int.from_bytes(png[16:20], "big") == item["width"]
            return report
    page.write_text(header + '<div style="width:520px">' + h + '</div>', "utf8")
    bad = run("wide", 1, *opts)
    assert [x["metrics"]["overflow_px"] for x in bad["captures"]] == [160, 0, 0]
    page.write_text(header + '<div style="max-width:520px">' + h + '</div>', "utf8")
    good = run("fits", 0, *opts, "--reduced-motion")
    assert good["reduced_motion"] and good["asset_count"] == 2
    saved = (root/"fits"/"result.json").read_bytes()
    run("fits", 2, *opts)
    assert saved == (root/"fits"/"result.json").read_bytes()
    page.write_text(header + '<p style="height:2px;overflow:hidden">隐去的标题</p>'
                    '<img src="https://example.invalid/not-allowed.jpg">'
                    '<script>throw new Error("private")</script>', "utf8")
    broken = run("missing", 1, "--widths", "375")
    values = broken["captures"][0]["metrics"]
    assert values["failed_images"] == 2 and values["unavailable_resources"] == 2
    assert values["policy_blocks"] >= 1
    assert values["clipped_text_candidates"] and values["script_errors"]
    for args in [["--asset", "../file.css"], ["--asset", "https://example.invalid/a.js"],
                 ["--asset", "internal-page.html"], ["--widths", "360", "360"], ["--height", "20"]]:
        run("reject", 2, *args)
        assert not (root/"reject").exists()
    print("Static capture: 360/768/1440, 160 px overflow fixed, missing and blocked assets, clip and JS alert OK.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep", type=Path)
    opts = parser.parse_args()
    if opts.keep:
        opts.keep.mkdir(parents=True, exist_ok=False)
        exercise(opts.keep.resolve())
    else:
        with TemporaryDirectory(dir=".") as tmp:
            exercise(Path(tmp).resolve())
