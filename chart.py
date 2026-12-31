"""Render a paired Orbit JSON result as a standalone SVG. No external assets."""

import json
import math
import sys

from orbit import summarize


def render(runs):
    summary = summarize(runs)
    values = summary["paired_relief_mib"]
    if len(values) > 10 or not all(map(math.isfinite, values)):
        raise ValueError("Expected 1–10 finite pairs")
    scale = 245 / max(1, max(map(abs, values)))
    height = 188 + 42 * len(values)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" '
        f'viewBox="0 0 840 {height}">',
        '<title>Desktop memory relief by workload pair, MiB</title>',
        '<rect width="100%" height="100%" rx="18" fill="#101b2c"/>',
        '<g fill="#e6efff" font-family="sans-serif" font-size="16">',
        '<text x="32" y="42" font-size="24">Desktop memory relief · synthetic sort</text>',
        f'<text x="32" y="75">Median {summary["median_relief_mib"]:+.2f} MiB'
        f' across {len(values)} pairs</text>',
        '<text x="392" y="111" text-anchor="end">More PC memory used</text>',
        '<text x="448" y="111">Less PC memory used</text>',
        f'<path d="M420 120V{height - 56}" stroke="#92a8c9"/>',
    ]
    for number, value in enumerate(values, 1):
        width = abs(value) * scale
        x = 420 if value >= 0 else 420 - width
        color = "#80e0cc" if value >= 0 else "#ffba91"
        y = 92 + number * 42
        svg.extend([
            f'<text x="32" y="{y+15}">Pair {number}</text>',
            f'<rect x="{x:.2f}" y="{y}" width="{width:.2f}" height="20" rx="4" fill="{color}"/>',
            f'<text x="810" y="{y+15}" text-anchor="end">{value:+.2f} MiB</text>',
        ])
    svg.append(f'<text x="32" y="{height-24}">Peak drop in PC MemAvailable '
               'during local run minus remote run</text></g></svg>')
    return "\n".join(svg)


if __name__ == "__main__":
    print(render(json.load(sys.stdin)["runs"]))
