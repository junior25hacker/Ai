"""End-to-end smoke test: synthetic data -> train -> quantize -> offline inference.

Skipped automatically when TensorFlow is not installed (for example in a light CI).
"""

import json
from pathlib import Path

import pytest

pytest.importorskip("tensorflow")
pytest.importorskip("cv2")
pytest.importorskip("sklearn")

from cocoagrade import quantize as quantize_mod  # noqa: E402
from cocoagrade import train as train_mod  # noqa: E402
from cocoagrade.config import CLASSES  # noqa: E402
from cocoagrade.inference import TFLiteClassifier, classify_scene  # noqa: E402
from cocoagrade.synthetic import generate_synthetic_dataset, make_scene  # noqa: E402


def test_train_quantize_and_infer(tmp_path: Path):
    data_dir = tmp_path / "data"
    run_dir = tmp_path / "run"
    generate_synthetic_dataset(data_dir, n_per_class=5, n_samples=3, image_size=96, seed=11)

    rc = train_mod.main(
        [
            "--data-dir", str(data_dir),
            "--model-name", "mobilenetv3small",
            "--weights", "none",
            "--image-size", "96",
            "--epochs", "1",
            "--batch-size", "16",
            "--patience", "2",
            "--seed", "1",
            "--output", str(run_dir),
        ]
    )
    assert rc == 0
    best = run_dir / "best_model.keras"
    assert best.exists()
    metrics = json.loads((run_dir / "test_metrics.json").read_text())
    assert 0.0 <= metrics["accuracy"] <= 1.0
    assert metrics["n"] > 0

    rc = quantize_mod.main(
        [
            "--model", str(best),
            "--data-dir", str(data_dir),
            "--samples", "8",
        ]
    )
    assert rc == 0
    tflite_path = run_dir / "model_int8.tflite"
    assert tflite_path.exists()
    assert tflite_path.stat().st_size < 15 * 1024 * 1024

    classifier = TFLiteClassifier(tflite_path)
    assert classifier.image_size == 96

    scene = make_scene(n_beans=2, width=320, height=240, seed=5, bean_size=60)
    result = classify_scene(scene, classifier)
    assert result["n_beans"] == 2
    assert result["total"] == 2
    assert result["grade"] in ("Grade I", "Grade II", "Sub-standard")
    assert result["percentages"]
    assert sum(result["counts"].values()) == 2
    assert all(b["label"] in CLASSES for b in result["beans"])
    assert result["advice"]
