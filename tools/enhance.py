#!/usr/bin/env python3
"""Turns the raw Velvosoft media photos into professional website images.

- "studio" shots: the product is cut out with Apple Vision (tools/cutout.swift),
  colour-corrected and placed on a clean gradient background with a soft shadow.
- "photo" shots: real scenes (store shelves, stacks) get white balance, levels,
  contrast and sharpening, then are cropped and resized.

Usage: python3 tools/enhance.py "/path/to/Velvosoft media"
Requires macOS 14+ (Vision), Pillow, numpy, scipy.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "real"
CUTOUT_SRC = ROOT / "tools" / "cutout.swift"
CUTOUT_BIN = Path(tempfile.gettempdir()) / "velvosoft-cutout"
MEDIA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Documents" / "Velvosoft media"
TMP = Path(tempfile.mkdtemp(prefix="vs-enh-"))


def src(stamp):
    """Media files are WhatsApp exports named by timestamp, e.g. '2.39.02 AM (3)'."""
    p = MEDIA / f"WhatsApp Image 2026-11-30 at {stamp}.jpeg"
    if not p.exists():
        raise FileNotFoundError(p)
    return p


# ------------------------------------------------------------------ colour work
def white_balance(img, strength=0.7):
    """Grey-world white balance using the brighter pixels, blended for a natural look."""
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    lum = a.mean(axis=2)
    sel = lum > np.percentile(lum, 70)
    if sel.sum() < 100:
        return img
    means = a[sel].mean(axis=0)
    gain = means.mean() / np.maximum(means, 1)
    gain = 1 + (gain - 1) * strength
    a = np.clip(a * gain, 0, 255)
    return Image.fromarray(a.astype(np.uint8))


def levels(img, mask=None, lo_pct=0.6, hi_pct=99.4, white=250, black=6):
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    lum = a.mean(axis=2)
    vals = lum[mask] if mask is not None else lum
    lo, hi = np.percentile(vals, lo_pct), np.percentile(vals, hi_pct)
    if hi - lo < 30:
        return img
    a = (a - lo) / (hi - lo) * (white - black) + black
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def polish(img, mask=None, sat=1.08, contrast=1.06, sharpen=80, wb=0.7):
    rgb = white_balance(img.convert("RGB"), wb)
    rgb = levels(rgb, mask)
    rgb = ImageEnhance.Contrast(rgb).enhance(contrast)
    rgb = ImageEnhance.Color(rgb).enhance(sat)
    # gentle local contrast ("clarity") + detail sharpening
    rgb = rgb.filter(ImageFilter.UnsharpMask(radius=18, percent=18, threshold=0))
    rgb = rgb.filter(ImageFilter.UnsharpMask(radius=1.6, percent=sharpen, threshold=2))
    return rgb


# ------------------------------------------------------------------ cut-outs
def ensure_cutout_tool():
    if not CUTOUT_BIN.exists():
        subprocess.run(["swiftc", "-O", str(CUTOUT_SRC), "-o", str(CUTOUT_BIN)], check=True)


def cutout(path, instance="all", crop=None):
    """Returns an RGBA image of the subject, tightly cropped, colour-polished."""
    ensure_cutout_tool()
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if crop:
        w, h = img.size
        img = img.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    tmp_in, tmp_out = TMP / "in.png", TMP / "out.png"
    img.save(tmp_in)
    subprocess.run([str(CUTOUT_BIN), str(tmp_in), str(tmp_out), str(instance)], check=True, capture_output=True)
    cut = Image.open(tmp_out).convert("RGBA")
    alpha = cut.getchannel("A")
    # Clean the alpha edge: slight erode + feather to remove background halos.
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    mask = np.asarray(alpha) > 128
    rgb = polish(cut.convert("RGB"), mask=mask)
    out = Image.merge("RGBA", (*rgb.split(), alpha))
    return out.crop(out.getbbox())


# ------------------------------------------------------------------ backgrounds
def gradient_bg(w, h, top=(246, 250, 253), bottom=(226, 237, 246), glow=True):
    y = np.linspace(0, 1, h)[:, None, None]
    a = np.array(top, np.float32) * (1 - y) + np.array(bottom, np.float32) * y
    a = np.repeat(a, w, axis=1)
    if glow:
        yy, xx = np.mgrid[0:h, 0:w]
        d = np.sqrt(((xx - w * 0.5) / (w * 0.55)) ** 2 + ((yy - h * 0.42) / (h * 0.5)) ** 2)
        a = a + (np.clip(1 - d, 0, 1) ** 2 * 14)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def shadow_for(subject, canvas_size, pos, strength=0.28):
    """Soft contact shadow under the subject's base."""
    W, H = canvas_size
    layer = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(layer)
    x, y = pos
    sw, sh = subject.size
    cx, base = x + sw / 2, y + sh
    ew, eh = sw * 0.92, max(14, sh * 0.06)
    d.ellipse([cx - ew / 2, base - eh / 2, cx + ew / 2, base + eh / 2], fill=int(255 * strength))
    layer = layer.filter(ImageFilter.GaussianBlur(max(10, sw * 0.04)))
    # tighter, darker core right at the base
    core = Image.new("L", (W, H), 0)
    ImageDraw.Draw(core).ellipse([cx - ew * 0.38, base - eh * 0.3, cx + ew * 0.38, base + eh * 0.3], fill=int(255 * strength * 1.2))
    core = core.filter(ImageFilter.GaussianBlur(6))
    layer = Image.fromarray(np.maximum(np.asarray(layer), np.asarray(core)))
    sh_img = Image.new("RGBA", (W, H), (20, 45, 70, 0))
    sh_img.putalpha(layer)
    return sh_img


