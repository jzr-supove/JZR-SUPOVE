"""Write the newest posts from the jzr.uz blog feed into README.md between the BLOG:START and
BLOG:END markers.

Usage: latest_posts.py [README.md] [count]
"""

import email.utils
import pathlib
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

FEED = "https://jzr.uz/blog/rss.xml"
# Posts in these categories stay on the blog only (the profile lists technical writing).
EXCLUDED_CATEGORIES = {"Games"}
PATTERN = re.compile(r"(<!-- BLOG:START[^>]*-->\n)(?:.*?\n)?(<!-- BLOG:END -->)", re.S)


def fetch_posts(count: int) -> list[dict]:
    request = urllib.request.Request(FEED, headers={"User-Agent": "profile-readme"})
    with urllib.request.urlopen(request, timeout=30) as response:
        root = ET.fromstring(response.read())
    posts = []
    for item in root.iter("item"):
        published = email.utils.parsedate_to_datetime(item.findtext("pubDate"))
        category = (item.findtext("category") or "").strip()
        if category in EXCLUDED_CATEGORIES:
            continue
        posts.append(
            {
                "title": item.findtext("title").strip(),
                "link": item.findtext("link").strip(),
                "category": category,
                "published": published,
            }
        )
    if not posts:
        sys.exit(f"No posts found in {FEED}")
    return sorted(posts, key=lambda p: p["published"], reverse=True)[:count]


def markdown_line(post: dict) -> str:
    title = re.sub(r"([\[\]])", r"\\\1", post["title"])
    date = f"{post['published']:%b} {post['published'].day}, {post['published']:%Y}"
    meta = " · ".join(part for part in (post["category"], date) if part)
    return f"- [**{title}**]({post['link']}) <sub>{meta}</sub>"


def main(path: str, count: int) -> None:
    readme = pathlib.Path(path)
    block = "\n".join(markdown_line(post) for post in fetch_posts(count))
    content = readme.read_text(encoding="utf-8")
    updated, replaced = PATTERN.subn(lambda m: m.group(1) + block + "\n" + m.group(2), content)
    if replaced != 1:
        sys.exit(f"Expected one BLOG block in {path}, found {replaced}")
    readme.write_text(updated, encoding="utf-8")
    print(block)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "README.md", int(sys.argv[2]) if len(sys.argv) > 2 else 5)
