"""Render a short, silent Chinese timing proof. Use studio.py proof --help."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys

ENTRANCE = .4
READ_TIME = .8


def split_line(text):
    parts = text.replace("｜", "|").split("|")
    if not 1 <= len(parts) <= 24 or any(not s.strip() for s in parts):
        raise ValueError("Choose 1–24 nonempty groups separated by |.")
    if any(s.lstrip()[0] in "，。！？、；：,.!?:;）】」》" for s in parts):
        raise ValueError("Attach closing punctuation to the preceding group.")
    if len(text) > 128 or len(text.splitlines()) != 1:
        raise ValueError("Use one short line.")
    return parts


def timing(parts, times, fps, seconds):
    if times is None:
        first = seconds * .08
        last = min(seconds * .66, seconds - ENTRANCE - READ_TIME - 1 / fps)
        times = [first + (last - first) * i / max(1, len(parts) - 1) for i in range(len(parts))]
    if len(times) != len(parts) or not all(math.isfinite(t) and 0 <= t < seconds for t in times):
        raise ValueError("Supply one onset in seconds per group, within the movie.")
    frames = [round(t * fps) for t in times]
    hold = math.ceil(ENTRANCE * fps) + math.ceil(READ_TIME * fps)
    if any(a >= b for a, b in zip(frames, frames[1:])) or frames[-1] + hold > seconds * fps:
        raise ValueError("Separate onsets by a frame and reserve 0.8s AFTER the last entrance.")
    return frames


def groups(run, parts, sk, lt):
    # Shape the unbroken line once. Do not insert whitespace or re-shape
    # individual characters. This also handles repeated phrases.
    start = 0
    for part in parts:
        end = start + len(part)
        path = sk.Path()
        for cluster in run.clusters:
            if start <= cluster.start < end:
                if cluster.start + len(cluster.text) > end:
                    raise ValueError("Group boundary divides a shaping cluster.")
                path.addPath(cluster.path)
        if path.isEmpty():
            raise ValueError("Missing visible ink in a group.")
        yield lt.Ink(path, run.left, run.baseline, run.advance, part, start)
        start = end


def render(opts, parts, frames):
    import skia as sk
    import lettering as lt
    import kinetic
    w, h = 1280, 720
    line = lt.shape(opts.font, "".join(parts), tracking=.014)
    run = line.place(opts.size, w / 2, h / 2, align=.5, center_ink=True)
    if not run.fits((w*.09, h*.11, w*.91, h*.89)):
        raise ValueError("Text exceeds safe area. Shorten the line or reduce --size.")
    inks = list(groups(run, parts, sk, lt))
    face = lt.font_report(opts.font)
    count = opts.seconds * opts.fps
    cue = [{"frame": frame, "action": part} for frame, part in zip(frames, parts)]
    opts.out.mkdir(parents=True, exist_ok=False)
    spec = dict(text=opts.text, family=face.family, size=opts.size, fps=opts.fps,
                seconds=opts.seconds, style=opts.style, cues=cue, audio=False,
                stable_from_frame=frames[-1] + math.ceil(ENTRANCE * opts.fps))
    for name, data in [("timing", spec), ("cues", cue)]:
        (opts.out / (name + ".json")).write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf-8")
    surface = sk.Surface(w, h)
    c = surface.getCanvas()
    target = opts.out / "proof.mp4"
    cmd = ["ffmpeg", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}",
           "-framerate", str(opts.fps), "-i", "-", "-an", "-vf",
           "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "3",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
           "-movflags", "+faststart", str(target)]
    warm, dark = 0xFFFF602C, 0xFF0E1117
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for frame in range(count):
            pulse = opts.style == "pulse"
            c.clear(dark if pulse else 0xFFF5F2EC)
            for j, (ink, start) in enumerate(zip(inks, frames)):
                if frame < start:
                    continue
                t = (frame - start + 1) / opts.fps
                phase = 1 - (1 - min(t / .34, 1)) ** 4
                accent = j == len(inks)-1
                color = (warm if pulse else 0xFFBF3B17) if accent else (0xFFF6F3ED if pulse else dark)
                c.save()
                if pulse:
                    x, y = ink.anchor()
                    bump = math.exp(-((t - .17) / .084) ** 2) if t < ENTRANCE else 0.
                    c.translate(x, y)
                    c.scale(.85 + .15 * phase, .39 + .61 * phase + .19 * bump)
                    c.translate(-x, -y)
                word = kinetic.Word(ink, 0, phase)
                word.draw(c, color, lift=opts.size*(.32 if pulse else .83),
                          mask=not pulse, accent=warm if pulse else None)
                c.restore()
            shot = surface.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
            proc.stdin.write(shot.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Encoder failed.")
    info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-count_frames",
        "-show_entries", "stream=width,height,nb_read_frames", "-of", "json", str(target)]))
    s = info["streams"][0]
    if (s["width"], s["height"], int(s["nb_read_frames"])) != (w, h, count):
        raise ValueError("Decoded proof does not match the plan.")
    print(f"PROOF OK: {target} ({count} frames, silent)")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("studio", type=Path, help=argparse.SUPPRESS)
    p.add_argument("--font", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True, help="New directory")
    p.add_argument("--text", default="这一刻，|代码|登场")
    p.add_argument("--times", type=float, nargs="+", help="Onsets in seconds")
    p.add_argument("--style", choices=("pulse", "lift"), default="pulse")
    p.add_argument("--fps", type=int, choices=(24, 25, 30, 50, 60), default=30)
    p.add_argument("--seconds", type=int, choices=range(2, 11), default=4)
    p.add_argument("--size", type=int, choices=range(20, 301), metavar="PX", default=110)
    opts = p.parse_args()
    sys.path.insert(0, str(opts.studio / "scripts"))
    try:
        parts = split_line(opts.text)
        render(opts, parts, timing(parts, opts.times, opts.fps, opts.seconds))
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
