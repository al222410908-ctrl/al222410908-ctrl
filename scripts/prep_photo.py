#!/usr/bin/env python3
"""Step 3a: Prepare a photo for ASCII conversion.

Removes background, boosts contrast with CLAHE, and composites onto white.
Output: data/prepped.png
"""

import argparse
import sys

import cv2
import numpy as np


RAMP = " .\`:-=+*cs#%@"


def main():
    parser = argparse.ArgumentParser(description="Prepare photo for ASCII art")
    parser.add_argument("input", help="Source photo JPEG file")
    args = parser.parse_args()

    img = cv2.imread(args.input)
    if img is None:
        print(f"Error: cannot read {args.input}", file=sys.stderr)
        sys.exit(1)

    # Remove background
    from rembg import remove
    img_rgba = remove(img)
    img_bgr = cv2.cvtColor(img_rgba, cv2.COLOR_RGBA2BGR)

    # Convert to grayscale
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

    # CLAHE for local contrast
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)

    # Composite onto white
    white = np.ones_like(enhanced) * 255
    result = cv2.divide(enhanced, enhanced, scale=255)

    out_path = "data/prepped.png"
    cv2.imwrite(out_path, result)
    print(f"Saved prepped image to {out_path}")


if __name__ == "__main__":
    main()