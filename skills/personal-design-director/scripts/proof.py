"""Render a short, silent single-line timing proof. Use studio.py proof --help."""
import argparse
import json
import math
import re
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
    if len(text) > 128 or any(ord(c) < 32 or c in "\u0085\u2028\u2029" for c in text):
        raise ValueError("Use one short line.")
    return parts


def timing(parts, times, fps, seconds, *, style="lift", hold=READ_TIME, entrance=ENTRANCE):
    if not math.isfinite(hold) or hold <= 0 or not math.isfinite(entrance) or entrance < 0:
        raise ValueError("Use a positive final hold and a valid entrance duration.")
    if style in ("cut", "static"):
        entrance = 0
    reserve = math.ceil(entrance * fps) + math.ceil(hold * fps)
    end = seconds * fps - reserve
    if end < 0:
        raise ValueError("The requested reading time exceeds the clip.")
    if style == "static":
        if times is not None:
            raise ValueError("A still has no timed reveals. Omit --times.")
        return [0] * len(parts)
    if times is None:
        if end < len(parts) - 1:
            raise ValueError("Choose fewer groups or allow more time.")
        last = min(max(len(parts) - 1, round(seconds * fps * .66)), end)
        first = min(round(seconds * fps * .08), last - len(parts) + 1)
        times = [(first + (last - first) * i / max(1, len(parts)-1)) / fps for i in range(len(parts))]
    if len(times) != len(parts) or not all(math.isfinite(t) and 0 <= t < seconds for t in times):
        raise ValueError("Supply one onset in seconds per group, within the movie.")
    frames = [round(t * fps) for t in times]
    if any(a >= b for a, b in zip(frames, frames[1:])) or frames[-1] > end:
        raise ValueError("Separate onsets by a frame and leave --hold seconds AFTER entrance.")
    return frames


def rgb(value):
    if not re.fullmatch(r"#?[A-Fa-f0-9]{6}", value):
        raise argparse.ArgumentTypeError("Use six hex digits, e.g. #242424.")
    return "#" + value.lstrip("#").upper()


def argb(value):
    return 0xFF000000 | int(value[1:], 16)


def arguments(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("studio", type=Path, help=argparse.SUPPRESS)
    p.add_argument("--font", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True, help="New directory")
    p.add_argument("--text", required=True, help="One line. Separate groups with |")
    p.add_argument("--times", type=float, nargs="+", help="Onsets in seconds")
    p.add_argument("--style", choices=("cut", "static", "lift", "pulse"), default="cut")
    p.add_argument("--fps", type=int, choices=(24, 25, 30, 50, 60), default=30)
    p.add_argument("--seconds", type=int, choices=range(1, 16), default=4)
    p.add_argument("--hold", type=float, default=READ_TIME, help="Minimum final reading time")
    p.add_argument("--entrance", type=float, help="Seconds for lift or pulse (default 0.4)")
    p.add_argument("--size", type=int, choices=range(12, 601), metavar="PX", help="Default: fit line")
    p.add_argument("--width", type=int, default=1280)
    p.add_argument("--height", type=int, default=720)
    p.add_argument("--background", type=rgb, default="#FFFFFF")
    p.add_argument("--foreground", type=rgb, default="#191919")
    p.add_argument("--accent", type=rgb, help="Optional emphasis color, independent of movement")
    p.add_argument("--accent-group", type=int, help="1-based group, defaults to last if accented")
    opts = p.parse_args(argv)
    if not all(128 <= n <= 3840 and n % 2 == 0 for n in (opts.width, opts.height)):
        p.error("Use even dimensions in 128..3840 px.")
    if opts.width * opts.height > 3840 * 2160:
        p.error("Proof area exceeds 4K.")
    if opts.background in (opts.foreground, opts.accent):
        p.error("Text color cannot equal the background.")
    if opts.style in ("cut", "static"):
        if opts.entrance is not None:
            p.error("Choose lift or pulse for --entrance.")
        opts.entrance = 0
    elif opts.entrance is None:
        opts.entrance = ENTRANCE
    elif not 1 / opts.fps <= opts.entrance <= opts.seconds:
        p.error("Entrance must last at least one frame and fit within the movie.")
    parts = split_line(opts.text)
    if opts.accent and opts.accent_group is None:
        opts.accent_group = len(parts)
    if opts.accent_group is not None and (not opts.accent or not 1 <= opts.accent_group <= len(parts)):
        p.error("Specify --accent and a valid 1-based --accent-group.")
    frames = timing(parts, opts.times, opts.fps, opts.seconds, style=opts.style,
                    entrance=opts.entrance, hold=opts.hold)
    return opts, parts, frames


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
    w, h = opts.width, opts.height
    line = lt.shape(opts.font, "".join(parts), tracking=.014)
    bounds = (w*.09, h*.11, w*.91, h*.89)
    sizes = [opts.size] if opts.size else range(min(600, round(h*.15)), 11, -1)
    for size in sizes:
        run = line.place(size, w/2, h/2, align=.5, center_ink=True)
        if run.fits(bounds):
            break
    else:
        raise ValueError("Text exceeds safe area. Shorten the line or reduce --size.")
    inks = list(groups(run, parts, sk, lt))
    face = lt.font_report(opts.font)
    count = opts.seconds * opts.fps
    cue = [{"frame": frame, "action": part} for frame, part in zip(frames, parts)]
    opts.out.mkdir(parents=True, exist_ok=False)
    spec = dict(text=opts.text, family=face.family, size=size, fps=opts.fps,
                width=w, height=h, seconds=opts.seconds, style=opts.style, cues=cue, audio=False,
                entrance=opts.entrance, hold=opts.hold, foreground=opts.foreground,
                background=opts.background, accent=opts.accent, accent_group=opts.accent_group,
                stable_from_frame=frames[-1] + math.ceil(opts.entrance * opts.fps))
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
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for frame in range(count):
            c.clear(argb(opts.background))
            for j, (ink, start) in enumerate(zip(inks, frames), 1):
                if frame < start:
                    continue
                u = min(1., (frame - start + 1) / (opts.entrance * opts.fps)) if opts.entrance else 1.
                phase = 1 - (1 - min(u / .85, 1)) ** 4
                color = argb(opts.accent if j == opts.accent_group else opts.foreground)
                c.save()
                if opts.style == "pulse" and u < 1:
                    x, y = ink.anchor()
                    bump = math.exp(-((u - .425) / .21) ** 2)
                    c.translate(x, y)
                    c.scale(.85 + .15 * phase, .39 + .61 * phase + .19 * bump)
                    c.translate(-x, -y)
                word = kinetic.Word(ink, 0, phase)
                word.draw(c, color, lift=size*(.83 if opts.style == "lift" else .32),
                          mask=opts.style == "lift" and u < 1)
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
    try:
        opts, parts, frames = arguments()
        sys.path.insert(0, str(opts.studio / "scripts"))
        render(opts, parts, frames)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        sys.exit(f"Cannot render proof: {exc}")


if __name__ == "__main__":
    main()
