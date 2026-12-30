"""Turn bean class counts into percentages, a grade, and advice.

Pure Python: no TensorFlow or OpenCV needed, so it is easy to test
and easy to copy into the mobile app.
"""

from __future__ import annotations

from typing import Dict, Iterable, List, Mapping

from .config import CLASSES, GRADE_LIMITS, GRADING_NOTES


def _check_counts(counts: Mapping[str, int]) -> Dict[str, int]:
    unknown = [k for k in counts if k not in CLASSES]
    if unknown:
        raise ValueError(f"Unknown class names: {unknown}. Allowed: {CLASSES}")
    clean: Dict[str, int] = {}
    for cls in CLASSES:
        value = counts.get(cls, 0)
        if value < 0:
            raise ValueError(f"Count for {cls} must be >= 0, got {value}")
        clean[cls] = int(value)
    return clean


def summarise_counts(counts: Mapping[str, int]) -> Dict[str, object]:
    """Return totals, counts, and rounded percentages per class."""
    clean = _check_counts(counts)
    total = sum(clean.values())
    if total == 0:
        raise ValueError("Sample has no beans. Counts are all zero.")
    percentages = {
        cls: round(100.0 * clean[cls] / total, 1) for cls in CLASSES
    }
    return {"total": total, "counts": clean, "percentages": percentages}


def grade_from_percentages(percentages: Mapping[str, float]) -> str:
    """Return the grade name from the percentage table in config."""
    for rule in GRADE_LIMITS:
        limits = rule["max"]
        if all(percentages.get(cls, 0.0) <= limit for cls, limit in limits.items()):
            return rule["grade"]
    return "Sub-standard"


def build_advice(percentages: Mapping[str, float], grade: str) -> List[str]:
    """Plain-language advice rules. Edit freely; keep them short and clear."""
    advice: List[str] = []

    if percentages.get("mouldy", 0.0) > 0:
        advice.append(
            "Remove all mouldy beans and keep them apart from healthy beans."
        )
    if percentages.get("mouldy", 0.0) > 3.0:
        advice.append(
            "Dry the batch well (sun or dryer) and store it in a dry, ventilated place."
        )

    if (
        percentages.get("under_fermented", 0.0) + percentages.get("slaty", 0.0)
    ) > 10.0:
        advice.append(
            "Ferment the next batch longer (about 5-7 days), turn the beans "
            "regularly, and drain the juice."
        )

    if percentages.get("insect_damaged", 0.0) > 3.0:
        advice.append(
            "Check the storage place for insects. Clean it and use dry, "
            "airtight (hermetic) bags."
        )

    if percentages.get("broken", 0.0) > 5.0:
        advice.append(
            "Cut the beans more carefully. Broken halves cannot be judged and lower the result."
        )

    if grade == "Grade I":
        advice.append(
            "Good quality for sale. Keep the beans dry and store them off the floor and away from walls."
        )
    elif grade == "Grade II":
        advice.append(
            "Fair quality. Sort out the bad beans to raise the grade before selling."
        )
    else:
        advice.append(
            "Low quality. Improve fermentation and drying, and do not mix these beans with good cocoa."
        )
    return advice


def grade_sample(counts: Mapping[str, int]) -> Dict[str, object]:
    """Full result for one sample: counts, percentages, grade, advice, notes."""
    summary = summarise_counts(counts)
    grade = grade_from_percentages(summary["percentages"])  # type: ignore[arg-type]
    result = dict(summary)
    result["grade"] = grade
    result["advice"] = build_advice(summary["percentages"], grade)  # type: ignore[arg-type]
    result["notes"] = list(GRADING_NOTES)
    return result


def format_percentages(result: Mapping[str, object]) -> Iterable[str]:
    """Small helper for console output."""
    percentages: Mapping[str, float] = result["percentages"]  # type: ignore[assignment]
    for cls in CLASSES:
        yield f"{cls:>15}: {percentages[cls]:5.1f}%"
