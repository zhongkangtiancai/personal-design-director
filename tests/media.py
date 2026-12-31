"""Offline synthetic examples. Run from the repository with FFmpeg and FFprobe."""
from pathlib import Path
import argparse
import json
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

scripts = Path("skills/personal-design-director/scripts").resolve()


def fixture(dst, zoom=0., audio=True, blank=False, frequency=440):
    # A deterministic tiled target. One saved input image, then controlled camera travel.
    pattern = ("nullsrc=s=1920x1080,geq=lum='mod(floor(X/73)*13+floor(Y/55)*7"
               "+floor(Y/55)*floor(X/73)*11,190)+30':cb=128:cr=128")
    filt = (f"zoompan=z='1+on*{zoom}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':"
            "d=72:s=640x360:fps=24,format=yuv420p")
    audio_cmd = ["-f", "lavfi", "-i", f"sine=frequency={frequency}:sample_rate=48000:duration=3",
                 "-c:a", "aac", "-ac", "2"] if audio else ["-an"]
    sp.run(["ffmpeg", "-nostdin", "-n", "-v", "error", "-f", "lavfi", "-i",
            "color=c=gray:s=1920x1080" if blank else pattern, *audio_cmd, "-t", "3",
            "-vf", filt, "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-colorspace", "bt709", "-color_trc", "bt709",
            "-movflags", "+faststart", str(dst)], check=True)


def invoke(path, out, *options, studio=False, code=0):
    entry = [scripts/"studio.py", "screen"] if studio else [scripts/"screen.py"]
    call = sp.run([sys.executable, "-B", "-X", "utf8", *entry, path,
                   "--out", out, *options], capture_output=True)
    assert call.returncode == code, (call.returncode, call.stdout[-650:], call.stderr[-250:])
    assert b"private-clip" not in call.stdout + call.stderr
    if (out/"result.json").is_file():
        data = (out/"result.json").read_text("utf8")
        assert "private-clip" not in data
        return json.loads(data)


def exercise(folder, studio):
    quiet = folder/"quiet.mp4"
    moving = folder/"private-clip.mp4"
    fixture(quiet, audio=False)
    fixture(moving, zoom=.005)
    args = ("--fps", "24", "--seconds", "3", "--size", "640x360", "--frames", "72")
    report = invoke(moving, folder/"pass", "--audio", "present", *args)
    assert report["decoded_frames"] == 72 and report["format"]["audio"][0]["channels"] == 2
    assert report["tools"] == {} and report["exit"] == 0
    assert invoke(quiet, folder/"quiet", "--audio", "absent", *args)["exit"] == 0
    check = invoke(quiet, folder/"bad-contract", "--audio", "present", "--fps", "30",
                   "--size", "360x640", "--seconds", "4", "--frames", "90", code=1)
    assert set(check["issues"]) == {"audio_presence", "average_fps", "dimensions",
                                     "picture_duration", "frame_count"}
    assert invoke(moving, folder/"reject-sound", "--audio", "absent", code=1)["issues"] == ["audio_presence"]
    assert invoke(quiet, folder/"pass", "--audio", "absent", code=2) == report
    for hz in (440, 880):
        another = folder/f"still-{hz}.mp4"
        fixture(another, frequency=hz)
        delta = invoke(moving, folder/f"pair-{hz}", "--audio", "present", "--other", another)
        assert delta["comparison"]["same_first_pcm_and_format"] == (hz == 440)
        assert [v["first_track_offset_ms"] for v in delta["comparison"]["audio"]] == [0., 0.]
    broken = folder/"damaged.mp4"
    raw = moving.read_bytes()
    broken.write_bytes(raw[:len(raw)//2])
    fail = invoke(broken, folder/"broken", "--audio", "present", code=2)
    assert fail["errors"] and fail["exit"] == 2
    assert invoke("https://example.invalid/private-clip.mp4", folder/"remote",
                  "--audio", "either", code=2) is None
    assert not (folder/"remote").exists()
    for invalid in [("--region", ".1", ".2", ".9", ".8"), ("--seconds", "nan"),
                    ("--frames", "0"), ("--span", "4", "6"), ("--size", "800")]:
        assert invoke(quiet, folder/"refuse", "--audio", "absent", *invalid, code=2) is None
    print("Passed strict decode, mismatches, damage, no overwrite, no remote, invalid arguments.")
    if not studio:
        return
    span = ("--span", "6", "37", "--region", ".05", ".05", ".95", ".95")
    data = invoke(moving, folder/"studio", "--audio", "present", *args, *span,
                  "--frame", "20", "--other", quiet, "--pair", "20", "24", "--listen", studio=True)
    assert set(data["tools"]) == {"pace", "review", "sequence", "pair", "listen"}
    for step in data["tools"].values():
        assert step["exit"] == 0
        assert all((folder/"studio"/ref).is_file() for ref in step["files"])
    assert data["comparison"]["same_first_pcm_and_format"] is None
    assert data["review_candidates"]["irregular_timestamps"] == 0
    measure = data["motion"]
    expected = 100*((1+.005*36)/(1+.005*6)-1)
    assert measure["pairs"] == 30 and measure["elapsed_seconds"] == 1.25
    assert abs(measure["size_change_pct"]-expected) < 1.5, measure
    print("Studio composite check, expected / measured zoom %", round(expected,4), measure["size_change_pct"])
    flat = folder/"flat.mp4"
    fixture(flat, audio=False, blank=True)
    low = invoke(flat, folder/"flat", "--audio", "absent", *span, studio=True, code=1)
    assert low["motion"]["size_change_pct"] is None and low["motion"]["untracked_at"]
    assert "inconclusive_tracking" in low["issues"] and not low["errors"]
    print("Low texture correctly marked inconclusive.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--studio", action="store_true", help="Additional installed Studio checks")
    parser.add_argument("--keep", type=Path, help="Save local samples to a fresh directory")
    opts = parser.parse_args()
    if opts.keep:
        opts.keep.mkdir(parents=True, exist_ok=False)
        exercise(opts.keep.resolve(), opts.studio)
    else:
        with TemporaryDirectory(dir=".") as tmp:
            exercise(Path(tmp).resolve(), opts.studio)
