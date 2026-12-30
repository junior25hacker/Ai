"""Create fake bean crops so the pipeline can be tested before real data arrives.

    python scripts/make_synthetic_data.py
    python scripts/make_synthetic_data.py --out data/synthetic --per-class 12 --samples 4

WARNING: these images are NOT real cocoa. Use them only for code tests.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cocoagrade.synthetic import generate_synthetic_dataset  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=str(ROOT / "data" / "synthetic"))
    parser.add_argument("--per-class", type=int, default=12)
    parser.add_argument("--samples", type=int, default=4)
    parser.add_argument("--image-size", type=int, default=128)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    df = generate_synthetic_dataset(
        Path(args.out),
        n_per_class=args.per_class,
        n_samples=args.samples,
        image_size=args.image_size,
        seed=args.seed,
    )
    print(f"Wrote {len(df)} fake images and labels.csv to {args.out}")
    print("Next:")
    print(f"  python -m cocoagrade.train --data-dir {args.out} --weights none --epochs 1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
