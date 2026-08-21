#!/usr/bin/env python3
"""Step 5b: Render the contribution heatmap SVG.

Renders JSON from fetch_contributions.py as the classic 53-week × 7-day
calendar of rounded colored boxes using GitHub's green ramp.

Output: contrib-heatmap.svg
"""

import json
import sys

try:
    import svgwrite
except ImportError:
    print("svgwrite not installed", file=sys.stderr)
    sys.exit(1)

PALETTE = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353", "#69f0a0"]


def level_to_color(level):
    # level 0 = darkest, level 5 = brightest (neon top)
    if level <= 0:
        return PALETTE[0]
    idx = min(level, 5)
    return PALETTE[idx]


def main():
    with open("data/contributions.json") as f:
        data = json.load(f)

    days = data["days"]
    stats = data.get("stats", {})

    # Determine date range
    from datetime import datetime, timedelta

    # Parse dates and find the 53-week grid
    dates = []
    for d in days:
        dt = datetime.strptime(d["date"], "%Y-%m-%d")
        dates.append(dt)

    if not dates:
        print("No contribution data", file=sys.stderr)
        sys.exit(1)

    min_date = min(dates)
    max_date = max(dates)

    # GitHub's calendar is 53 weeks × 7 days, starting on Sunday
    # Find a Monday-start or Sunday-start grid
    # GitHub uses Sunday as first day of week
    # Let's align to Sunday

    # Calculate the grid dimensions
    # We'll create a 53-week × 7-day grid
    weeks = 53
    days_per_week = 7

    # Sunday-first: find which Sunday min_date falls on
    # Python weekday(): Monday=0, Sunday=6
    # We want Sunday-first, so adjust
    sunday_week_start = min_date - timedelta(days=(min_date.weekday() + 1) % 7)  # previous Sunday

    # Build the grid: rows = weeks, cols = 7
    # Each cell corresponds to a date
    grid = [[0 for _ in range(days_per_week)] for _ in range(weeks)]

    for d in dates:
        # Week number from start
        week_offset = (d - sunday_week_start).days // 7
        if week_offset < 0 or week_offset >= weeks:
            continue
        # Day of week: Sunday=0, Monday=1, ..., Saturday=6
        day_of_week = (d - sunday_week_start).days % 7
        # Find the level for this date
        level = 0
        for day_data in days:
            if day_data["date"] == d.isoformat():
                level = day_data.get("level", 0)
                break
        grid[week_offset][day_of_week] = level

    # Cell sizes
    cell_w = 12
    cell_h = 12
    margin_left = 40
    margin_top = 40
    width = margin_left + weeks * cell_w
    height = margin_top + days_per_week * cell_h

    svg = svgwrite(out="contrib-heatmap.svg", size=(f"{width}px", f"{height}px"), viewBox=f"0 0 {width} {height}")

    # Legend
    legend_y = 20
    svg.add(svg.text("Legend:", insert=(margin_left, legend_y), fill="#888", font_size="10"))
    for i, color in enumerate(PALETTE):
        legend_x = margin_left + 20 + i * 30
        svg.add(svg.rect((legend_x, legend_y - 4), (12, 12), fill=color))
        svg.add(svg.text(str(i), insert=(legend_x + 18, legend_y), fill="#888", font_size="10"))
    svg.add(svg.text("0 = no commits", insert=(margin_left + 20, legend_y + 16), fill="#888", font_size="10"))

    # Stats footer
    total = stats.get("total_contributions", 0)
    svg.add(svg.text(f"{total} contributions in the last year", insert=(margin_left, height - 10), fill="#888", font_size="10"))

    # Draw grid cells
    for row in range(weeks):
        for col in range(days_per_week):
            level = grid[row][col]
            color = level_to_color(level)
            x = margin_left + col * cell_w
            y = margin_top + row * cell_h
            # Only draw if within date range (skip early/late weeks)
            # Simple approach: draw all, GitHub does same
            svg.add(svg.rect((x + 0.5, y + 0.5), (cell_w - 1, cell_h - 1), fill=color, rx=2, ry=2))

    svg.save()
    print("Saved contrib-heatmap.svg")


def main_cli():
    main()


if __name__ == "__main__":
    main_cli()