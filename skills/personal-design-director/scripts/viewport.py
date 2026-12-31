"""Capture trusted local HTML at specific CSS widths with Playwright. No server or profile."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit, unquote

ORIGIN = "https://preview.invalid"
MIME = {".html": "text/html; charset=utf-8", ".htm": "text/html; charset=utf-8",
        ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8",
        ".mjs": "text/javascript; charset=utf-8", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".png": "image/png", ".svg": "image/svg+xml", ".webp": "image/webp", ".gif": "image/gif",
        ".woff": "font/woff", ".woff2": "font/woff2", ".ttf": "font/ttf", ".otf": "font/otf"}
METRICS = """() => {
    const root = document.documentElement;
    const images = Array.from(document.images).filter(img => img.currentSrc || img.src);
    const text = Array.from(document.querySelectorAll("h1,h2,h3,h4,p,button,label,li,td,th"));
    const clipping = text.filter(el => {
        const cs = getComputedStyle(el);
        return el.clientWidth && el.clientHeight &&
          ((["hidden","clip"].includes(cs.overflowX) && el.scrollWidth > el.clientWidth + 1) ||
           (["hidden","clip"].includes(cs.overflowY) && el.scrollHeight > el.clientHeight + 1));
    });
    return {
        policy_blocks: window.__previewPolicyBlocks,
        overflow_px: Math.max(0, root.scrollWidth - root.clientWidth),
        clipped_text_candidates: clipping.length,
        failed_images: images.filter(img => img.complete && !img.naturalWidth).length,
        pending_images: images.filter(img => !img.complete).length,
        failed_fonts: Array.from(document.fonts).filter(f => f.status === "error").length
    }
}"""


def linked(p):
    return str(p).startswith(("//", "\\\\")) or any(
        v.is_symlink() or getattr(v, "is_junction", lambda: False)() for v in (p, *p.parents))


def load_files(page, assets):
    if linked(page) or page.suffix.lower() not in (".html", ".htm") or not page.is_file():
        raise ValueError("Expected a local HTML file")
    base = page.resolve().parent
    result = {"/": (page.read_bytes(), MIME[page.suffix.lower()])}
    for name in assets:
        part = Path(name)
        if not part.parts or part.anchor or ".." in part.parts or ":" in name or "\\" in name:
            raise ValueError("Use a relative path with forward slashes")
        p = base / part
        ext = p.suffix.lower()
        if (ext not in MIME or ext in (".html", ".htm") or linked(p)
                or not p.is_file() or base not in p.resolve().parents):
            raise ValueError("Unsupported local asset")
        result["/" + part.as_posix()] = p.read_bytes(), MIME[ext]
    return result


def capture(browser, files, folder, width, height, reduced):
    context = browser.new_context(viewport={"width": width, "height": height},
                                  device_scale_factor=1, offline=True, accept_downloads=False,
                                  reduced_motion="reduce" if reduced else "no-preference",
                                  service_workers="block")
    counters = {"unavailable_resources": 0, "script_errors": 0, "dialogs": 0}

    def handle(route):
        req = route.request
        url = urlsplit(req.url)
        key = unquote(url.path)
        if (req.method == "GET" and url.scheme == "https" and url.netloc == "preview.invalid"
                and key in files):
            blob, mime = files[key]
            route.fulfill(status=200, content_type=mime, body=blob,
                          headers={"Content-Security-Policy": "default-src 'self' data: 'unsafe-inline'; "
                                   "connect-src 'none'; frame-src 'none'; object-src 'none'; "
                                   "base-uri 'none'; form-action 'none'"})
        else:
            counters["unavailable_resources"] += 1
            route.abort()

    def notice(key):
        counters[key] += 1

    def dialog(d):
        notice("dialogs")
        d.dismiss()

    try:
        context.route("**/*", handle)
        page = context.new_page()
        page.set_default_timeout(15000)
        page.add_init_script("""window.__previewPolicyBlocks = 0;
            window.addEventListener('securitypolicyviolation', () => window.__previewPolicyBlocks++);""")
        page.on("pageerror", lambda _: notice("script_errors"))
        page.on("dialog", dialog)
        page.goto(ORIGIN + "/", wait_until="load")
        page.evaluate("() => Promise.race([document.fonts.ready, new Promise(r=>setTimeout(r,3000))])")
        page.evaluate("() => new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))")
        if page.url.split("#")[0] != ORIGIN + "/":
            raise ValueError("Unexpected navigation")
        metrics = page.evaluate(METRICS)
        image = page.screenshot(type="png", full_page=False)
        name = f"{width}x{height}.png"
        with (folder/name).open("xb") as out:
            out.write(image)
        return {"width": width, "height": height, "file": name, "metrics": {**metrics, **counters}}
    finally:
        context.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("page", type=Path, help="Trusted static local page")
    p.add_argument("--asset", action="append", default=[], help="One permitted relative asset per option")
    p.add_argument("--out", required=True, type=Path, help="Fresh private directory")
    p.add_argument("--widths", type=int, nargs="+", default=[360, 768, 1440])
    p.add_argument("--height", type=int, default=900)
    p.add_argument("--reduced-motion", action="store_true")
    a = p.parse_args()
    if (len(a.widths) > 12 or len(set(a.widths)) != len(a.widths)
            or any(not 240 <= n <= 4096 for n in [a.height, *a.widths])):
        p.error("Use up to 12 different widths, all dimensions 240 to 4096 CSS px.")
    try:
        files = load_files(a.page, a.asset)
        if linked(a.out):
            raise ValueError("Unexpected linked output")
        from playwright.sync_api import sync_playwright
        a.out.mkdir(parents=True, exist_ok=False)
        report = {"scope": "Offline first viewport, no interaction or device test.",
                  "reduced_motion": a.reduced_motion, "asset_count": len(files)-1,
                  "html_sha256": hashlib.sha256(files["/"][0]).hexdigest(), "captures": []}
        with sync_playwright() as api:
            browser = api.chromium.launch(headless=True, args=["--disable-background-networking"])
            try:
                for width in a.widths:
                    row = capture(browser, files, a.out, width, a.height, a.reduced_motion)
                    report["captures"].append(row)
            finally:
                browser.close()
        code = int(any(any(x["metrics"].values()) for x in report["captures"]))
        report["exit"] = code
        with (a.out/"result.json").open("x", encoding="utf8") as out:
            json.dump(report, out, indent=2)
        print(json.dumps({"captures": report["captures"], "exit": code}))
        return code
    except ImportError:
        print("Use studio.py viewport or an existing Playwright Python environment.")
    except FileExistsError:
        print("Output exists. Choose a fresh directory.")
    except Exception as error:
        print(type(error).__name__ + ": check local inputs, browser, permissions and output.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
