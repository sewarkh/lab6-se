import json
from pathlib import Path

from llm.eval.run_eval import exact, normalise, quality_passes

GOLDEN = Path(__file__).resolve().parents[1] / "eval" / "golden.jsonl"


def test_golden_set_has_at_least_twenty_questions_and_five_arabic():
    rows = [json.loads(line) for line in GOLDEN.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) >= 20
    assert sum(row["lang"] == "ar" for row in rows) >= 5
    assert {row["type"] for row in rows} >= {"rag", "refusal", "tool"}


def test_exact_match_accepts_arabic_indic_digits():
    assert exact("سعر الباقة ٢٥ ديناراً", ["25"])
    assert normalise("١٢٣") == "123"


def test_exact_match_does_not_match_a_number_inside_a_larger_number():
    from llm.eval.run_eval import exact

    assert not exact("The amount is 125 JOD", ["25"])
    assert exact("The amount is 25 JOD", ["25"])


def test_quality_gate_fails_when_either_score_is_below_threshold():
    assert quality_passes(0.8, 0.7, 0.7)
    assert not quality_passes(0.69, 1.0, 0.7)
    assert not quality_passes(1.0, 0.69, 0.7)
    assert quality_passes(0.7, None, 0.7)  # --no-judge
