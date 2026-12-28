"""Read-only literal checks on selected local copy, HTML and PPTX body text. Python 3.9+."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path, PureWindowsPath
import posixpath
import re
import sys
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

LIMIT = 8_000_000
TEXT = {".txt", ".md", ".srt", ".vtt"}


def clean(value):
    return " ".join(value.split())


class Body(HTMLParser):
    skip = {"script", "style", "template", "noscript", "title", "svg"}
    blocks = set("p article section main div li h1 h2 h3 h4 h5 h6 br tr td th header footer".split())

    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = []

    def handle_starttag(self, tag, attrs):
        if tag in self.skip:
            self.hidden.append(tag)
        if not self.hidden and tag in self.blocks:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if self.hidden and tag == self.hidden[-1]:
            self.hidden.pop()
        if not self.hidden and tag in self.blocks:
            self.parts.append("\n")

    def handle_data(self, text):
        if not self.hidden:
            self.parts.append(text)


def slide_text(file, number):
    with ZipFile(file) as z:
        budget = 32_000_000

        def xml(path):
            nonlocal budget
            size = z.getinfo(path).file_size
            budget -= size
            if size > LIMIT or budget < 0:
                raise ValueError("PPTX text budget exceeded")
            raw = z.read(path)
            if b"<!DOCTYPE" in raw or b"<!ENTITY" in raw or b"\x00" in raw:
                raise ValueError("Unexpected XML declarations or encoding")
            return ET.fromstring(raw)

        deck = xml("ppt/presentation.xml")
        rels = xml("ppt/_rels/presentation.xml.rels")
        targets = {r.attrib["Id"]: r.attrib["Target"] for r in rels
                   if r.get("Type", "").endswith("/slide") and r.get("TargetMode") != "External"}
        slides = deck.findall("./{*}sldIdLst/{*}sldId")
        if not slides or (number is not None and not 1 <= number <= len(slides)):
            raise ValueError("Missing slide")
        for item in slides if number is None else [slides[number - 1]]:
            key = next((v for k, v in item.attrib.items() if k.endswith("}id")), None)
            target = posixpath.normpath(posixpath.join("ppt", targets[key])).lstrip("/")
            if not target.startswith("ppt/slides/") or not target.endswith(".xml"):
                raise ValueError("Unrecognized slide target")
            for paragraph in xml(target).findall(".//{*}p"):
                yield "".join(t.text or "" for t in paragraph.iterfind(".//{*}t"))


def read_text(base, entry):
    raw = entry.get("file")
    if not isinstance(raw, str) or not raw.strip() or ":" in raw or PureWindowsPath(raw).anchor:
        raise ValueError("Expected a relative file path")
    rel = Path(raw)
    if ".." in rel.parts or rel.is_absolute():
        raise ValueError("Outside the project")
    path = base / rel
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError("Expected a regular project file")
    slide = entry.get("slide")
    if "slide" in entry and (type(slide) is not int or slide < 1):
        raise ValueError("Choose a slide number starting at 1")
    ext = path.suffix.lower()
    if ext == ".pptx":
        lines = slide_text(path, slide)
    else:
        if slide is not None or path.stat().st_size > LIMIT or ext not in TEXT | {".htm", ".html"}:
            raise ValueError("Unsupported target")
        data = path.read_text("utf-8-sig")
        if ext == ".srt" or ext == ".vtt":
            lines = []
            for block in re.split(r"\n\s*\n", data):
                rows = block.splitlines()
                for idx, row in enumerate(rows[:2]):
                    if "-->" in row:
                        lines.extend(rows[idx + 1:])
                        break
        elif ext in TEXT:
            lines = data.splitlines()
        else:
            html = Body()
            html.feed(data)
            html.close()
            lines = "".join(html.parts).splitlines()
    result = [clean(line) for line in lines if line.strip()]
    if not result:
        raise ValueError("No body copy")
    return result


def terms(data, key):
    values = data.get(key, [])
    if not isinstance(values, list) or any(not isinstance(s, str) or not clean(s) for s in values):
        raise ValueError("Checks must be non-empty strings in an array")
    return [clean(s) for s in values]


def present(value, lines):
    # Keep literal phrases intact. Exclude a numeric suffix/prefix of another number.
    pattern = re.escape(value)
    if value[0].isdecimal():
        pattern = r"(?<!\d)(?<!\d[.,])" + pattern
    if value[-1].isdecimal():
        pattern += r"(?!\d|[.,]\d)"
    test = re.compile(pattern)
    return any(test.search(line) for line in lines)


def check(path):
    path = path.resolve(strict=True)
    if not path.is_file() or path.stat().st_size > 1_000_000:
        raise ValueError("Invalid manifest")
    data = json.loads(path.read_text("utf-8-sig"))
    if not isinstance(data, dict) or set(data) - {"targets", "require", "forbid"}:
        raise ValueError("Invalid keys")
    targets = data.get("targets")
    if not isinstance(targets, list) or not 1 <= len(targets) <= 80:
        raise ValueError("Provide targets")
    ids, issues = set(), []
    for item in targets:
        if not isinstance(item, dict) or set(item) - {"id", "file", "require", "forbid", "slide"}:
            raise ValueError("Invalid target")
        label = item.get("id")
        if not isinstance(label, str) or not re.fullmatch(r"[\w.-]{1,48}", label) or label in ids:
            raise ValueError("Provide distinct short labels")
        ids.add(label)
        needed, banned = [terms(data, key) + terms(item, key) for key in ("require", "forbid")]
        if not (needed or banned) or set(needed) & set(banned):
            raise ValueError("Empty or conflicting checks")
        lines = read_text(path.parent, item)
        for what, phrases in [("require", needed), ("forbid", banned)]:
            for j, phrase in enumerate(phrases, 1):
                if present(phrase, lines) != (what == "require"):
                    issues.append((label, what, j))
    return len(ids), issues


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", type=Path)
    try:
        count, issues = check(p.parse_args().manifest)
    except (OSError, ValueError, KeyError, RuntimeError, BadZipFile, ET.ParseError, OverflowError) as exc:
        print("Input error (" + type(exc).__name__ +
              "). Check manifest, project paths, file format, required terms and slide order.", file=sys.stderr)
        return 2
    for label, name, number in issues:
        print(f"{label} {name} #{number}")
    print(f"{count} sources checked. {len(issues)} literal mismatches. Inspect meaning and visuals separately.")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
