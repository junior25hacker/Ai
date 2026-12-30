"""Find cut bean halves on a plain light background and crop them.

The user spreads cut beans on a white plate or a plain light sheet.
Beans are darker than the background, so a colour-distance threshold
finds them. Touching beans are separated with a watershed step.
"""

from __future__ import annotations

from typing import Dict, List, Sequence

import cv2
import numpy as np


def _background_colour(image_rgb: np.ndarray) -> np.ndarray:
    """Median colour of the image border (assumed to be background)."""
    border = max(3, min(image_rgb.shape[0], image_rgb.shape[1]) // 40)
    parts = [
        image_rgb[:border, :, :].reshape(-1, 3),
        image_rgb[-border:, :, :].reshape(-1, 3),
        image_rgb[:, :border, :].reshape(-1, 3),
        image_rgb[:, -border:, :].reshape(-1, 3),
    ]
    pixels = np.concatenate(parts, axis=0).astype(np.float32)
    return np.median(pixels, axis=0)


def _bbox_from_mask(mask: np.ndarray) -> List[int]:
    ys, xs = np.where(mask > 0)
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    return [x0, y0, x1 - x0 + 1, y1 - y0 + 1]


def _split_component(
    comp_mask: np.ndarray,
    image_rgb: np.ndarray,
    seed_ratio: float,
    min_area: int,
) -> List[List[int]]:
    """Split one connected blob into bean boxes using its distance transform."""
    mask_u8 = (comp_mask.astype(np.uint8)) * 255
    dist = cv2.distanceTransform(mask_u8, cv2.DIST_L2, 5)
    local_max = float(dist.max())
    if local_max <= 0:
        return []

    core = (dist > seed_ratio * local_max).astype(np.uint8)
    n_core, core_labels = cv2.connectedComponents(core, connectivity=8)
    if n_core <= 2:  # one seed (+ background): one bean
        area = int(comp_mask.sum())
        if area < min_area:
            return []
        return [_bbox_from_mask(comp_mask)]

    markers = np.zeros(comp_mask.shape, dtype=np.int32)
    markers[comp_mask] = 1
    for k in range(1, n_core):
        markers[core_labels == k] = 10 + k

    bgr = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)
    ws = cv2.watershed(bgr, markers)
    boxes: List[List[int]] = []
    for k in range(1, n_core):
        region = (ws == 10 + k) & comp_mask
        if int(region.sum()) >= min_area:
            boxes.append(_bbox_from_mask(region))
    return boxes


def segment_beans(
    image_rgb: np.ndarray,
    *,
    min_area_ratio: float = 0.002,
    max_area_ratio: float = 0.5,
    split_touching: bool = True,
    seed_ratio: float = 0.45,
) -> List[Dict[str, object]]:
    """Return a list of bean boxes: {"bbox": [x, y, w, h], "area": int}.

    Raises ValueError for images that are not RGB (H, W, 3).
    """
    if image_rgb.ndim != 3 or image_rgb.shape[2] != 3:
        raise ValueError(f"Expected RGB image (H, W, 3), got shape {image_rgb.shape}")
    image_rgb = np.ascontiguousarray(image_rgb, dtype=np.uint8)
    h, w = image_rgb.shape[:2]

    bg = _background_colour(image_rgb)
    diff = image_rgb.astype(np.float32) - bg
    dist = np.sqrt(np.sum(diff * diff, axis=2))
    # Scale 0..441 to 0..255 so thresholds are easy to read.
    dist_u8 = np.clip(dist / 441.67 * 255.0, 0, 255).astype(np.uint8)
    dist_u8 = cv2.GaussianBlur(dist_u8, (5, 5), 0)

    otsu_value, _ = cv2.threshold(
        dist_u8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    threshold = max(30.0, float(otsu_value))
    mask = (dist_u8 > threshold).astype(np.uint8) * 255

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    min_area = max(1, int(min_area_ratio * h * w))
    max_area = int(max_area_ratio * h * w)

    n_comp, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    boxes: List[Dict[str, object]] = []
    for i in range(1, n_comp):
        area = int(stats[i, cv2.CC_STAT_AREA])
        if area < min_area or area > max_area:
            continue
        comp_mask = labels == i
        if split_touching:
            part_boxes = _split_component(comp_mask, image_rgb, seed_ratio, min_area)
        else:
            part_boxes = [_bbox_from_mask(comp_mask)]
        for bbox in part_boxes:
            boxes.append({"bbox": bbox, "area": int(area)})

    # Reading order: rows from top to bottom, then left to right.
    row_height = max(1, h // 4)
    boxes.sort(key=lambda b: (b["bbox"][1] // row_height, b["bbox"][0]))  # type: ignore[index]
    return boxes


def crop_bbox(
    image_rgb: np.ndarray,
    bbox: Sequence[int],
    image_size: int,
    pad_ratio: float = 0.08,
) -> np.ndarray:
    """Crop a box as a square RGB image resized to image_size x image_size."""
    h, w = image_rgb.shape[:2]
    x, y, bw, bh = [int(v) for v in bbox]
    side = int(round(max(bw, bh) * (1.0 + 2.0 * pad_ratio)))
    cx, cy = x + bw // 2, y + bh // 2
    x0, y0 = cx - side // 2, cy - side // 2
    x1, y1 = x0 + side, y0 + side

    # Pad the image if the square goes outside, so the bean stays centred.
    pad_left = max(0, -x0)
    pad_top = max(0, -y0)
    pad_right = max(0, x1 - w)
    pad_bottom = max(0, y1 - h)
    if any((pad_left, pad_top, pad_right, pad_bottom)):
        bg = _background_colour(image_rgb).astype(np.uint8)
        image_rgb = cv2.copyMakeBorder(
            image_rgb,
            pad_top,
            pad_bottom,
            pad_left,
            pad_right,
            cv2.BORDER_CONSTANT,
            value=tuple(int(c) for c in bg),
        )
        x0 += pad_left
        y0 += pad_top
        x1 += pad_left
        y1 += pad_top
    crop = image_rgb[y0:y1, x0:x1]
    return cv2.resize(crop, (image_size, image_size), interpolation=cv2.INTER_AREA)


def segment_and_crop(
    image_rgb: np.ndarray, image_size: int, *, split_touching: bool = True
) -> List[Dict[str, object]]:
    """Find beans and return [{"bbox": [...], "crop": np.ndarray}, ...]."""
    boxes = segment_beans(image_rgb, split_touching=split_touching)
    for box in boxes:
        box["crop"] = crop_bbox(image_rgb, box["bbox"], image_size)  # type: ignore[arg-type]
    return boxes
