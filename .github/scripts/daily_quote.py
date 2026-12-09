"""Write the quote of the day into README.md between the QUOTE:START and QUOTE:END markers.

The quote is picked by day number, so it changes once a day and the same day always gives the
same quote (re-running the workflow does not create a new commit).
"""

import datetime
import html
import pathlib
import re
import sys

QUOTES = [
    ("Clear is better than clever.", "Rob Pike"),
    ("A little copying is better than a little dependency.", "Rob Pike"),
    ("Don't communicate by sharing memory; share memory by communicating.", "Rob Pike"),
    ("Simplicity is prerequisite for reliability.", "Edsger W. Dijkstra"),
    ("Testing shows the presence, not the absence of bugs.", "Edsger W. Dijkstra"),
    ("Premature optimization is the root of all evil.", "Donald Knuth"),
    ("Talk is cheap. Show me the code.", "Linus Torvalds"),
    (
        "Bad programmers worry about the code. Good programmers worry about data structures "
        "and their relationships.",
        "Linus Torvalds",
    ),
    (
        "Programs must be written for people to read, and only incidentally for machines to execute.",
        "Harold Abelson",
    ),
    (
        "Any fool can write code that a computer can understand. Good programmers write code "
        "that humans can understand.",
        "Martin Fowler",
    ),
    ("Make it work, make it right, make it fast.", "Kent Beck"),
    (
        "There are only two hard things in Computer Science: cache invalidation and naming things.",
        "Phil Karlton",
    ),
    (
        "Debugging is twice as hard as writing the code in the first place. Therefore, if you "
        "write the code as cleverly as possible, you are, by definition, not smart enough to debug it.",
        "Brian Kernighan",
    ),
    ("Controlling complexity is the essence of computer programming.", "Brian Kernighan"),
    ("Simple things should be simple, complex things should be possible.", "Alan Kay"),
    ("The best way to predict the future is to invent it.", "Alan Kay"),
    ("The function of good software is to make the complex appear to be simple.", "Grady Booch"),
    ("Adding manpower to a late software project makes it later.", "Fred Brooks"),
    ("Code is like humor. When you have to explain it, it's bad.", "Cory House"),
    ("Deleted code is debugged code.", "Jeff Sickel"),
    (
        "Perfection is achieved not when there is nothing more to add, but when there is nothing "
        "left to take away.",
        "Antoine de Saint-Exupéry",
    ),
    ("Beautiful is better than ugly. Explicit is better than implicit.", "Tim Peters, The Zen of Python"),
    ("Errors should never pass silently. Unless explicitly silenced.", "Tim Peters, The Zen of Python"),
    ("Readability counts.", "Tim Peters, The Zen of Python"),
    (
        "Measuring programming progress by lines of code is like measuring aircraft building "
        "progress by weight.",
        "Bill Gates",
    ),
]

PATTERN = re.compile(r"(<!-- QUOTE:START[^>]*-->\n).*?(\n<!-- QUOTE:END -->)", re.S)


def main(path: str) -> None:
    readme = pathlib.Path(path)
    text, author = QUOTES[datetime.date.today().toordinal() % len(QUOTES)]
    block = f'<p align="center"><samp>"{html.escape(text)}"<br />— {html.escape(author)}</samp></p>'
    content = readme.read_text(encoding="utf-8")
    updated, count = PATTERN.subn(lambda m: m.group(1) + block + m.group(2), content)
    if count != 1:
        sys.exit(f"Expected one QUOTE block in {path}, found {count}")
    readme.write_text(updated, encoding="utf-8")
    print(f"Quote: {text} — {author}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "README.md")
