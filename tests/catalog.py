"""Check cover search and layout without downloading previews or an actual catalog."""
import json
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory

tool = Path("skills/personal-design-director/scripts/cases.mjs").resolve()


def run(*args):
    p = sp.run(["node", "--experimental-strip-types", tool, root, "board", *args],
               stdout=sp.PIPE, stderr=sp.PIPE)
    return json.loads(p.stdout) if p.returncode == 0 else None


with TemporaryDirectory(dir=".") as tmp:
    root = Path(tmp).resolve()
    poster = root / "web/catalog/covers/a1.jpg"
    poster.parent.mkdir(parents=True)
    sp.run(["ffmpeg", "-nostdin", "-v", "error", "-n", "-f", "lavfi", "-i",
            "color=s=160x240:c=orange", "-frames:v", "1", "-update", "1", poster], check=True)
    entries = [{"id": f"t{i}", "title": f"Trial {i}", "collection": "moment", "role": "shape",
                "ratio": "2:3", "tags": ["arc"] + (["compare"] if i < 4 else []),
                "posterUrl": "/web/catalog/covers/a1.jpg"} for i in range(8)]
    entries.insert(0, {**entries[0], "id": "missing", "posterUrl": "/web/catalog/covers/b2.jpg"})
    (root/"template-catalog.ts").write_text("export const libraryTemplates = " +
                                            json.dumps(entries) + ";\n", "utf8")
    for query, n, dim in [("t1", 1, "384x240"), ("对照", 4, "1152x480"), ("弧线", 6, "1152x480")]:
        path = root/f"board-{n}.jpg"
        report = run(query, path, "moment", "2:3")
        cells = report["cells"]
        assert len(cells) == n and "no playback" in report["scope"]
        assert all((t["row"], t["column"]) == (i//3+1, i%3+1) for i, t in enumerate(cells))
        assert not any(t["id"] == "missing" for t in cells)
        saved = path.read_bytes()
        assert run(query, path) is None and path.read_bytes() == saved
        size = sp.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=width,height",
                                "-of", "csv=s=x:p=0", path])
        assert size.strip().decode() == dim
    for query, ratio in [("nosuchthing", "all"), ("弧线", "16:9"), ("missing", "all")]:
        assert run(query, root/"no.jpg", "moment", ratio) is None and not (root/"no.jpg").exists()
print("Local catalog: 1 / 4 / 6 covers, filters, missing covers and existing output OK.")
