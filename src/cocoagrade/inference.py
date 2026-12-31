"""Run the full offline flow: photo -> find beans -> classify -> grade -> advice.

Example:
    python -m cocoagrade.inference --model runs/<run>/model_int8.tflite \
        --image scene.jpg --out result.json --annotated annotated.png

This module is the reference for the Android app: the app should do the
same steps with the same model file (see docs/architecture.md).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Optional, Sequence

import cv2
import numpy as np

from .config import CLASSES, IMAGE_SIZE
from .grading import grade_sample
from .segmentation import segment_and_crop


class TFLiteClassifier:
    """Small wrapper around a TensorFlow Lite image classifier."""

    def __init__(
        self,
        model_path: Path | str,
        image_size: int = IMAGE_SIZE,
        class_names: Sequence[str] = CLASSES,
    ) -> None:
        try:
            import tensorflow as tf
        except ImportError as exc:  # pragma: no cover
            raise SystemExit("TensorFlow is not installed. Run: pip install 'tensorflow>=2.16'") from exc

        self.model_path = str(model_path)
        self.class_names = list(class_names)
        self._interpreter = tf.lite.Interpreter(model_path=self.model_path)
        try:
            self._interpreter.allocate_tensors()
        except RuntimeError:
            # Some CPUs cannot prepare the default XNNPACK delegate.
            # Fall back to the built-in op resolver without default delegates.
            from tensorflow.lite.python.interpreter import Interpreter as LiteInterpreter, OpResolverType

            self._interpreter = LiteInterpreter(
                model_path=self.model_path,
                experimental_op_resolver_type=OpResolverType.BUILTIN_WITHOUT_DEFAULT_DELEGATES,
            )
            self._interpreter.allocate_tensors()
        self._input = self._interpreter.get_input_details()[0]
        self._output = self._interpreter.get_output_details()[0]
        shape = self._input["shape"]
        self.image_size = int(shape[1]) if len(shape) == 4 else int(image_size)
        self._input_dtype = self._input["dtype"]

    def _prepare(self, image: np.ndarray) -> np.ndarray:
        img = np.asarray(image)
        if img.ndim != 3 or img.shape[2] != 3:
            raise ValueError(f"Expected RGB image (H, W, 3), got shape {img.shape}")
        if img.shape[0] != self.image_size or img.shape[1] != self.image_size:
            img = cv2.resize(img, (self.image_size, self.image_size), interpolation=cv2.INTER_AREA)
        if np.issubdtype(self._input_dtype, np.floating):
            arr = img.astype(np.float32)
        else:
            arr = img.astype(self._input_dtype)
        return arr[None, ...]

    def predict_proba_batch(self, images: np.ndarray) -> np.ndarray:
        """Return probabilities for a batch of RGB images (N, H, W, 3 or one image)."""
        batch = np.asarray(images)
        if batch.ndim == 3:
            batch = batch[None, ...]
        probs = []
        for img in batch:
            self._interpreter.set_tensor(self._input["index"], self._prepare(img))
            self._interpreter.invoke()
            out = self._interpreter.get_tensor(self._output["index"])[0]
            probs.append(np.asarray(out, dtype=np.float32))
        return np.stack(probs)

    def predict_proba(self, image: np.ndarray) -> np.ndarray:
        return self.predict_proba_batch(np.asarray(image))[0]


def classify_scene(
    image_rgb: np.ndarray,
    classifier: TFLiteClassifier,
    *,
    confidence_threshold: float = 0.5,
    split_touching: bool = True,
) -> Dict[str, object]:
    """Full cut-test result for one photo of cut beans on a light background."""
    image_size = classifier.image_size
    items = segment_and_crop(image_rgb, image_size, split_touching=split_touching)
    counts = {cls: 0 for cls in CLASSES}
    beans: List[Dict[str, object]] = []

    if items:
        crops = np.stack([item["crop"] for item in items]).astype(np.float32)
        probs = classifier.predict_proba_batch(crops)
        for item, prob in zip(items, probs):
            idx = int(np.argmax(prob))
            label = classifier.class_names[idx]
            confidence = float(prob[idx])
            counts[label] += 1
            beans.append(
                {
                    "bbox": [int(v) for v in item["bbox"]],
                    "label": label,
                    "confidence": round(confidence, 3),
                    "low_confidence": bool(confidence < confidence_threshold),
                }
            )

    result: Dict[str, object] = {
        "width": int(image_rgb.shape[1]),
        "height": int(image_rgb.shape[0]),
        "n_beans": len(beans),
        "low_confidence_count": sum(1 for b in beans if b["low_confidence"]),
        "beans": beans,
    }
    if not items:
        result.update(
            {
                "total": 0,
                "counts": counts,
                "percentages": {},
                "grade": "No beans found",
                "advice": [
                    "Spread the cut beans on a plain light plate and take the photo again."
                ],
                "notes": ["The photo must be taken from above with good light."],
            }
        )
    else:
        result.update(grade_sample(counts))
    return result


def annotate_scene(image_rgb: np.ndarray, result: Dict[str, object]) -> np.ndarray:
    """Draw boxes and labels on a copy of the photo (for the demo and reports)."""
    canvas = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)
    for bean in result.get("beans", []):  # type: ignore[union-attr]
        x, y, w, h = bean["bbox"]
        colour = (0, 140, 255) if bean["low_confidence"] else (40, 160, 40)
        cv2.rectangle(canvas, (x, y), (x + w, y + h), colour, 2)
        text = f"{bean['label']} {bean['confidence']:.2f}"
        cv2.putText(canvas, text, (x, max(14, y - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, colour, 1, cv2.LINE_AA)
    return cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Classify one photo of cut cocoa beans offline.")
    parser.add_argument("--model", required=True, help="Path to model_int8.tflite")
    parser.add_argument("--image", required=True, help="Photo of cut beans on a plain light background")
    parser.add_argument("--out", default=None, help="Write the JSON result to this file")
    parser.add_argument("--annotated", default=None, help="Write a copy of the photo with boxes")
    parser.add_argument("--confidence-threshold", type=float, default=0.5)
    args = parser.parse_args(argv)

    image_bgr = cv2.imread(args.image, cv2.IMREAD_COLOR)
    if image_bgr is None:
        raise SystemExit(f"Cannot read image: {args.image}")
    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)

    classifier = TFLiteClassifier(args.model)
    result = classify_scene(image_rgb, classifier, confidence_threshold=args.confidence_threshold)

    print(f"Beans found: {result['n_beans']} (low confidence: {result['low_confidence_count']})")
    if result.get("percentages"):
        for cls in CLASSES:
            pct = result["percentages"].get(cls, 0.0)  # type: ignore[union-attr]
            print(f"  {cls:>15}: {pct:5.1f}%")
    print(f"Grade : {result['grade']}")
    for line in result.get("advice", []):  # type: ignore[union-attr]
        print(f"  - {line}")

    if args.out:
        Path(args.out).write_text(json.dumps(result, indent=2))
        print(f"Saved result: {args.out}")
    if args.annotated:
        annotated = annotate_scene(image_rgb, result)
        cv2.imwrite(args.annotated, cv2.cvtColor(annotated, cv2.COLOR_RGB2BGR))
        print(f"Saved annotated photo: {args.annotated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
