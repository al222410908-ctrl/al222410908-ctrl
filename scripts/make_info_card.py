#!/usr/bin/env python3
"""Step 4: Build the neofetch info card SVG.

Hand-authors a small SVG that looks like neofetch output:
title bar, colored key/value rows — Now, Prev, Stack, Highlights.

STATIC=1 env var emits a frozen frame for local Quick Look previews.
Output: info-card.svg
"""

import os
import sys

try:
    import svgwrite
except ImportError:
    print("svgwrite not installed", file=sys.stderr)
    sys.exit(1)


def main():
    static = os.environ.get("STATIC") == "1"
    width = 490
    height = 200

    svg = svgwrite(out=f"info-card.svg", size=(f"{width}px", f"{height}px"), viewBox=f"0 0 {width} {height}")

    # Title bar
    svg.add(svg.rect(("0", "0"), (width, 35), fill="#1e293b"))
    svg.add(svg.text("Alan Alcántara", insert=(10, 20), fill="#fff", font_size="14", font_family="Fira Code, monospace"))
    svg.add(svg.text("Full Stack & Mobile Developer", insert=(10, 38), fill="#a0aec0", font_size="11", font_family="Fira Code, monospace"))

    # Stats rows with fade-in animation
    stats = [
        ("Now", "Active"),
        ("Prev", "Last month"),
        ("Stack", "FastAPI · React · TypeScript"),
        ("Highlights", "Contribution graph"),
    ]
    colors = ["#3b82f6", "#10b981", "#8b5cf6", "#f59e0b"]

    y_start = 60
    row_h = 26

    for i, (label, value) in enumerate(stats):
        y = y_start + i * row_h
        # Row background
        svg.add(svg.rect((10, y), (width - 20, row_h - 4), fill="#0f172a"))
        # Color accent bar
        svg.add(svg.rect((10, y + 2), (8, row_h - 8), fill=colors[i]))
        # Label
        txt_label = svg.text(label, insert=(20, y + 18), fill="#94a3b8", font_size="12", font_family="Fira Code, monospace")
        # Value
        txt_val = svg.text(value, insert=(140, y + 18), fill="#f1f5f9", font_size="12", font_family="Fira Code, monospace")

        # Fade-in animation - animate opacity
        if not static:
            animate = svg.animate(attributeName="opacity", values="0;1", keyTimes="0;1", dur="0.5s", begin=f"{i * 0.1}s", fill="freeze")
            txt_label.add(animate)
            txt_val.add(animate.copy())

    if static:
        # Set all to opacity 1 for frozen frame
        pass  # already at 1 by default

    svg.save()
    print(f"Saved info card SVG to info-card.svg")


if __name__ == "__main__":
    main()