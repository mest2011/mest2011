#!/usr/bin/env python3
"""Gera o gráfico de contribuições dos últimos 90 dias em SVG, nas cores do Mest Tech.

Uso:
  gh api graphql -f query='query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}' \
    -f login=mest2011 | python3 scripts/activity.py > assets/activity.svg
"""
import datetime
import json
import math
import sys

DAYS = 90
W, H = 1000, 320
LEFT, RIGHT, TOP, BOTTOM = 56, 28, 70, 50
NIGHT, PAPER, PAPER_DIM, COPPER, LINE = "#0f1d26", "#eee6d4", "#b3ad9f", "#c46f38", "#2b4250"
FONT = "'Courier New', Courier, monospace"


def nice_step(top):
    for step in (1, 2, 5, 10, 20, 25, 50, 100, 200, 500):
        if top / step <= 5:
            return step
    return 1000


def main():
    data = json.load(sys.stdin)
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]][-DAYS:]
    counts = [d["contributionCount"] for d in days]
    total = sum(counts)
    step = nice_step(max(counts) or 1)
    ymax = max(step, math.ceil((max(counts) or 1) / step) * step)
    pw, ph = W - LEFT - RIGHT, H - TOP - BOTTOM

    def x(i):
        return LEFT + pw * i / (len(days) - 1)

    def y(v):
        return TOP + ph * (1 - v / ymax)

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="Contribuições no GitHub nos últimos {DAYS} dias: {total}">',
        "<defs>",
        '<pattern id="dither" width="6" height="6" patternUnits="userSpaceOnUse">'
        f'<rect width="3" height="3" fill="{COPPER}"/><rect x="3" y="3" width="3" height="3" fill="{COPPER}"/></pattern>',
        "</defs>",
        f'<rect width="{W}" height="{H}" fill="{NIGHT}"/>',
        f'<text x="{LEFT}" y="38" fill="{PAPER}" font-family="{FONT}" font-size="19" font-weight="bold">'
        f"&gt; contribuições, últimos {DAYS} dias</text>",
        f'<text x="{W - RIGHT}" y="38" fill="{COPPER}" font-family="{FONT}" font-size="17" font-weight="bold" '
        f'text-anchor="end">{total} no período</text>',
    ]
    v = 0
    while v <= ymax:
        yy = y(v)
        out.append(f'<line x1="{LEFT}" x2="{W - RIGHT}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{LINE}" stroke-dasharray="3 3"/>')
        out.append(f'<text x="{LEFT - 10}" y="{yy + 4:.1f}" fill="{PAPER_DIM}" font-family="{FONT}" font-size="12" text-anchor="end">{v}</text>')
        v += step
    for i in range(0, len(days), 15):
        d = datetime.date.fromisoformat(days[i]["date"])
        out.append(f'<text x="{x(i):.1f}" y="{H - BOTTOM + 22}" fill="{PAPER_DIM}" font-family="{FONT}" font-size="12" '
                   f'text-anchor="middle">{d:%d/%m}</text>')
    pts = " ".join(f"{x(i):.1f},{y(c):.1f}" for i, c in enumerate(counts))
    out.append(f'<path d="M{x(0):.1f},{y(0):.1f} L{pts} L{x(len(days) - 1):.1f},{y(0):.1f} Z" fill="url(#dither)" opacity="0.45"/>')
    out.append(f'<polyline points="{pts}" fill="none" stroke="{COPPER}" stroke-width="3" stroke-linejoin="round"/>')
    for i, c in enumerate(counts):
        if c:
            out.append(f'<rect x="{x(i) - 3:.1f}" y="{y(c) - 3:.1f}" width="6" height="6" fill="{PAPER}"/>')
    today = datetime.date.today()
    out.append(f'<text x="{W - RIGHT}" y="{H - 10}" fill="{PAPER_DIM}" font-family="{FONT}" font-size="11" '
               f'text-anchor="end">atualizado em {today:%d/%m/%Y}</text>')
    out.append("</svg>")
    print("\n".join(out))


if __name__ == "__main__":
    main()
