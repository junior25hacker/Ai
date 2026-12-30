"""Read labelled data, make sample-level splits, and load images."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Sequence, Tuple

import numpy as np
import pandas as pd
from PIL import Image

from .config import CLASSES, LABEL_COLUMNS, SEED, SPLIT_RATIOS


def load_labels(data_dir: Path | str, labels_name: str = "labels.csv") -> pd.DataFrame:
    """Load and check labels.csv.

    Required columns: filename, label, sample_id, grader, notes
    ('grader' and 'notes' may be empty strings).
    """
    data_dir = Path(data_dir)
    labels_path = data_dir / labels_name
    if not labels_path.exists():
        raise FileNotFoundError(
            f"Labels file not found: {labels_path}. "
            "See docs/labelling_guide.md for the required format."
        )
    df = pd.read_csv(labels_path, dtype=str).fillna("")
    missing = [c for c in ("filename", "label", "sample_id") if c not in df.columns]
    if missing:
        raise ValueError(f"{labels_path} is missing columns: {missing}")
    for col in LABEL_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    df = df[LABEL_COLUMNS].copy()
    df["filename"] = df["filename"].str.strip()
    df["label"] = df["label"].str.strip().str.lower()
    df["sample_id"] = df["sample_id"].str.strip()

    bad = sorted(set(df["label"]) - set(CLASSES))
    if bad:
        raise ValueError(
            f"Unknown labels in {labels_path}: {bad}. Allowed labels: {CLASSES}"
        )
    if df.empty:
        raise ValueError(f"{labels_path} has no rows.")
    if (df["sample_id"] == "").any():
        raise ValueError("Every row needs a sample_id (the cut-test sample it came from).")
    return df.reset_index(drop=True)


def make_splits(
    df: pd.DataFrame,
    data_dir: Path | str,
    ratios: Sequence[float] = SPLIT_RATIOS,
    seed: int = SEED,
) -> Dict[str, pd.DataFrame]:
    """Split by sample_id and write train.csv, val.csv, test.csv.

    Splitting by sample keeps beans from the same photo/sample together,
    so the test set contains only unseen samples.
    """
    data_dir = Path(data_dir)
    sample_ids = sorted(df["sample_id"].unique())
    n = len(sample_ids)
    if n < 3:
        raise ValueError(
            f"Need at least 3 different sample_id values to make train/val/test splits, got {n}."
        )
    rng = np.random.default_rng(seed)
    order = list(rng.permutation(sample_ids))

    n_val = max(1, int(round(n * ratios[1])))
    n_test = max(1, int(round(n * ratios[2])))
    if n - n_val - n_test < 1:
        n_val, n_test = 1, 1
    train_ids = set(order[: n - n_val - n_test])
    val_ids = set(order[n - n_val - n_test: n - n_test])
    test_ids = set(order[n - n_test:])

    splits = {
        "train": df[df["sample_id"].isin(train_ids)].reset_index(drop=True),
        "val": df[df["sample_id"].isin(val_ids)].reset_index(drop=True),
        "test": df[df["sample_id"].isin(test_ids)].reset_index(drop=True),
    }
    splits_dir = data_dir / "splits"
    splits_dir.mkdir(parents=True, exist_ok=True)
    for name, part in splits.items():
        part.to_csv(splits_dir / f"{name}.csv", index=False)
    return splits


def load_split(
    data_dir: Path | str,
    split: str,
    splits_dir: Path | str | None = None,
    seed: int = SEED,
) -> pd.DataFrame:
    """Return a split table. If no split files exist, create them from labels.csv."""
    data_dir = Path(data_dir)
    splits_dir = Path(splits_dir) if splits_dir is not None else data_dir / "splits"
    path = splits_dir / f"{split}.csv"
    if not path.exists():
        df = load_labels(data_dir)
        make_splits(df, data_dir, seed=seed)
    return pd.read_csv(path, dtype=str).fillna("")


def load_images(
    df: pd.DataFrame,
    data_dir: Path | str,
    image_size: int,
) -> Tuple[np.ndarray, np.ndarray]:
    """Load crops as float32 RGB arrays in 0..255 and integer labels (CLASSES order)."""
    data_dir = Path(data_dir)
    class_to_idx = {c: i for i, c in enumerate(CLASSES)}
    images = []
    labels = []
    missing = []
    for row in df.itertuples(index=False):
        path = data_dir / row.filename
        if not path.exists():
            missing.append(str(path))
            continue
        with Image.open(path) as im:
            im = im.convert("RGB")
            if im.size != (image_size, image_size):
                im = im.resize((image_size, image_size), Image.BILINEAR)
            images.append(np.asarray(im, dtype=np.float32))
        labels.append(class_to_idx[row.label])
    if missing:
        raise FileNotFoundError(
            f"{len(missing)} image file(s) are missing. First: {missing[:3]}"
        )
    return np.stack(images), np.asarray(labels, dtype=np.int64)
