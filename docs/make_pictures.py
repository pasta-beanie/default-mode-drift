"""Draws the README pictures: python3 docs/make_pictures.py    (needs Chrome; set CHROME if it is not found)

day.png runs the real scheduling code over a made-up working day. daydreams.png is drawn from example/sample-run.jsonl.
Colours follow the usual fMRI convention: warm for task activity, blue for the default mode."""
import html
import json
import math
import os
import random
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import drift  # noqa: E402

CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
INK, SOFT, LINE, PAPER, TASK, REST = "#14202e", "#51606f", "#cfd7de", "#f6f8fa", "#cf4a12", "#1d5bd0"
CSS = f"""
* {{ margin: 0; box-sizing: border-box }}
body {{ background: {PAPER}; color: {INK}; font-family: "Avenir Next", "Helvetica Neue", Arial, sans-serif; overflow: hidden }}
.page {{ position: relative; overflow: hidden }}
svg {{ display: block; font-family: inherit }}
"""


def shoot(body, width, height, out):
    with tempfile.TemporaryDirectory() as d:
        page = Path(d, "p.html")
        page.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style>"
                        f'<div class=page style="width:{width}px;height:{height}px">{body}</div>', encoding="utf-8")
        subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", f"--window-size={width},{height}",
                        "--force-device-scale-factor=1", f"--screenshot={out}", page.as_uri()], check=True, capture_output=True)


def simulated_day():
    """A made-up day of work, and what the real gate (drift.held_back) decides every 30 minutes."""
    rng, start = random.Random(4), datetime(2026, 1, 15).timestamp()
    work = []
    for a, b in ((8.6, 10.4), (11.3, 13.0), (14.4, 17.2), (20.2, 21.6)):
        t = a
        while t < b:
            work.append(t)
            t += rng.uniform(0.02, 0.16)
    cfg, data = dict(drift.DEFAULTS, enabled=True), []
    for tick in range(48):
        hour = tick / 2 + 1 / 6
        last = max([w for w in work if w <= hour], default=-3)
        if drift.held_back(data, cfg, start + hour * 3600, start + last * 3600) is None:
            data.append({"t": start + hour * 3600, "hour": hour})
    return work, [r["hour"] for r in data]


def day_chart(w, h, size=20):
    """Work above the line, daydreams below it."""
    work, dreams = simulated_day()
    x = lambda hour: 10 + hour / 24 * (w - 20)
    mid, top = h * .56, h * .10
    out = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    level, points = 0.0, []
    for i in range(24 * 60 + 1):
        near = sum(abs(t - i / 60) < .12 for t in work)
        goal = min(1, near / 3)
        level += (goal - level) * (.12 if goal > level else .3)
        points.append((x(i / 60), level))
    up = " ".join(f"{a:.1f},{mid - 3 - v * (mid - top):.1f}" for a, v in points)
    down = " ".join(f"{a:.1f},{mid + 3 + (1 - v) * h * .16:.1f}" for a, v in points)
    out.append(f'<polygon points="{x(0)},{mid - 3} {up} {x(24)},{mid - 3}" fill="{TASK}"/>')
    out.append(f'<polygon points="{x(0)},{mid + 3} {down} {x(24)},{mid + 3}" fill="{REST}" opacity=".22"/>')
    for d in dreams:
        out.append(f'<line x1="{x(d)}" y1="{mid + 3}" x2="{x(d)}" y2="{mid + h * .22}" stroke="{REST}" stroke-width="3"/>'
                   f'<circle cx="{x(d)}" cy="{mid + h * .22}" r="{min(size * .5, w / 48 * .42)}" fill="{REST}"/>')
    for hour in range(0, 25, 6):
        anchor = "start" if hour == 0 else "end" if hour == 24 else "middle"
        out.append(f'<text x="{x(hour)}" y="{h - 8}" font-size="{size}" fill="{SOFT}" text-anchor="{anchor}">{hour:02d}:00</text>')
    out.append(f'<text x="{x(0)}" y="{mid - 16}" font-size="{size * 1.15}" font-weight="600" fill="{TASK}">work</text>'
               f'<text x="{x(0)}" y="{mid + h * .33}" font-size="{size * 1.15}" font-weight="600" fill="{REST}">'
               "daydreams</text></svg>")
    return "".join(out), len(dreams)


