import pytest

from cocoagrade.config import CLASSES
from cocoagrade.grading import grade_from_percentages, grade_sample, summarise_counts


def counts(**kwargs):
    base = {c: 0 for c in CLASSES}
    base.update(kwargs)
    return base


def test_plan_example_is_grade_two():
    result = grade_sample(
        counts(well_fermented=78, under_fermented=12, slaty=5, mouldy=2,
               insect_damaged=2, broken=1)
    )
    assert result["total"] == 100
    assert result["grade"] == "Grade II"
    assert result["percentages"]["well_fermented"] == 78.0
    assert result["percentages"]["slaty"] == 5.0
    assert any("Fair quality" in line for line in result["advice"])


def test_good_sample_is_grade_one():
    result = grade_sample(
        counts(well_fermented=94, under_fermented=3, slaty=1, mouldy=1, insect_damaged=1)
    )
    assert result["grade"] == "Grade I"
    assert any("Good quality" in line for line in result["advice"])


def test_high_mould_is_substandard_with_advice():
    result = grade_sample(
        counts(well_fermented=70, under_fermented=10, slaty=5, mouldy=10,
               insect_damaged=3, broken=2)
    )
    assert result["grade"] == "Sub-standard"
    joined = " ".join(result["advice"])
    assert "Remove all mouldy beans" in joined
    assert "Dry the batch well" in joined


def test_missing_classes_are_zero():
    summary = summarise_counts({"well_fermented": 10})
    assert summary["total"] == 10
    assert summary["counts"]["mouldy"] == 0
    assert summary["percentages"]["well_fermented"] == 100.0


def test_percentages_add_up():
    summary = summarise_counts(counts(well_fermented=1, under_fermented=1, slaty=1))
    total = sum(summary["percentages"].values())
    assert 99.0 <= total <= 101.0


def test_empty_sample_raises():
    with pytest.raises(ValueError, match="no beans"):
        grade_sample(counts())


def test_negative_count_raises():
    with pytest.raises(ValueError, match=">= 0"):
        summarise_counts(counts(well_fermented=-1))


def test_unknown_class_raises():
    bad = counts(well_fermented=5)
    bad["purple_bean"] = 3
    with pytest.raises(ValueError, match="Unknown class"):
        grade_sample(bad)


def test_grade_from_percentages_direct():
    assert grade_from_percentages({"mouldy": 0}) == "Grade I"
    assert grade_from_percentages({"mouldy": 4.5}) == "Grade II"
    assert grade_from_percentages({"mouldy": 9.0}) == "Sub-standard"
