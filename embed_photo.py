#!/usr/bin/env python3
"""Embed any real photo as a dark emerald-duotone scan inside banner.svg.

Usage:
    pip install pillow
    python embed_photo.py my-photo.jpg
"""
import base64
import io
import sys
from pathlib import Path
from PIL import Image, ImageOps, ImageEnhance


def main() -> None:
    photo_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("my-photo.jpg")
    svg_path = Path("banner.svg")

    if not photo_path.exists():
        raise FileNotFoundError(f"Photo not found: {photo_path}")
    if not svg_path.exists():
        raise FileNotFoundError(f"SVG not found: {svg_path}")

    img = Image.open(photo_path).convert("RGB")
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = max(0, (h - side) // 4)
    crop = img.crop((left, top, left + side, top + side)).resize(
        (218, 218), Image.Resampling.LANCZOS
    )

    gray = ImageOps.grayscale(crop)
    gray = ImageEnhance.Contrast(gray).enhance(1.35)
    duotone = ImageOps.colorize(gray, black="#040d09", white="#7ef7b4")

    buf = io.BytesIO()
    duotone.save(buf, format="JPEG", quality=85)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    tag = (
        f'<image href="data:image/jpeg;base64,{b64}" '
        'x="30" y="58" width="218" height="218" opacity="0.62" '
        'preserveAspectRatio="xMidYMid slice"/>'
    )

    svg = svg_path.read_text(encoding="utf-8")
    marker = "<!-- PHOTO_SLOT -->"
    if marker not in svg:
        raise ValueError(
            f"Marker {marker!r} not found in {svg_path} (already embedded?)"
        )

    svg_path.write_text(svg.replace(marker, tag, 1), encoding="utf-8")
    print(f"Done. Embedded forensic duotone from {photo_path} into {svg_path}")


if __name__ == "__main__":
    main()