MAPPING = (
    ("Quiet during tasks", "These regions turn down while you work towards a goal. (Raichle 2001)",
     "Any recent work blocks a daydream."),
    ("Active at rest", "With no task to do, the network stays busy. (Raichle 2001)",
     "20 quiet minutes, and it may wander."),
    ("Joins distant ideas", "Stimulating the network made people's ideas less original. (Bartoli 2024, 13 patients)",
     "Pairs two open questions and asks how they could connect."),
    ("Most of it fades", "A design choice of mine, not a finding.",
     "Unvoted daydreams expire after 24 hours."),
)


def mapping(size, gap, cols="1fr 1fr"):
    cells = "".join(
        f'<div style="border-top:2px solid {INK};padding-top:{gap * .5}px;display:grid;grid-template-columns:{cols};'
        f'column-gap:{size * 1.6}px"><div style="grid-column:1/-1;font-size:{size * 1.35}px;font-weight:700;'
        f'margin-bottom:{gap * .25}px">{a}</div>'
        f'<div style="font-size:{size}px;line-height:1.35;color:{SOFT}">{b}</div>'
        f'<div style="font-size:{size}px;line-height:1.35;color:{REST};font-weight:600">{c}</div></div>' for a, b, c in MAPPING)
    return (f'<div style="display:grid;grid-template-columns:{cols};column-gap:{size * 1.6}px;font-size:{size}px;font-weight:700;'
            f'margin-bottom:{gap * .6}px"><div>In the brain</div><div style="color:{REST}">In the software</div></div>'
            f'<div style="display:grid;gap:{gap}px">{cells}</div>')


def sample():
    return [json.loads(x) for x in (REPO / "example" / "sample-run.jsonl").read_text(encoding="utf-8").splitlines()]


def ring(w, h, lit, size=21):
    """The example loops, and the pairs drift chose in the sample run. The lit pair is the one quoted beside it."""
    names = sorted(drift.loops(REPO / "example"))
    at = {n: (w / 2 + w * .25 * math.cos(math.tau * i / len(names) - math.pi / 2),
              h / 2 + h * .36 * math.sin(math.tau * i / len(names) - math.pi / 2)) for i, n in enumerate(names)}
    out = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    for r in sorted(sample(), key=lambda r: r["id"] == lit):
        (ax, ay), (bx, by) = (at[n] for n in r["loops"])
        on = r["id"] == lit
        out.append(f'<line x1="{ax}" y1="{ay}" x2="{bx}" y2="{by}" stroke="{REST}" stroke-width="{6 if on else 2}" '
                   f'opacity="{1 if on else .45}"/>')
    chosen = next(r for r in sample() if r["id"] == lit)["loops"]
    for n, (px, py) in at.items():
        side = 0 if abs(px - w / 2) < 5 else 1 if px > w / 2 else -1     # side labels point outwards, clear of the lines
        tx, ty = (px + side * size, py + size * .35) if side else (px, py + (size * 1.9 if py > h / 2 else -size))
        out.append(f'<circle cx="{px}" cy="{py}" r="{size * .55}" fill="{REST if n in chosen else INK}"/>'
                   f'<text x="{tx}" y="{ty}" font-size="{size}" font-weight="600" fill="{INK}" '
                   f'text-anchor="{("end", "middle", "start")[side + 1]}">{n.replace("-", " ")}</text>')
    return "".join(out) + "</svg>"


def quote(ref):
    return html.escape(next(r for r in sample() if r["id"] == ref)["text"])


def main():
    docs = REPO / "docs"
    chart, count = day_chart(1440, 470)
    shoot(f'<div style="padding:72px 80px"><div style="font-size:78px;font-weight:700;letter-spacing:-.02em">Default Mode Drift</div>'
          f'<div style="font-size:32px;color:{SOFT};margin:10px 0 34px">Software that daydreams about your open questions when you stop working.</div>'
          f'{chart}<div style="font-size:20px;color:{SOFT};margin-top:18px">A made-up day, run through the real scheduling code: '
          f'{count} daydreams, none of them during work.</div></div>', 1600, 830, docs / "day.png")
    shoot(f'<div style="padding:64px 80px">{mapping(25, 30)}</div>', 1600, 760, docs / "brain-to-software.png")
    shoot(f'<div style="display:grid;grid-template-columns:820px 1fr;padding:50px 80px 50px 20px;align-items:center;height:100%">'
          f'{ring(820, 640, "xhkp")}<div><div style="font-size:24px;font-weight:600;color:{REST};margin-bottom:20px">'
          f'slime routes + sync metronomes</div><div style="font-size:30px;line-height:1.42">{quote("xhkp")}</div></div></div>',
          1600, 740, docs / "daydreams.png")


if __name__ == "__main__":
    main()
