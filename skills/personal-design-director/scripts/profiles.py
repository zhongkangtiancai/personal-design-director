"""Locate compatible, existing profiles without modifying or probing package contents."""
from pathlib import Path

RELEASE = "3.4.0"
COMPATIBLE = ("3.3.0", "3.2.0")


def profile(name, home=None):
    if name not in ("office", "video", "web", "motion", "studio"):
        raise ValueError("Unknown profile")
    base = (home or Path.home()) / ".personal-design-director"
    fresh = base / RELEASE / name
    for version in (RELEASE, *COMPATIBLE):
        candidate = base / version / name
        for part in (base, candidate.parent, candidate):
            if part.is_symlink() or getattr(part, "is_junction", lambda: False)():
                raise ValueError("Unexpected linked profile")
        if candidate.exists():
            if not candidate.is_dir():
                raise ValueError("Expected a profile directory")
            return candidate
    return fresh
