"""Measure model quality: accuracy, F1, confusion matrix, sample agreement.

Can evaluate a Keras model (.keras) or a quantized TFLite model (.tflite).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Sequence

import numpy as np
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score

from .config import CLASSES, IMAGE_SIZE
from .dataset import load_images, load_split


def compute_metrics(
    y_true: Sequence[int],
    y_pred: Sequence[int],
    class_names: Sequence[str] = CLASSES,
) -> Dict[str, object]:
    """Return a JSON-friendly metrics dictionary."""
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    labels = list(range(len(class_names)))
    report = classification_report(
        y_true, y_pred, labels=labels, target_names=list(class_names),
        output_dict=True, zero_division=0,
    )
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    return {
        "n": int(len(y_true)),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "macro_f1": round(float(f1_score(y_true, y_pred, labels=labels, average="macro", zero_division=0)), 4),
        "per_class": {
            name: {
                "precision": round(float(report[name]["precision"]), 4),
                "recall": round(float(report[name]["recall"]), 4),
                "f1": round(float(report[name]["f1-score"]), 4),
                "support": int(report[name]["support"]),
            }
            for name in class_names
        },
        "confusion_matrix": cm.tolist(),
        "confusion_matrix_labels": list(class_names),
    }


def confusion_matrix_text(metrics: Dict[str, object]) -> str:
    """Readable confusion matrix for the console and reports."""
    labels = metrics["confusion_matrix_labels"]
    cm = metrics["confusion_matrix"]
    width = max(len(str(c)) for c in labels) + 2
    lines = ["true \\ pred".ljust(width) + "".join(str(c).rjust(width) for c in labels)]
    for i, name in enumerate(labels):
        lines.append(str(name).ljust(width) + "".join(str(v).rjust(width) for v in cm[i]))
    return "\n".join(lines)


def predict_keras(model, images: np.ndarray, batch_size: int = 32) -> np.ndarray:
    probs = model.predict(images, batch_size=batch_size, verbose=0)
    return np.asarray(probs, dtype=np.float32)


def predict_tflite(model_path: Path | str, images: np.ndarray) -> np.ndarray:
    from .inference import TFLiteClassifier

    classifier = TFLiteClassifier(model_path, image_size=images.shape[1])
    return classifier.predict_proba_batch(images)


def evaluate_on_split(
    model_path: Path | str,
    data_dir: Path | str,
    split: str = "test",
    image_size: int | None = None,
    splits_dir: Path | str | None = None,
) -> Dict[str, object]:
    """Evaluate a .keras or .tflite model on one split. Returns metrics."""
    model_path = Path(model_path)
    if image_size is None:
        metadata = model_path.parent / "metadata.json"
        if metadata.exists():
            image_size = int(json.loads(metadata.read_text())["image_size"])
        else:
            image_size = IMAGE_SIZE
    df = load_split(data_dir, split, splits_dir=splits_dir)
    images, y_true = load_images(df, data_dir, image_size)

    if model_path.suffix.lower() == ".tflite":
        probs = predict_tflite(model_path, images)
    else:
        import tensorflow as tf

        model = tf.keras.models.load_model(str(model_path))
        probs = predict_keras(model, images)

    y_pred = np.argmax(probs, axis=1)
    metrics = compute_metrics(y_true, y_pred)
    metrics["split"] = split
    metrics["model"] = str(model_path)
    return metrics


def _main(argv=None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Evaluate a CocoaGrade model on one split.")
    parser.add_argument("--model", required=True, help="Path to best_model.keras or model_int8.tflite")
    parser.add_argument("--data-dir", required=True, help="Folder with labels.csv and images")
    parser.add_argument("--split", default="test", choices=["train", "val", "test"])
    parser.add_argument("--image-size", type=int, default=None)
    parser.add_argument("--out", default=None, help="Output JSON path")
    args = parser.parse_args(argv)

    metrics = evaluate_on_split(
        args.model, args.data_dir, split=args.split, image_size=args.image_size
    )
    default_name = f"eval_{args.split}_{Path(args.model).stem}.json"
    out_path = Path(args.out) if args.out else Path(args.model).parent / default_name
    out_path.write_text(json.dumps(metrics, indent=2))

    print(f"Model : {args.model}")
    print(f"Split : {args.split}  (n={metrics['n']})")
    print(f"Accuracy : {metrics['accuracy']:.4f}")
    print(f"Macro F1 : {metrics['macro_f1']:.4f}")
    print("\n" + confusion_matrix_text(metrics))
    print(f"\nSaved: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
