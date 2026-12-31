"""Local film checks. Plain Python + FFmpeg, or run via the verified Studio launcher."""
import argparse
from contextlib import closing
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys


class CheckError(ValueError):
    """Brief local error without file names or captured logs."""


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def linked(path):
    return path.is_symlink() or getattr(path, "is_junction", lambda: False)()


def movie(path):
    if (str(path).startswith(("//", "\\\\")) or
            path.suffix.lower() not in {".mov", ".mp4", ".m4v", ".webm", ".mkv", ".avi"}
            or linked(path) or not path.is_file()):
        raise CheckError("Use a trusted local, self-contained movie file.")
    return path.resolve()


def execute(cmd):
    run = subprocess.run([str(v) for v in cmd], stdin=subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if run.returncode or run.stderr.strip():
        raise CheckError("Probe or strict decode failed. Inspect this local file with FFmpeg.")
    return run.stdout


def probe(path):
    raw = execute(["ffprobe", "-v", "error", "-protocol_whitelist", "file,pipe",
                   "-show_entries", "stream=codec_type,codec_name,width,height,avg_frame_rate,"
                   "r_frame_rate,start_time,duration,color_space,color_transfer,color_primaries,channels,channel_layout,"
                   "sample_rate,nb_frames:stream_disposition=attached_pic:format=duration,format_name",
                   "-of", "json", path])
    info = json.loads(raw)
    streams = info.get("streams", [])
    videos = [s for s in streams if s["codec_type"] == "video"]
    if len(videos) != 1 or videos[0].get("disposition", {}).get("attached_pic"):
        raise CheckError("Select a single picture stream without an attached cover.")
    if not set(info["format"]["format_name"].split(",")) & {"mov", "matroska", "webm", "avi"}:
        raise CheckError("Unsupported container.")
    v = videos[0]
    rate = v.get("avg_frame_rate") or "0/0"
    if rate == "0/0":
        rate = v.get("r_frame_rate") or "0/0"
    try:
        fps = float(Fraction(rate))
    except (ValueError, ZeroDivisionError):
        fps = 0
    if not math.isfinite(fps) or fps <= 0:
        raise CheckError("No usable frame rate.")
    return {"picture": v, "audio": [s for s in streams if s["codec_type"] == "audio"],
            "rate": fps, "container_seconds": info["format"].get("duration")}


def decode(path):
    out = execute(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-err_detect", "explode",
                   "-protocol_whitelist", "file,pipe", "-i", path, "-map", "0:v:0", "-map", "0:a?",
                   "-fps_mode", "passthrough", "-progress", "pipe:1", "-nostats", "-f", "null", "-"])
    progress = dict(line.split("=", 1) for line in out.decode("ascii").splitlines() if "=" in line)
    n = int(progress.get("frame", "0"))
    if progress.get("progress") != "end" or n < 1:
        raise CheckError("Did not reach the end of a readable movie.")
    return n


def first_audio(path, data):
    if not data["audio"]:
        return None
    track = data["audio"][0]
    raw = execute(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-err_detect", "explode",
                   "-protocol_whitelist", "file,pipe", "-i", path, "-map", "0:a:0", "-c:a", "pcm_f32le",
                   "-f", "hash", "-hash", "sha256", "-"])
    match = re.fullmatch(rb"SHA256=([a-f0-9]{64})", raw.strip())
    if not match or match[1].decode() == hashlib.sha256(b"").hexdigest():
        raise CheckError("First audio stream has no usable samples.")
    picture = data["picture"]
    times = [track.get("start_time"), picture.get("start_time")]
    offset = (round(1000*(float(times[0])-float(times[1])), 4)
              if all(t not in (None, "N/A") for t in times) else None)
    return {"pcm_sha256": match[1].decode(), "first_track_offset_ms": offset,
            "format": {k: track.get(k) for k in ("sample_rate", "channels", "channel_layout")}}


def compare(path, meta, other):
    alt = probe(other)
    comparison = {"other_decoded_frames": decode(other), "other_audio_tracks": len(alt["audio"]),
                  "scope": "First audio track only, decoded float32 samples and start offsets. No listening."}
    left, right = first_audio(path, meta), first_audio(other, alt)
    comparison["audio"] = [left, right]
    comparison["same_first_pcm_and_format"] = (
        left["pcm_sha256"] == right["pcm_sha256"] and left["format"] == right["format"]
        if left and right else None)
    return comparison


def amount(value):
    result = float(value)
    if not math.isfinite(result) or not 0 < result <= 1000000:
        raise argparse.ArgumentTypeError("Expected a finite positive value.")
    return result


