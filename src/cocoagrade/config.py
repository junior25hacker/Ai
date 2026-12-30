"""Central settings for CocoaGrade.

Change values here, not in the scripts, so the whole project stays in sync.
"""

from pathlib import Path

# Repo root when the package is used from the source tree (src/cocoagrade/config.py).
ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
RUNS_DIR = ROOT / "runs"

# Fixed class order. Never reorder: label indices and saved models depend on it.
CLASSES = [
    "well_fermented",
    "under_fermented",
    "slaty",
    "mouldy",
    "insect_damaged",
    "broken",
]

CLASS_LABELS = {
    "well_fermented": "Well-fermented",
    "under_fermented": "Under-fermented",
    "slaty": "Slaty",
    "mouldy": "Mouldy",
    "insect_damaged": "Insect-damaged",
    "broken": "Broken / unusable",
}

# Required columns in every labels.csv file.
LABEL_COLUMNS = ["filename", "label", "sample_id", "grader", "notes"]

# Model input size (square RGB image, pixels).
IMAGE_SIZE = 128

# Reproducibility.
SEED = 42

# Sample-level split (grouped by sample_id to avoid leakage between splits).
SPLIT_RATIOS = (0.70, 0.15, 0.15)

# ---------------------------------------------------------------------------
# STARTER grading limits (percent of beans in the sample).
# These are simple starter values written for the project plan.
# CONFIRM THEM with IRAD / MINADER / the official standard (e.g. ISO 2451)
# before the final evaluation, then update this table only.
# Order matters: first matching grade wins.
# ---------------------------------------------------------------------------
GRADE_LIMITS = [
    {
        "grade": "Grade I",
        "max": {
            "mouldy": 3.0,
            "slaty": 3.0,
            "insect_damaged": 3.0,
            "under_fermented": 10.0,
            "broken": 3.0,
        },
    },
    {
        "grade": "Grade II",
        "max": {
            "mouldy": 5.0,
            "slaty": 8.0,
            "insect_damaged": 5.0,
            "under_fermented": 20.0,
            "broken": 5.0,
        },
    },
]

GRADING_NOTES = [
    "Grading limits are starter values for the project; confirm them with an official standard.",
    "Advice is a guide only. The official grade comes from a trained grader.",
]
