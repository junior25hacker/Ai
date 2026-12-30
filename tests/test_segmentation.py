import numpy as np
import pytest

cv2 = pytest.importorskip("cv2")

from cocoagrade.segmentation import (  # noqa: E402
    crop_bbox,
    segment_and_crop,
    segment_beans,
)
from cocoagrade.synthetic import make_scene  # noqa: E402


def test_finds_separate_beans():
    scene = make_scene(n_beans=3, width=480, height=320, seed=1, bean_size=70)
    boxes = segment_beans(scene)
    assert len(boxes) == 3
    for box in boxes:
        x, y, w, h = box["bbox"]
        assert 0 <= x and 0 <= y
        assert x + w <= scene.shape[1] and y + h <= scene.shape[0]
        assert w > 20 and h > 20


def test_crops_have_model_size():
    scene = make_scene(n_beans=2, width=320, height=240, seed=2, bean_size=60)
    items = segment_and_crop(scene, image_size=128)
    assert len(items) == 2
    for item in items:
        assert item["crop"].shape == (128, 128, 3)


def test_empty_scene_finds_nothing():
    blank = np.full((200, 300, 3), 245, dtype=np.uint8)
    assert segment_beans(blank) == []


def test_wrong_image_shape_raises():
    with pytest.raises(ValueError, match="RGB"):
        segment_beans(np.zeros((100, 100), dtype=np.uint8))


def test_crop_bbox_at_image_edge_is_padded():
    scene = make_scene(n_beans=1, width=200, height=200, seed=3, bean_size=60)
    crop = crop_bbox(scene, [0, 0, 40, 40], image_size=64)
    assert crop.shape == (64, 64, 3)
