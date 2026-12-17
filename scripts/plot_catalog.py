"""Build reproducible SVG charts for the GitHub README."""
from collections import Counter
from html import escape
from math import cos, pi, sin
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "backend/app/data"
DEST = ROOT / "docs/assets"
FONT = "system-ui, sans-serif"
INK = "#17362b"
MUTED = "#486053"
GREEN = "#287052"
ORANGE = "#ce592b"


def label(x, y, value, *, size=15, color=INK, attrs=""):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {attrs}>'
        f"{escape(str(value))}</text>"
    )


def frame(width, height, title, description, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        'role="img" aria-labelledby="title desc">'
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>'
        f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="19" '
        'fill="#f8faf6" stroke="#d1ded2"/>'
        f'<g font-family="{FONT}">{body}</g></svg>\n'
    )


def category_chart(schemes, labels):
    counts = Counter(category for row in schemes for category in row["categories"])
    entries = sorted(counts.items(), key=lambda row: (-row[1], row[0]))
    parts = [label(24, 43, "Schemes by category", size=25, attrs='font-weight="700"'),
             label(24, 70, "Number of entries tagged in each category", size=14, color=MUTED)]
    for step in range(0, 101, 25):
        x = 210 + step * 4.45
        parts += [f'<path d="M{x} 113v{len(entries)*26}" stroke="#d6e1d5"/>',
                  label(x, 104, step, size=12, color=MUTED, attrs='text-anchor="middle"')]
    for index, (key, count) in enumerate(entries):
        text = labels[key]["en"]
        y = 121 + index * 26
        x = 210 + count * 4.45
        parts += [label(24, y + 13, text, size=13),
                  f'<rect x="210" y="{y}" width="{count*4.45:.2f}" height="17" rx="4" '
                  f'fill="{ORANGE if index == 0 else GREEN}"/>',
                  label(x + 9, y + 13, count, size=13, attrs='font-weight="650"')]
    height = 151 + len(entries) * 26
    parts.append(label(24, height - 19, "Entries can belong to more than one category.", size=13, color=MUTED))
    description = "; ".join(f"{labels[key]['en']}: {count}" for key, count in entries)
    return frame(700, height, "Schemes by category", description, "".join(parts))


def coverage_chart(schemes):
    counts = Counter(row["level"] for row in schemes)
    total = sum(counts.values())
    parts = [label(24, 43, "Central and state coverage", size=25, attrs='font-weight="700"'),
             label(24, 70, f"{total} catalog entries", size=14, color=MUTED)]
    angle = -pi / 2
    for index, (key, title, color) in enumerate(
        [("central", "Central schemes", GREEN), ("state", "State schemes", ORANGE)]
    ):
        value = counts[key]
        next_angle = angle + 2 * pi * value / total
        first = (151 + 88*cos(angle), 183 + 88*sin(angle))
        last = (151 + 88*cos(next_angle), 183 + 88*sin(next_angle))
        parts.append(
            f'<path d="M151 183 L{first[0]:.2f} {first[1]:.2f} '
            f'A88 88 0 {int(value / total > 0.5)} 1 {last[0]:.2f} {last[1]:.2f} Z" '
            f'fill="{color}" stroke="#f8faf6" stroke-width="2"/>'
        )
        row = 157 + index * 43
        parts += [f'<rect x="287" y="{row-14}" width="18" height="18" rx="4" fill="{color}"/>',
                  label(316, row, title, size=17),
                  label(545, row, f"{value}  /  {value/total:.0%}", size=17,
                        attrs='text-anchor="end" font-weight="700"')]
        angle = next_angle
    return frame(700, 292, "Central and state coverage", f"Central: {counts['central']}, state: {counts['state']}.", "".join(parts))


def main():
    schemes = json.loads((DATA / "schemes.json").read_text(encoding="utf-8"))
    labels = json.loads((DATA / "categories.json").read_text(encoding="utf-8"))
    DEST.mkdir(parents=True, exist_ok=True)
    (DEST / "catalog-by-category.svg").write_text(category_chart(schemes, labels), encoding="utf-8")
    (DEST / "catalog-by-level.svg").write_text(coverage_chart(schemes), encoding="utf-8")


if __name__ == "__main__":
    main()
