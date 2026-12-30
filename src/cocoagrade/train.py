"""Train the bean-half classifier.

Example (quick offline smoke test, fake data):
    python -m cocoagrade.train --data-dir data/synthetic --weights none --epochs 1

Example (real data, free Colab GPU):
    python -m cocoagrade.train --data-dir data/processed --model-name mobilenetv3small \
        --epochs 15 --fine-tune-epochs 5 --output runs/mnv3s_v1
"""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

from .config import CLASSES, IMAGE_SIZE, SEED
from .dataset import load_images, load_split
from .evaluate import compute_metrics, predict_keras
from .models import MODEL_NAMES, base_model_of, build_classifier


def _balanced_class_weights(y: np.ndarray, num_classes: int) -> Dict[int, float]:
    counts = np.bincount(y, minlength=num_classes).astype(np.float32)
    counts[counts == 0] = 1.0
    total = counts.sum()
    weights = total / (num_classes * counts)
    return {i: float(w) for i, w in enumerate(weights)}


def _make_datasets(tf, x_train, y_train, x_val, y_val, x_test, y_test, batch_size, seed):
    """Build tf.data datasets; augment only the training data."""
    def aug(images, labels):
        images = tf.image.random_flip_left_right(images)
        images = tf.image.random_flip_up_down(images)
        images = tf.image.random_brightness(images, max_delta=25.0)
        images = tf.image.random_contrast(images, 0.85, 1.15)
        images = tf.clip_by_value(images, 0.0, 255.0)
        return images, labels

    train_ds = (
        tf.data.Dataset.from_tensor_slices((x_train, y_train))
        .shuffle(min(len(x_train), 4000), seed=seed, reshuffle_each_iteration=True)
        .batch(batch_size)
        .map(aug)
        .prefetch(tf.data.AUTOTUNE)
    )
    val_ds = tf.data.Dataset.from_tensor_slices((x_val, y_val)).batch(batch_size).prefetch(tf.data.AUTOTUNE)
    test_ds = tf.data.Dataset.from_tensor_slices((x_test, y_test)).batch(batch_size).prefetch(tf.data.AUTOTUNE)
    return train_ds, val_ds, test_ds


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train a CocoaGrade bean classifier.")
    parser.add_argument("--data-dir", default="data/synthetic", help="Folder with labels.csv and images/")
    parser.add_argument("--splits-dir", default=None, help="Folder with train/val/test.csv (default: <data-dir>/splits)")
    parser.add_argument("--reshuffle", action="store_true", help="Delete old splits and make new ones from labels.csv")
    parser.add_argument("--model-name", default="mobilenetv3small", choices=MODEL_NAMES)
    parser.add_argument("--weights", default="imagenet", help="'imagenet' for transfer learning, or 'none' for random start")
    parser.add_argument("--image-size", type=int, default=IMAGE_SIZE)
    parser.add_argument("--epochs", type=int, default=12, help="Epochs for the frozen-backbone head")
    parser.add_argument("--fine-tune-epochs", type=int, default=0, help="Extra epochs after unfreezing the backbone (e.g. 4)")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--balanced", action="store_true", help="Use class weights for rare classes")
    parser.add_argument("--patience", type=int, default=5, help="Early stopping patience on val_loss")
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--output", default=None, help="Output run folder (default: runs/<model>_<timestamp>)")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    try:
        import tensorflow as tf
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise SystemExit(
            "TensorFlow is not installed. Run: pip install 'tensorflow>=2.16' (or use Colab)."
        ) from exc

    tf.keras.utils.set_random_seed(args.seed)
    data_dir = Path(args.data_dir)
    if not (data_dir / "labels.csv").exists():
        raise SystemExit(
            f"{data_dir / 'labels.csv'} not found. Run scripts/make_synthetic_data.py for a test run, "
            "or add your labelled data (see docs/labelling_guide.md)."
        )

    splits_dir = Path(args.splits_dir) if args.splits_dir else data_dir / "splits"
    if args.reshuffle and splits_dir.exists():
        shutil.rmtree(splits_dir)
    if not (splits_dir / "train.csv").exists():
        # load_split creates the split files on first use.
        load_split(data_dir, "train", splits_dir=splits_dir, seed=args.seed)

    df_train = load_split(data_dir, "train", splits_dir=splits_dir, seed=args.seed)
    df_val = load_split(data_dir, "val", splits_dir=splits_dir, seed=args.seed)
    df_test = load_split(data_dir, "test", splits_dir=splits_dir, seed=args.seed)

    x_train, y_train = load_images(df_train, data_dir, args.image_size)
    x_val, y_val = load_images(df_val, data_dir, args.image_size)
    x_test, y_test = load_images(df_test, data_dir, args.image_size)
    print(f"Data: train={len(x_train)} val={len(x_val)} test={len(x_test)} images, size={args.image_size}")

    train_ds, val_ds, test_ds = _make_datasets(
        tf, x_train, y_train, x_val, y_val, x_test, y_test,
        args.batch_size, args.seed,
    )

    output_dir = Path(args.output) if args.output else Path("runs") / (
        f"{args.model_name}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    model = build_classifier(
        model_name=args.model_name,
        num_classes=len(CLASSES),
        image_size=args.image_size,
        weights=args.weights,
    )
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=args.lr),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.summary()

    class_weight = _balanced_class_weights(y_train, len(CLASSES)) if args.balanced else None

    history: List[dict] = []

    def callbacks(tag: str):
        return [
            tf.keras.callbacks.ModelCheckpoint(
                str(output_dir / "best_model.keras"), monitor="val_loss", save_best_only=True, verbose=1
            ),
            tf.keras.callbacks.EarlyStopping(
                monitor="val_loss", patience=args.patience, restore_best_weights=True, verbose=1
            ),
            tf.keras.callbacks.ReduceLROnPlateau(
                monitor="val_loss", factor=0.5, patience=max(1, args.patience // 2), min_lr=1e-6, verbose=1
            ),
            tf.keras.callbacks.CSVLogger(str(output_dir / f"history_{tag}.csv")),
        ]

    if args.epochs > 0:
        h = model.fit(
            train_ds, validation_data=val_ds, epochs=args.epochs,
            callbacks=callbacks("head"), class_weight=class_weight, verbose=2,
        )
        for key, values in h.history.items():
            for i, value in enumerate(values):
                if len(history) <= i:
                    history.append({})
                history[i][key] = float(value)

    if args.fine_tune_epochs > 0:
        base = base_model_of(model)
        base.trainable = True
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=args.lr * 0.1, clipnorm=1.0),
            loss="sparse_categorical_crossentropy",
            metrics=["accuracy"],
        )
        h = model.fit(
            train_ds, validation_data=val_ds, epochs=args.fine_tune_epochs,
            callbacks=callbacks("finetune"), class_weight=class_weight, verbose=2,
        )
        for i, key in enumerate(h.history.keys()):
            for j, value in enumerate(h.history[key]):
                if len(history) <= j:
                    history.append({})
                history[j][key] = float(value)

    best_path = output_dir / "best_model.keras"
    # Reload the best checkpoint so the test score matches the saved model.
    if best_path.exists():
        model = tf.keras.models.load_model(str(best_path))

    probs = predict_keras(model, x_test)
    y_pred = np.argmax(probs, axis=1)
    metrics = compute_metrics(y_test, y_pred)
    metrics["split"] = "test"

    (output_dir / "class_names.json").write_text(json.dumps(CLASSES, indent=2))
    metadata = {
        "model_name": args.model_name,
        "image_size": args.image_size,
        "class_names": CLASSES,
        "input": "RGB float32, range 0-255, shape [1, image_size, image_size, 3]",
        "weights": args.weights,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "args": vars(args),
    }
    (output_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    (output_dir / "history.json").write_text(json.dumps(history, indent=2))
    (output_dir / "test_metrics.json").write_text(json.dumps(metrics, indent=2))

    print(f"\nTest accuracy: {metrics['accuracy']:.4f}   macro F1: {metrics['macro_f1']:.4f}")
    print(f"Artifacts in: {output_dir}")
    print("Next: python -m cocoagrade.quantize --model", best_path, "--data-dir", data_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
