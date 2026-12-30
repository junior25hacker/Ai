from pathlib import Path

import pandas as pd
import pytest

from cocoagrade.config import CLASSES, LABEL_COLUMNS
from cocoagrade.dataset import load_labels, make_splits
from cocoagrade.synthetic import generate_synthetic_dataset


def test_generate_dataset_creates_valid_labels(tmp_path: Path):
    out = tmp_path / "synthetic"
    df = generate_synthetic_dataset(out, n_per_class=4, n_samples=5, image_size=64, seed=7)
    assert len(df) == len(CLASSES) * 4 * 5
    assert list(df.columns) == LABEL_COLUMNS
    assert (out / "labels.csv").exists()
    for fname in df["filename"]:
        assert (out / fname).exists()
    loaded = load_labels(out)
    assert len(loaded) == len(df)


def test_split_by_sample_is_disjoint_and_complete(tmp_path: Path):
    out = tmp_path / "synthetic"
    df = generate_synthetic_dataset(out, n_per_class=3, n_samples=5, image_size=48, seed=3)
    splits = make_splits(df, out, seed=42)
    train, val, test = splits["train"], splits["val"], splits["test"]
    assert len(train) > 0 and len(val) > 0 and len(test) > 0
    assert len(train) + len(val) + len(test) == len(df)

    train_ids = set(train["sample_id"])
    val_ids = set(val["sample_id"])
    test_ids = set(test["sample_id"])
    assert train_ids.isdisjoint(val_ids)
    assert train_ids.isdisjoint(test_ids)
    assert val_ids.isdisjoint(test_ids)
    assert train_ids | val_ids | test_ids == set(df["sample_id"])
    for name in ("train", "val", "test"):
        assert (out / "splits" / f"{name}.csv").exists()


def test_split_needs_at_least_three_samples(tmp_path: Path):
    df = pd.DataFrame(
        [{"filename": "a.png", "label": "slaty", "sample_id": "S1", "grader": "", "notes": ""}]
        * 3
    )
    with pytest.raises(ValueError, match="at least 3"):
        make_splits(df, tmp_path)


def test_unknown_label_is_rejected(tmp_path: Path):
    (tmp_path / "labels.csv").write_text(
        "filename,label,sample_id,grader,notes\n"
        "a.png,good_bean,S1,, \n"
    )
    with pytest.raises(ValueError, match="Unknown labels"):
        load_labels(tmp_path)


def test_missing_labels_file_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        load_labels(tmp_path)
