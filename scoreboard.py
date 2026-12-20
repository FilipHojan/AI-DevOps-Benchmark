"""Render confirmed scores independently of the final 900-point results."""
import csv
from html import escape

TECH = (
    ("Terraform", "#eae4ff", "#5936ac"),
    ("YAML · Compose", "#dceeff", "#075c9f"),
    ("Bash", "#d9f6ec", "#096a51"),
)


def saved_score(folder, group, case):
    """Return confirmed and final points from a single first-attempt card."""
    path = folder / f"{case}.review.csv"
    if not path.is_file():
        return "", ""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        cards = list(csv.DictReader(stream, delimiter=";"))
    if len(cards) != 1:
        raise ValueError(f"{path}: oczekiwano jednej oceny")
    card = cards[0]
    if (card["grupa"], card["test"], card["proba"]) != (group, case, "1"):
        raise ValueError(f"{path}: niezgodna grupa, zadanie lub próba")
    partial = card["potwierdzone"]
    final = card["punkty_100"]
    if final and not partial:
        partial = final
    if partial and not 0 <= int(partial) <= 100:
        raise ValueError(f"{path}: wynik poza zakresem 0–100")
    if final and int(final) != int(partial):
        raise ValueError(f"{path}: niespójny wynik końcowy")
    return (int(partial) if partial else "", int(final) if final else "")


def subtotal(values):
    return sum(values) if all(x != "" for x in values) else ""


def technology_table(groups, matrix):
    rows = []
    for tech, (name, _, _) in enumerate(TECH, 1):
        values = [subtotal([matrix[g, f"{task}.{tech}"] for task in range(1, 4)])
                  for g in groups]
        rows.append([name, *values])
    rows.append(["Razem", *(subtotal(col) for col in zip(*(row[1:] for row in rows)))])
    return rows


def render_table(labels, rows):
    """Static SVG with labels and color bands, readable in both GitHub themes."""
    width = 330 + 228 * len(labels)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="400" '
        f'viewBox="0 0 {width} 400" role="img" aria-labelledby="title">',
        '<title id="title">Potwierdzone punkty według technologii</title>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]

    def box(x, y, w, h, color, radius=0):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
                     f'rx="{radius}" fill="{color}"/>')

    def label(x, y, value, size, color, weight=400, align="start"):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                     f'font-weight="{weight}" text-anchor="{align}">{escape(str(value))}</text>')

    white, ink = "#ffffff", "#14253b"
    box(0, 0, width, 400, ink, 18)
    label(30, 45, "Potwierdzone punkty", 29, white, 700)
    label(width - 30, 43, "3 zadania na technologię  /  300 pkt", 18, "#c8d8ec", 400, "end")
    label(32, 99, "Technologia", 20, "#c8d8ec", 700)
    centers = [436 + 228 * i for i in range(len(labels))]
    for x, name in zip(centers, labels):
        label(x, 99, name, 21, white, 700, "middle")
    for i, (row, (_, bg, fg)) in enumerate(zip(rows, TECH)):
        y = 116 + 64 * i
        box(16, y, width - 32, 60, bg, 8)
        box(32, y + 15, 6, 30, fg, 3)
        label(54, y + 38, row[0], 23, fg, 700)
        for x, value in zip(centers, row[1:]):
            label(x, y + 39, value if value != "" else "—", 26, ink, 700, "middle")
    label(32, 359, "Razem", 25, white, 700)
    label(32, 383, "maksymalnie 900 pkt", 16, "#c8d8ec")
    for x, value in zip(centers, rows[-1][1:]):
        label(x, 370, value if value != "" else "—", 34, white, 700, "middle")
    return "\n".join([*parts, "</g>", "</svg>", ""])
