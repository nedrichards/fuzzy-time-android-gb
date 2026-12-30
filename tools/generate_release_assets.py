#!/usr/bin/env python3
"""Derive picker/store images from committed, device-rendered screenshots."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SCREENSHOTS = ROOT / 'release-assets/screenshots'


def write_asset(image, path, check):
    if not check:
        image.save(path)
        return
    with Image.open(path) as committed:
        if (committed.format != 'PNG' or committed.mode != image.mode
                or committed.size != image.size or committed.tobytes() != image.tobytes()):
            raise SystemExit(f'{path.relative_to(ROOT)} is stale. Run tools/generate_release_assets.py.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Check committed PNG pixels')
    args = parser.parse_args()
    # Screenshots are captured sources, never redrawn with substitute fonts.
    with Image.open(SCREENSHOTS / 'default.png') as source:
        assert source.width == source.height, 'Use a square watch-face capture'
        face = source.convert('RGB')
    write_asset(face.resize((450, 450), Image.Resampling.LANCZOS),
                ROOT / 'watchface/src/main/res/drawable/preview.png', args.check)
    # The actual circular face fills the icon; no branding or device frame.
    icon = face.resize((512, 512), Image.Resampling.LANCZOS).convert('RGBA')
    mask = Image.new('L', (512, 512))
    ImageDraw.Draw(mask).ellipse((0, 0, 511, 511), fill=255)
    icon.putalpha(mask)
    write_asset(icon, ROOT / 'release-assets/icon-512.png', args.check)
    for name in ('range-complication.png', 'arvo.png'):
        with Image.open(SCREENSHOTS / name) as source:
            assert source.width == source.height


if __name__ == '__main__':
    main()
