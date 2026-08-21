#!/usr/bin/env python3
"""Step 3b: Convert prepped image to self-typing ASCII SVG.

Each row fades in via a horizontal clip-animate, staggered top-to-bottom.
Output: avi-ascii.svg
"""

import svgwrite


RAMP = " .\`:-=+*cs#%@"


def char_for_brightness(b):
    idx = min(int(b / 255 * (len(RAMP) - 1)), len(RAMP) - 1)
    return RAMP[idx]


def main():
    img_path = "data/prepped.png"
    out_path = "avi-ascii.svg"

    import cv2
    import numpy as np

    img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        print(f"Error: cannot read {img_path}", file=sys.stderr)
        sys.exit(1)

    h, w = img.shape
    cols = 100
    scale = cols / w
    new_w = int(w * scale)
    new_h = int(h * scale)

    resized = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)

    char_w = 8
    char_h = 14
    dw = cols * char_w
    rows = max(1, int(new_h / char_h))

    svg = svgwrite(out_path, size=(f"{dw}px", f"{rows * char_h}px"), viewBox=f"0 0 {dw} {rows * char_h}")

    # Define clip paths for each row with animation
    defs = svg.defs
    clip_starts = []
    for y in range(rows):
        clip_id = f"clip-{y}"
        defs.add(svg.clipPath(id=clip_id))
        defs[clip_id].add(svg.rect(("0", "0"), (dw, char_h))))
        animate = svg.animate(
            attributeName="x2",
            from_="0",
            to=str(dw),
            dur="0.12s",
            begin=f"{y * 0.12}s",
            fill="freeze",
        )
        defs[clip_id].add(animate)
        clip_starts.append(y * 0.12)

    # Add text characters clipped per row
    for y in range(rows):
        for x in range(cols):
            sx = int(x * (new_w / cols))
            sy = int(y * (new_h / rows))
            if sy < new_h and sx < new_w:
                brightness = int(resized[sy, sx])
                ch = char_for_brightness(brightness)
            else:
                ch = " "

            x_pos = x * char_w
            y_pos = y * char_h + char_h / 3

            txt = svg.text(ch, insert=(x_pos, y_pos), fill="#888")
            txt.set("clip-path", f"url(#clip-{y})")
            svg.add(txt)

    svg.close()
    print(f"Saved ASCII SVG to {out_path}")


if __name__ == "__main__":
    main()