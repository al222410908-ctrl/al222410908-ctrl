#!/usr/bin/env python3
"""Step 5a: Fetch real contribution data from GitHub.

Scrapes the public contributions HTML page (no token needed) and writes
data/contributions.json with raw days plus derived stats.
"""

import json
import re
import sys
from datetime import datetime

import bs4
import requests


USERNAME = "al222410908-ctrl"  # will be overridden


def fetch_contributions_page(username):
    url = f"https://github.com/users/{username}/contributions"
    resp = requests.get(url, headers={"Accept": "text/html"})
    resp.raise_for_status()
    return resp.text


def parse_contributions(html):
    soup = bs4.BeautifulSoup(html, "html.parser")

    # Find the contribution calendar table
    cal = soup.find("svg")
    if not cal:
        print("Error: no SVG calendar found", file=sys.stderr)
        sys.exit(1)

    # Get all day cells
    cells = cal.select("g .js-calendar-graph-day .js-calendar-graph-day-tooltip")
    # Actually, let's find the rect elements directly
    rects = cal.select("rect[data-date]")

    days = []
    for rect in rects:
        date_str = rect["data-date"]
        title = rect.get("title", "")
        # Determine fill color from style or class
        style = rect.get("style", "")
        if "background-color" in style:
            # Parse rgb or rgba
            m = re.search(r"background-color:\s*rgba?\((\d+),\s*(\d+),\s*(\d+)", style)
            if m:
                r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
                # Simple mapping to levels
                brightness = (r + g + b) / 3
                if brightness < 50:
                    level = 5
                elif brightness < 100:
                    level = 4
                elif brightness < 150:
                    level = 3
                elif brightness < 200:
                    level = 2
                else:
                    level = 1
            else:
                level = 1
        else:
            level = 1

        days.append({
            "date": date_str,
            "level": level,
        })

    # Calculate stats
    # ... streak calculation, etc.
    # For now, just count total cells with level > 0
    total = sum(1 for d in days if d["level"] > 0)

    # Determine last year range
    now = datetime.now()
    # Find earliest and latest dates
    dates = [d["date"] for d in days]
    if dates:
        earliest = min(dates)
        latest = max(dates)
    else:
        earliest = latest = None

    stats = {
        "total_contributions": total,
        "earliest_date": earliest,
        "latest_date": latest,
        "num_days": len(days),
    }

    return days, stats


def main():
    import os

    username = os.environ.get("GITHUB_USER", "al222410908-ctrl")
    USERNAME = username

    html = fetch_contributions_page(username)
    days, stats = parse_contributions(html)

    # Write data file
    with open("data/contributions.json", "w") as f:
        json.dump({"days": days, "stats": stats}, f, indent=2)

    print(f"Fetched {len(days)} contribution days")
    print(f"Stats: {stats}")


if __name__ == "__main__":
    main()