def options(argv):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("movie", type=Path)
    p.add_argument("--out", required=True, type=Path, help="New, private directory")
    p.add_argument("--audio", required=True, choices=("present", "absent", "either"))
    p.add_argument("--size", help="Expected coded dimensions, e.g. 1920x1080")
    p.add_argument("--fps", type=amount, help="Expected average fps")
    p.add_argument("--seconds", type=amount, help="Expected video duration")
    p.add_argument("--frames", type=int, help="Expected total decoded pictures")
    p.add_argument("--studio", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--frame", type=int, action="append", help="Studio review frame, repeatable")
    p.add_argument("--other", type=Path, help="Compare decoded audio with a second local movie")
    p.add_argument("--pair", type=int, nargs=2, metavar=("CURRENT", "OTHER"))
    p.add_argument("--span", type=int, nargs=2, metavar=("FIRST", "STOP"),
                   help="Study this one shot in detail, zero-based, stop excluded")
    p.add_argument("--region", type=float, nargs=4, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    p.add_argument("--listen", action="store_true", help="Make a private Studio listening room")
    a = p.parse_args(argv)
    if a.size and not re.fullmatch(r"[1-9]\d{0,5}x[1-9]\d{0,5}", a.size):
        p.error("Use WIDTHxHEIGHT.")
    if a.frames is not None and a.frames < 1:
        p.error("Expected frame count must be positive.")
    if not a.studio and (a.pair or a.span or a.region or a.frame or a.listen):
        p.error("Use studio.py screen for detailed motion, frame review or listening.")
    if a.pair and (not a.other or min(a.pair) < 0):
        p.error("Use --other and --pair together with zero-based event frames.")
    if a.frame and min(a.frame) < 0:
        p.error("Use zero-based frame numbers.")
    if a.span and not (0 <= a.span[0] < a.span[1] and 2 <= a.span[1]-a.span[0] <= 600):
        p.error("Choose a span of 2 to 600 frames within one continuous shot.")
    if a.region:
        l, t, r, b = a.region
        if not a.span or not (0 <= l < r <= 1 and 0 <= t < b <= 1):
            p.error("Region needs --span and a normalized, ordered box.")
    if a.listen and a.audio == "absent":
        p.error("Cannot listen to a silent edition.")
    return a


def verify(meta, count, a):
    errors = []
    v, rate = meta["picture"], meta["rate"]
    if a.audio != "either" and bool(meta["audio"]) != (a.audio == "present"):
        errors.append("audio_presence")
    if a.size and a.size != f"{v['width']}x{v['height']}":
        errors.append("dimensions")
    if a.fps and abs(a.fps-rate) > .001:
        errors.append("average_fps")
    if a.frames is not None and count != a.frames:
        errors.append("frame_count")
    if v.get("nb_frames", "N/A") != "N/A" and count != int(v["nb_frames"]):
        errors.append("container_frame_count")
    if a.seconds:
        # Never substitute the container duration (it may be that of the audio).
        duration = v.get("duration")
        if duration in (None, "N/A"):
            errors.append("picture_duration_unknown")
        elif abs(float(duration)-a.seconds) > .51/rate:
            errors.append("picture_duration")
    return errors


def region_scale(study, path, span, region):
    """Use Cinetic's feature coverage test on a fixed crop, not on moving foreground."""
    import cv2 as cv
    cv.setNumThreads(1)
    (w, h), times, _ = study.metadata(path)
    ratio = min(1., 960 / max(w, h))
    ww, hh = round(w*ratio), round(h*ratio)
    l, t, r, b = (round(q*d) for q, d in zip(region, (ww, hh, ww, hh)))
    if min(r-l, b-t) < 48:
        raise CheckError("Select a larger region with stationary, textured detail.")
    start, stop = span
    if stop > len(times):
        raise CheckError("Outside displayed source frames.")
    steps = []
    prev = None
    with closing(study.read(path, (ww, hh))) as stream:
        for i, pic in enumerate(stream):
            if i < start:
                continue
            now = pic[t:b, l:r]
            if prev is not None:
                value = study.fit(cv, prev, now)
                steps.append(value if value is not None and math.isfinite(value) and value > 0 else None)
            prev = now
            if i+1 == stop:
                break
    if len(steps) != stop-start-1:
        raise CheckError("Incomplete observation window.")
    missing = [start+j+1 for j, val in enumerate(steps) if val is None]
    scale = math.prod(steps) if not missing else None
    return {"span": span, "region": region, "sample_size": [ww, hh],
            "elapsed_seconds": round(float(times[stop-1]-times[start]), 6),
            "pairs": len(steps), "untracked_at": missing,
            "size_change_pct": round(100*(scale-1), 4) if scale and math.isfinite(scale) else None,
            "frame_ratios": steps, "scope": "Apparent size of tracked detail only. Inspect the pictures."}


def run_tools(a, path, other, result, studio_dir):
    tools = studio_dir / "scripts"
    out = a.out.resolve()
    def tool(key, name, outputs, *args):
        # Keep source labels and temporary paths out of the summary and console.
        cmd = [sys.executable, "-B", "-X", "utf8", str(tools/(name+".py")), *map(str, args)]
        proc = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE)
        files = [f for f in outputs if (out/f).is_file() and (out/f).stat().st_size]
        result["tools"][key] = {"command": name, "exit": proc.returncode, "files": files}
        if proc.returncode or files != outputs:
            result["issues"].append(key)
            detail = proc.stderr.lower()
            flagged = name == "review" and proc.returncode == 1 and files == outputs
            if flagged:
                reason = "inspect_review_flags"
            elif any(token in detail for token in (b"permissionerror", b"access is denied",
                     b"permission denied", b"winerror 5", b"eperm")):
                reason = "check_output_and_temp_access"
            elif b"modulenotfounderror" in detail or b"importerror" in detail:
                reason = "check_studio_dependencies"
            elif b"usage:" in detail or b"argument" in detail:
                reason = "check_tool_arguments"
            else:
                reason = "missing_output" if not proc.returncode else "tool_failed"
            result["tools"][key]["reason"] = reason
            if not flagged:
                result["errors"].append(key)

    meta = result["format"]
    n = result["decoded_frames"]
    if any(f >= n for f in (a.frame or [])) or (a.span and a.span[1] > n):
        raise CheckError("Frame or span out of range.")
    if a.pair:
        if a.pair[0] >= n or a.pair[1] >= result["comparison"]["other_decoded_frames"]:
            raise CheckError("Pair out of range.")
    if a.listen and not meta["audio"]:
        raise CheckError("A listening room needs an audio stream.")
    # Preserving all of the tail avoids excluding a short title hold by default.
    tool("pace", "tempo", ["pace.json"], path, "--tail", 0, "--out", out/"pace.json")
    args = [path, "--out", out/"review", "--html", "--auto"]
    if not meta["audio"]:
        args.append("--silent")
    if a.size:
        args += ["--size", a.size]
    if a.fps:
        args += ["--fps", a.fps]
    if a.seconds and a.fps:
        args += ["--seconds", a.seconds]
    if a.frame:
        args += ["--frame", *a.frame]
    tool("review", "review", ["review/report.json", "review/index.html"], *args)
    if "review/report.json" in result["tools"]["review"]["files"]:
        review_data = json.loads((out/"review/report.json").read_text("utf8"))
        inspect = review_data.get("inspect", {})
        warnings = ("irregular_timestamps", "possible_doubled_frames", "local_flashes_xy",
                    "low_motion_runs", "near_solid_runs", "isolated_spikes")
        result["review_candidates"] = {k: len(inspect[k]) for k in warnings if k in inspect}
        # These are leads for manual review, e.g. a still title may be intentional.
        if review_data.get("errors") and "review" not in result["issues"]:
            result["issues"].append("review")
    if a.span:
        box = ["--region", *a.region] if a.region else []
        tool("sequence", "study", ["sequence/index.html"], path, "--span", *a.span,
             "--every", 1, *box, "--html", "--out", out/"sequence")
        if a.region:
            sys.path.insert(0, str(tools))
            import study
            try:
                measured = region_scale(study, path, a.span, a.region)
                result["motion"] = measured
                if measured["size_change_pct"] is None:
                    result["issues"].append("inconclusive_tracking")
            except CheckError as exc:
                result["errors"].append(str(exc))
            except Exception as exc:
                result["errors"].append("tracking: " + type(exc).__name__)
    if a.pair:
        tool("pair", "study", ["pair/pair.json", "pair/index.html"], path, other,
             "--pair", *a.pair, "--out", out/"pair")
    if a.listen:
        tool("listen", "listen", ["listen/index.html"], path, "--out", out/"listen")


def main(argv=None):
    a = options(argv)
    report = {"tools": {}, "issues": [], "errors": [],
              "scope": "Machine checks only. Inspect playback, sound, composition and rights separately."}
    written = False
    try:
        studio_dir = None
        if a.studio:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import studio
            py, studio_dir = studio.paths(studio.ROOT)
            if not py.samefile(sys.executable):
                raise CheckError("Use the studio.py screen launcher.")
            studio.integrity(studio.ROOT)
        path = movie(a.movie)
        other = movie(a.other) if a.other else None
        if any(linked(p) for p in (a.out, *a.out.parents)):
            raise CheckError("Choose a new unlinked output directory.")
        a.out.mkdir(exist_ok=False, parents=True)
        written = True
        sources = [path, other] if other else [path]
        report["input_sha256"] = [digest(f) for f in sources]
        meta = report["format"] = probe(path)
        n = report["decoded_frames"] = decode(path)
        if other:
            report["comparison"] = compare(path, meta, other)
        report["issues"].extend(verify(meta, n, a))
        if studio_dir:
            run_tools(a, path, other, report, studio_dir)
        if [digest(f) for f in sources] != report["input_sha256"]:
            report["errors"].append("input_changed_during_check")
    except CheckError as exc:
        report["errors"].append(str(exc))
    except FileExistsError:
        report["errors"].append("Output exists. Choose a new directory.")
    except Exception as exc:
        report["errors"].append(type(exc).__name__ + ": check input, runtime and permissions.")
    code = 2 if report["errors"] else int(bool(report["issues"]))
    report["exit"] = code
    if written:
        try:
            with (a.out/"result.json").open("x", encoding="utf8") as out:
                json.dump(report, out, ensure_ascii=False, allow_nan=False, indent=2)
        except (OSError, ValueError):
            print("Cannot write the complete result. Preserve the folder for inspection.")
            return 2
    print(json.dumps({k: report.get(k) for k in ("decoded_frames", "tools", "issues", "errors", "exit")}))
    return code


if __name__ == "__main__":
    sys.exit(main())