def place(canvas, subject, box_w, box_h, cx, base_y):
    """Scales subject to fit box (w,h), centred on cx, sitting on base_y."""
    s = min(box_w / subject.width, box_h / subject.height)
    sub = subject.resize((max(1, int(subject.width * s)), max(1, int(subject.height * s))), Image.LANCZOS)
    x, y = int(cx - sub.width / 2), int(base_y - sub.height)
    canvas.alpha_composite(shadow_for(sub, canvas.size, (x, y)))
    canvas.alpha_composite(sub, (x, y))
    return canvas


def studio(subject, size=(1000, 1000), fill=0.78, base=0.9, bg=None):
    W, H = size
    canvas = bg.copy() if bg is not None else gradient_bg(W, H)
    return place(canvas, subject, W * fill, H * fill, W / 2, H * base)


def group(subjects, size, layout, bg=None):
    """layout: list of (box_w, box_h, cx, base_y) as fractions of canvas size, drawn in order."""
    W, H = size
    canvas = bg.copy() if bg is not None else gradient_bg(W, H)
    for sub, (bw, bh, cx, by) in zip(subjects, layout):
        place(canvas, sub, W * bw, H * bh, W * cx, H * by)
    return canvas


# ------------------------------------------------------------------ photos
def photo(path, size=None, crop=None, sat=1.1):
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if crop:
        w, h = img.size
        img = img.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    img = polish(img, sat=sat, contrast=1.05, sharpen=70, wb=0.5)
    if size:
        img = ImageOps.fit(img, size, Image.LANCZOS, centering=(0.5, 0.5))
    img.thumbnail((1400, 1400), Image.LANCZOS)
    return img


def save(img, name, q=84):
    OUT.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT / f"{name}.jpg", "JPEG", quality=q, optimize=True, progressive=True)
    print("wrote", name)


