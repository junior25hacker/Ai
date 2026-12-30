"""Convert a trained Keras model to a small INT8 TensorFlow Lite model.

INT8 quantization shrinks the model to about 1/4 of its float size and
makes it fast on phone CPUs. The input stays RGB float32 0..255 and the
output stays class probabilities, so the app code is simple.

Usage:
    python -m cocoagrade.quantize --model runs/<run>/best_model.keras --data-dir data/processed
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterator, List

import numpy as np

from .config import CLASSES, IMAGE_SIZE
from .dataset import load_images, load_split


def _representative_images(data_dir: Path, split: str, image_size: int, max_samples: int) -> List[np.ndarray]:
    df = load_split(data_dir, split)
    if len(df) > max_samples:
        df = df.sample(n=max_samples, random_state=0).reset_index(drop=True)
    images, _ = load_images(df, data_dir, image_size)
    return [img.astype(np.float32) for img in images]


def convert_keras_to_tflite_int8(
    keras_model_path: Path | str,
    representative_images: List[np.ndarray],
    out_path: Path | str,
) -> Path:
    """Convert and save the model. Returns the output path."""
    try:
        import tensorflow as tf
    except ImportError as exc:  # pragma: no cover
        raise SystemExit("TensorFlow is not installed. Run: pip install 'tensorflow>=2.16'") from exc

    model = tf.keras.models.load_model(str(keras_model_path))

    def representative_dataset() -> Iterator[List[np.ndarray]]:
        for img in representative_images:
            yield [img[None, ...].astype(np.float32)]

    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.representative_dataset = representative_dataset
    converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    # Keep float32 input/output so the app feeds 0..255 RGB and reads probabilities.
    converter.inference_input_type = tf.float32
    converter.inference_output_type = tf.float32
    tflite_model = converter.convert()

    out_path = Path(out_path)
    out_path.write_bytes(tflite_model)
    return out_path


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Quantize a trained CocoaGrade model to INT8 TFLite.")
    parser.add_argument("--model", required=True, help="Path to best_model.keras")
    parser.add_argument("--data-dir", required=True, help="Folder with labels.csv and images (for calibration)")
    parser.add_argument("--samples", type=int, default=100, help="Number of calibration images from the train split")
    parser.add_argument("--image-size", type=int, default=None, help="Default: read from metadata.json or 128")
    parser.add_argument("--out", default=None, help="Output .tflite path (default: model folder/model_int8.tflite)")
    parser.add_argument("--skip-eval", action="store_true", help="Do not compare accuracy on the test split")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    model_path = Path(args.model)
    if not model_path.exists():
        raise SystemExit(f"Model not found: {model_path}")
    data_dir = Path(args.data_dir)
    run_dir = model_path.parent

    image_size = args.image_size
    if image_size is None:
        meta_path = run_dir / "metadata.json"
        if meta_path.exists():
            image_size = int(json.loads(meta_path.read_text()).get("image_size", IMAGE_SIZE))
        else:
            image_size = IMAGE_SIZE

    out_path = Path(args.out) if args.out else run_dir / "model_int8.tflite"
    rep = _representative_images(data_dir, "train", image_size, args.samples)
    print(f"Converting {model_path} -> {out_path} (image_size={image_size}, calibration images={len(rep)})")
    convert_keras_to_tflite_int8(model_path, rep, out_path)
    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"Saved {out_path} ({size_mb:.2f} MB)")

    metadata = {
        "image_size": image_size,
        "class_names": CLASSES,
        "input": "RGB float32, range 0-255, shape [1, image_size, image_size, 3]",
        "output": "softmax probabilities, shape [1, 6], class order = class_names",
        "quantization": "INT8 weights/activations, float32 input/output",
        "source_model": str(model_path),
    }
    meta_path = run_dir / "metadata.json"
    if meta_path.exists():
        try:
            old = json.loads(meta_path.read_text())
            old.update({k: v for k, v in metadata.items() if k != "source_model"})
            metadata = old
        except Exception:
            pass
    (run_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))

    report = {"tflite_path": str(out_path), "size_mb": round(size_mb, 3)}
    if not args.skip_eval and (data_dir / "splits" / "test.csv").exists():
        from .evaluate import evaluate_on_split

        keras_metrics = evaluate_on_split(model_path, data_dir, split="test", image_size=image_size)
        tflite_metrics = evaluate_on_split(out_path, data_dir, split="test", image_size=image_size)
        report["keras_accuracy"] = keras_metrics["accuracy"]
        report["tflite_accuracy"] = tflite_metrics["accuracy"]
        report["keras_macro_f1"] = keras_metrics["macro_f1"]
        report["tflite_macro_f1"] = tflite_metrics["macro_f1"]
        print(
            f"Accuracy: Keras={keras_metrics['accuracy']:.4f} -> TFLite={tflite_metrics['accuracy']:.4f} "
            f"(macro F1: {keras_metrics['macro_f1']:.4f} -> {tflite_metrics['macro_f1']:.4f})"
        )
    (run_dir / "quantization_report.json").write_text(json.dumps(report, indent=2))
    print(f"Metadata: {meta_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
