"""Optional offline checks using a configured Studio, a local font and a new output folder."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

BASE = Path(__file__).resolve().parents[1] / "skills" / "personal-design-director"


def frame(path, n):
    return subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", path, "-vf", "select=eq(n\\," + str(n) + "),scale=180:320",
        "-vframes", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])


def distance(a, b):
    assert len(a) == len(b) == 180 * 320 * 3
    return sum(abs(x - y) for x, y in zip(a, b)) / len(a)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--font", type=Path, required=True)
    p.add_argument("--skill", type=Path, default=BASE)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    cli = args.skill / "scripts/studio.py"
    modes = ("static", "cut", "pulse", "lift")
    results = {}
    for style in modes:
        folder = args.out / style
        command = [sys.executable, "-B", "-X", "utf8", cli, "proof", "--font", args.font,
                   "--text", "共同|参照|位置", "--width", "360", "--height", "640",
                   "--seconds", "3", "--fps", "24", "--style", style, "--hold", "1.2",
                   "--background", "#203038", "--foreground", "#FAF7EE", "--accent", "#C1E58C",
                   "--accent-group", "2", "--out", folder]
        subprocess.run(command, check=True)
        data = json.loads((folder / "timing.json").read_text("utf-8"))
        assert (data["width"], data["height"], data["fps"]) == (360, 640, 24)
        assert data["stable_from_frame"] + 29 <= 72
        assert data["accent_group"] == 2
        movie = folder / "proof.mp4"
        results[style] = [frame(movie, i) for i in (0, 8, 71)]
    first, _, final = results["static"]
    assert distance(first, final) < 0.5
    for style in modes[1:]:
        a, b, c = results[style]
        assert distance(first, a) > 1 and distance(a, b) > .15
        assert distance(final, c) < .75
    # Different entrances produce different in-between frames, with the same resolved image.
    assert distance(results["pulse"][1], results["lift"][1]) > .03
    print("PASS: static control, three entrances, same palette, target aspect and settled frames.")


if __name__ == "__main__":
    main()
