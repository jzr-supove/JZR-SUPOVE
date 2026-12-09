"""Render the version and star badges for the featured projects table into assets/badges/.

shields.io badges cannot be bold and its large style spaces out every character ("2 6"), so these
are drawn here instead: bold text, normal spacing, 28px tall to match the rest of the README.

Usage: project_badges.py <output dir>   (GH_TOKEN is used for the GitHub API if set)
Icons in badge-icons/ are from Simple Icons (CC0).
"""

import json
import os
import pathlib
import re
import sys
import urllib.request
from xml.sax.saxutils import escape

OWNER = "jzr-supove"
# repo, registry, package name
PROJECTS = [
    ("cheapgen", "npm", "cheapgen"),
    ("jzr-tools", "pypi", "jzr-tools"),
    ("aiogramx", "pypi", "aiogramx"),
    ("FlipCache", "pypi", "flipcache"),
]

HEIGHT = 28
FONT_SIZE = 12
PAD = 10
ICON = 14
GAP = 6
FONT = "Verdana, 'DejaVu Sans', 'Segoe UI', sans-serif"
# Approximate Verdana Bold advance widths (em), used to size the badge. The text is centered
# in its slot, so a narrower fallback font only adds a little padding around it.
CHAR_EM = {**{d: 0.711 for d in "0123456789"}, ".": 0.363, "v": 0.652, "k": 0.665, "M": 0.906}

STAR_PATH = (
    "M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97"
    ".719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194"
    "L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"
)
ICON_DIR = pathlib.Path(__file__).with_name("badge-icons")

STYLES = {
    # registry: (background, icon file, icon color)
    "npm": ("#CB3837", "npm.svg", "#FFFFFF"),
    "pypi": ("#3775A9", "python.svg", "#FFD43B"),
}
STARS_STYLE = ("#30363D", "#FACC15")


def fetch_json(url: str, token: str | None = None) -> dict:
    headers = {"Accept": "application/json", "User-Agent": "profile-badges"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return json.load(r)


def latest_version(registry: str, package: str) -> str:
    if registry == "pypi":
        return fetch_json(f"https://pypi.org/pypi/{package}/json")["info"]["version"]
    if registry == "npm":
        return fetch_json(f"https://registry.npmjs.org/{package}/latest")["version"]
    raise ValueError(registry)


def stars(repo: str, token: str | None) -> int:
    return fetch_json(f"https://api.github.com/repos/{OWNER}/{repo}", token)["stargazers_count"]


def metric(n: int) -> str:
    """Same short form shields.io uses: 999, 1.2k, 10k, 1.5M."""
    for limit, suffix in ((1_000_000, "M"), (1_000, "k")):
        if n >= limit:
            value = n / limit
            text = f"{value:.1f}" if value < 10 else f"{round(value)}"
            return text.removesuffix(".0") + suffix
    return str(n)


def text_width(text: str) -> float:
    return round(sum(CHAR_EM.get(c, 0.70) for c in text) * FONT_SIZE, 1)


def icon_paths(svg_file: str) -> str:
    return " ".join(re.findall(r' d="([^"]+)"', (ICON_DIR / svg_file).read_text()))


def badge(text: str, background: str, icon_d: str, icon_viewbox: float, icon_color: str, label: str) -> str:
    tw = text_width(text)
    width = PAD + ICON + GAP + tw + PAD
    scale = ICON / icon_viewbox
    icon_y = (HEIGHT - ICON) / 2
    text_x = PAD + ICON + GAP
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:g}" height="{HEIGHT}" '
        f'viewBox="0 0 {width:g} {HEIGHT}" role="img" aria-label="{escape(label)}">'
        f"<title>{escape(label)}</title>"
        f'<rect width="{width:g}" height="{HEIGHT}" fill="{background}"/>'
        f'<path transform="translate({PAD} {icon_y:g}) scale({scale:g})" fill="{icon_color}" d="{icon_d}"/>'
        f'<text x="{text_x + tw / 2:g}" y="{HEIGHT / 2 + FONT_SIZE * 0.36:g}" text-anchor="middle" '
        f'fill="#FFFFFF" font-family="{FONT}" font-size="{FONT_SIZE}" font-weight="700">'
        f"{escape(text)}</text></svg>\n"
    )


def main(out_dir: str) -> None:
    token = os.environ.get("GH_TOKEN")
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for repo, registry, package in PROJECTS:
        version = latest_version(registry, package)
        background, icon_file, icon_color = STYLES[registry]
        (out / f"{repo}-version.svg").write_text(
            badge(f"v{version}", background, icon_paths(icon_file), 24, icon_color, f"{registry} v{version}")
        )
        count = stars(repo, token)
        star_bg, star_color = STARS_STYLE
        (out / f"{repo}-stars.svg").write_text(
            badge(metric(count), star_bg, STAR_PATH, 16, star_color, f"{count} stars")
        )
        print(f"{repo}: v{version}, {count} stars")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "assets/badges")