# ------------------------------------------------------------------ main
def main():
    if not MEDIA.exists():
        sys.exit(f"media folder not found: {MEDIA}")

    C = {}  # cut-outs
    C["facial-front"] = cutout(src("2.39.04 AM (3)"))        # box front on white
    C["facial-stack"] = cutout(src("2.39.11 AM (1)"))        # two boxes stacked
    C["facial-angle"] = cutout(src("2.38.59 AM (3)"))        # angled box with mascot
    C["napkins"] = cutout(src("2.38.57 AM (4)"))             # soft napkins 30x30 pack
    C["napkins-2"] = cutout(src("2.39.09 AM (1)"))           # soft napkins pack
    C["kitchen"] = cutout(src("2.39.13 AM (1)"))             # kitchen towel pack + roll
    C["kitchen-2"] = cutout(src("2.39.13 AM (2)"))
    C["toilet"] = cutout(src("2.39.04 AM"))              # toilet roll pack
    C["toilet-2"] = cutout(src("2.39.12 AM (1)"))
    for name, stamp in [("scrubex", "2.39.05 AM (3)"), ("shinex", "2.39.09 AM"), ("sanitex", "2.39.02 AM (3)"),
                        ("proex", "2.39.12 AM (2)"), ("mopex", "2.39.04 AM (2)"), ("mopex-blue", "2.39.01 AM (3)")]:
        C[name] = cutout(src(stamp))
    C["lineup"] = cutout(src("2.39.12 AM (3)"))              # five bottles on a table

    # Square product shots
    for k in ["facial-front", "facial-stack", "facial-angle", "napkins", "napkins-2", "kitchen", "kitchen-2", "toilet", "toilet-2"]:
        save(studio(C[k], fill=0.76), k)
    for k in ["scrubex", "shinex", "sanitex", "proex", "mopex", "mopex-blue"]:
        save(studio(C[k], fill=0.8, base=0.92), k)
    bottles = [C["mopex"], C["proex"], C["scrubex"], C["shinex"], C["sanitex"]]
    row = [(0.2, 0.62, 0.12, 0.86), (0.2, 0.66, 0.31, 0.86), (0.2, 0.56, 0.5, 0.86), (0.2, 0.7, 0.69, 0.86), (0.2, 0.64, 0.88, 0.86)]
    save(group(bottles, (1000, 1000), [(w, h * 0.85, x, 0.8) for w, h, x, _ in row]), "homecare-lineup")
    save(group(bottles, (1000, 800), row,
               bg=gradient_bg(1000, 800, top=(236, 246, 252), bottom=(205, 226, 242))), "homecare-hero")

    # Combo pack: real products grouped as one cluster (back row first, then front row)
    save(group([C["facial-stack"], C["kitchen-2"], C["toilet-2"], C["napkins"]], (1000, 1000),
               [(0.56, 0.5, 0.5, 0.62), (0.4, 0.44, 0.24, 0.9), (0.34, 0.36, 0.78, 0.9), (0.34, 0.3, 0.52, 0.95)]), "combo")

    # Hero cluster (tissues). Mascot is overlaid in HTML at the bottom-left.
    save(group([C["facial-stack"], C["kitchen-2"], C["toilet-2"], C["napkins"]], (1100, 1000),
               [(0.52, 0.5, 0.56, 0.6), (0.36, 0.44, 0.3, 0.88), (0.3, 0.36, 0.82, 0.88), (0.3, 0.3, 0.6, 0.94)],
               bg=gradient_bg(1100, 1000, top=(244, 249, 253), bottom=(219, 234, 246))), "hero")

    # Sustainability: napkins on a soft green-tinted background
    save(studio(C["napkins"], fill=0.72, bg=gradient_bg(1000, 1000, top=(244, 250, 245), bottom=(219, 238, 226))), "eco-napkins")

    # Blog covers (16:9)
    save(studio(C["napkins"], size=(1600, 900), fill=0.8, base=0.92), "blog-napkins")
    save(studio(C["facial-angle"], size=(1600, 900), fill=0.82, base=0.92), "blog-branding")
    save(group([C["kitchen-2"], C["napkins"], C["facial-front"], C["toilet-2"]], (1600, 900),
               [(0.26, 0.74, 0.16, 0.9), (0.24, 0.6, 0.39, 0.9), (0.3, 0.6, 0.63, 0.9), (0.22, 0.6, 0.87, 0.9)]), "blog-types")

    # Real scenes, enhanced
    save(photo(src("2.38.58 AM (1)")), "shelf-1")
    save(photo(src("2.38.59 AM")), "shelf-2")
    save(photo(src("2.39.00 AM")), "shelf-3")
    save(photo(src("2.39.03 AM (3)")), "shelf-4")
    save(photo(src("2.38.56 AM")), "toilet-rolls-stack")
    save(photo(src("2.39.11 AM (2)")), "kitchen-towel-stack")
    save(photo(src("2.39.11 AM")), "homecare-lineup-photo")
    save(photo(src("2.39.07 AM (2)")), "facial-boxes-table")
    save(photo(src("2.39.02 AM (2)")), "facial-box-table")


if __name__ == "__main__":
    main()
