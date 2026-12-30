"""Generate fake cocoa bean images so the pipeline can be tested before real data exists.

These images are NOT real cocoa. The colours and defects are synthetic and
only serve to check that scripts run end to end. Never mix them into the
real training dataset.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw

from .config import CLASSES, LABEL_COLUMNS
import pandas as pd

# Base interior colours (RGB) per class.
BASE_COLOURS: Dict[str, Tuple[int, int, int]] = {
    "well_fermented": (126, 76, 40),
    "under_fermented": (105, 58, 78),
    "slaty": (112, 122, 142),
    "mouldy": (120, 82, 55),
    "insect_damaged": (128, 82, 46),
    "broken": (132, 88, 52),
}


def _jitter(colour: Tuple[int, int, int], rng: np.random.Generator, amount: int = 14) -> Tuple[int, int, int]:
    arr = np.array(colour, dtype=np.float32) + rng.integers(-amount, amount + 1, size=3)
    return tuple(int(v) for v in np.clip(arr, 0, 255))


def _add_noise(img: Image.Image, rng: np.random.Generator, sigma: float = 6.0) -> Image.Image:
    arr = np.asarray(img).astype(np.float32)
    noise = rng.normal(0.0, sigma, size=arr.shape[:2])[..., None]
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB")


def _bean_mask(size: int, rng: np.random.Generator) -> Tuple[Image.Image, Tuple[int, int, int, int]]:
    """Return an RGBA image with a bean-half shape drawn, and its bounding box."""
    w = int(round(size * rng.uniform(0.68, 0.86)))
    h = int(round(w * rng.uniform(0.55, 0.70)))
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    cx, cy = size // 2, size // 2
    x0, y0, x1, y1 = cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2
    draw.ellipse([x0, y0, x1, y1], fill=255)

    if rng.random() < 0.5:
        # Make one side slightly flat, like a cut bean half.
        flat = Image.new("L", (size, size), 0)
        fd = ImageDraw.Draw(flat)
        side = rng.choice(["top", "bottom", "left", "right"])
        if side == "top":
            fd.rectangle([0, 0, size, y0 + int(h * 0.12)], fill=255)
        elif side == "bottom":
            fd.rectangle([0, y1 - int(h * 0.12), size, size], fill=255)
        elif side == "left":
            fd.rectangle([0, 0, x0 + int(w * 0.12), size], fill=255)
        else:
            fd.rectangle([x1 - int(w * 0.12), 0, size, size], fill=255)
        mask_arr = np.asarray(mask).copy()
        mask_arr[np.asarray(flat) > 0] = 0
        mask = Image.fromarray(mask_arr, mode="L")
    return mask, (x0, y0, x1, y1)


def draw_bean(
    size: int = 128,
    label: str = "well_fermented",
    rng: Optional[np.random.Generator] = None,
    background: Tuple[int, int, int] = (245, 243, 238),
) -> np.ndarray:
    """Draw one fake bean half on a plain background. Returns RGB uint8 (size, size, 3)."""
    if label not in CLASSES:
        raise ValueError(f"Unknown class: {label}")
    if rng is None:
        rng = np.random.default_rng(0)

    base = _jitter(BASE_COLOURS[label], rng)
    canvas = Image.new("RGBA", (size, size), background + (255,))
    mask, (x0, y0, x1, y1) = _bean_mask(size, rng)
    w, h = x1 - x0, y1 - y0

    # Bean body with a slightly darker edge.
    body = Image.new("RGBA", (size, size), base + (0,))
    bd = ImageDraw.Draw(body)
    bd.ellipse([x0, y0, x1, y1], fill=base + (255,))
    edge = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ed = ImageDraw.Draw(edge)
    ed.ellipse([x0, y0, x1, y1], outline=(max(0, base[0] - 35), max(0, base[1] - 30), max(0, base[2] - 25), 255), width=4)
    body = Image.alpha_composite(body, edge)
    canvas = Image.alpha_composite(canvas, Image.composite(body, Image.new("RGBA", (size, size), (0, 0, 0, 0)), mask))

    d = ImageDraw.Draw(canvas)

    if label == "well_fermented":
        # Thin darker cracks and a few lighter spots: typical fermented look.
        for _ in range(int(rng.integers(3, 7))):
            p1 = (int(rng.integers(x0 + w // 5, x1 - w // 5)), int(rng.integers(y0 + h // 5, y1 - h // 5)))
            p2 = (p1[0] + int(rng.integers(-w // 5, w // 5 + 1)), p1[1] + int(rng.integers(-h // 5, h // 5 + 1)))
            d.line([p1, p2], fill=(80, 46, 24, 220), width=int(rng.integers(1, 3)))
        for _ in range(int(rng.integers(2, 5))):
            r = int(rng.integers(2, 5))
            cx = int(rng.integers(x0 + w // 4, x1 - w // 4))
            cy = int(rng.integers(y0 + h // 4, y1 - h // 4))
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(160, 105, 60, 180))

    elif label == "under_fermented":
        # Purple patches mixed with brown.
        for _ in range(int(rng.integers(3, 6))):
            rw, rh = int(rng.integers(w // 6, w // 3)), int(rng.integers(h // 6, h // 3))
            cx = int(rng.integers(x0 + rw // 2, x1 - rw // 2))
            cy = int(rng.integers(y0 + rh // 2, y1 - rh // 2))
            colour = (84, 46, 104, 210) if rng.random() < 0.6 else (138, 84, 46, 200)
            d.ellipse([cx - rw // 2, cy - rh // 2, cx + rw // 2, cy + rh // 2], fill=colour)
        for _ in range(2):
            cx, cy = int(rng.integers(x0 + w // 3, x1 - w // 3)), int(rng.integers(y0 + h // 3, y1 - h // 3))
            d.line([(cx, cy), (cx + int(rng.integers(-w // 4, w // 4)), cy + int(rng.integers(-h // 4, h // 4)))], fill=(92, 52, 112, 220), width=2)

    elif label == "slaty":
        # Uniform grey-blue with a slightly darker border and faint lines.
        for _ in range(2):
            cx, cy = int(rng.integers(x0 + w // 3, x1 - w // 3)), int(rng.integers(y0 + h // 3, y1 - h // 3))
            d.line([(cx, cy), (cx + int(rng.integers(-w // 4, w // 4)), cy + int(rng.integers(-h // 4, h // 4)))], fill=(86, 96, 116, 200), width=2)

    elif label == "mouldy":
        # White/grey fuzzy patches.
        for _ in range(int(rng.integers(3, 6))):
            rw, rh = int(rng.integers(w // 8, w // 4)), int(rng.integers(h // 8, h // 4))
            cx = int(rng.integers(x0 + rw, x1 - rw))
            cy = int(rng.integers(y0 + rh, y1 - rh))
            colour = (225, 222, 214, 220) if rng.random() < 0.7 else (160, 160, 158, 200)
            d.ellipse([cx - rw, cy - rh, cx + rw, cy + rh], fill=colour)

    elif label == "insect_damaged":
        # Dark round holes with a lighter rim.
        for _ in range(int(rng.integers(2, 5))):
            r = int(rng.integers(max(2, w // 16), max(3, w // 8)))
            cx = int(rng.integers(x0 + r + 2, max(x0 + r + 3, x1 - r - 2)))
            cy = int(rng.integers(y0 + r + 2, max(y0 + r + 3, y1 - r - 2)))
            d.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], fill=(164, 122, 78, 220))
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(24, 18, 14, 255))

    elif label == "broken":
        # Cut out a corner to make the shape irregular and add ragged dark edges.
        cut = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cut)
        corner = rng.integers(0, 4)
        cutsize = int(min(w, h) * rng.uniform(0.22, 0.38))
        if corner == 0:
            poly = [(x0 - 5, y0 - 5), (x0 + cutsize, y0 - 5), (x0 - 5, y0 + cutsize)]
        elif corner == 1:
            poly = [(x1 + 5, y0 - 5), (x1 - cutsize, y0 - 5), (x1 + 5, y0 + cutsize)]
        elif corner == 2:
            poly = [(x0 - 5, y1 + 5), (x0 + cutsize, y1 + 5), (x0 - 5, y1 - cutsize)]
        else:
            poly = [(x1 + 5, y1 + 5), (x1 - cutsize, y1 + 5), (x1 + 5, y1 - cutsize)]
        cd.polygon(poly, fill=background + (255,))
        canvas = Image.alpha_composite(canvas, cut)
        d = ImageDraw.Draw(canvas)
        for _ in range(3):
            p1 = (int(rng.integers(x0 + 4, max(x0 + 5, x1 - 4))), int(rng.integers(y0 + 4, max(y0 + 5, y1 - 4))))
            d.line([p1, (p1[0] + int(rng.integers(-10, 11)), p1[1] + int(rng.integers(-10, 11)))], fill=(72, 44, 24, 220), width=2)

    # Rotate slightly, jitter brightness, add grain.
    angle = float(rng.uniform(-28, 28))
    canvas = canvas.convert("RGB").rotate(angle, resample=Image.BILINEAR, fillcolor=background)
    arr = np.asarray(canvas).astype(np.float32)
    arr = np.clip(arr * float(rng.uniform(0.88, 1.10)), 0, 255)
    out = Image.fromarray(arr.astype(np.uint8), mode="RGB")
    out = _add_noise(out, rng, sigma=float(rng.uniform(2.0, 7.0)))
    return np.asarray(out, dtype=np.uint8)


def make_scene(
    n_beans: int = 4,
    width: int = 640,
    height: int = 480,
    seed: int = 0,
    background: Tuple[int, int, int] = (245, 243, 238),
    bean_size: int = 90,
) -> np.ndarray:
    """Draw a synthetic scene with separate bean halves. Returns RGB uint8."""
    rng = np.random.default_rng(seed)
    scene = np.full((height, width, 3), background, dtype=np.uint8)
    cols = int(math.ceil(math.sqrt(n_beans)))
    rows = int(math.ceil(n_beans / cols))
    cell_w, cell_h = width // cols, height // rows
    idx = 0
    for r in range(rows):
        for c in range(cols):
            if idx >= n_beans:
                break
            label = CLASSES[idx % len(CLASSES)]
            bean = draw_bean(bean_size, label, rng=rng, background=background)
            # Small offset so beans are not perfectly aligned.
            ox = c * cell_w + rng.integers(8, max(9, cell_w - bean_size - 8))
            oy = r * cell_h + rng.integers(8, max(9, cell_h - bean_size - 8))
            region = scene[oy:oy + bean_size, ox:ox + bean_size]
            h, w = region.shape[:2]
            scene[oy:oy + h, ox:ox + w] = bean[:h, :w]
            idx += 1
    return scene


def generate_synthetic_dataset(
    out_dir: Path | str,
    n_per_class: int = 12,
    n_samples: int = 4,
    image_size: int = 128,
    seed: int = 42,
) -> pd.DataFrame:
    """Write fake crops and labels.csv under out_dir. Returns the labels table."""
    out_dir = Path(out_dir)
    image_dir = out_dir / "images"
    image_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)

    rows = []
    for s in range(n_samples):
        sample_id = f"SYN_S{s + 1:02d}"
        for label in CLASSES:
            for i in range(n_per_class):
                bean = draw_bean(image_size, label, rng=rng)
                fname = f"images/{sample_id}_{label}_{i:03d}.png"
                Image.fromarray(bean, mode="RGB").save(out_dir / fname)
                rows.append(
                    {
                        "filename": fname,
                        "label": label,
                        "sample_id": sample_id,
                        "grader": "synthetic",
                        "notes": "fake sample for testing only",
                    }
                )
    df = pd.DataFrame(rows, columns=LABEL_COLUMNS)
    df.to_csv(out_dir / "labels.csv", index=False)
    return df
