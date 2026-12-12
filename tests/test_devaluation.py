from collections import Counter
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from utils import (
    build_mapping, make_outcome_test_plans, make_rapid_plans, devaluation_sets,
    rapid_outcome, summarize, training_points,
)


def test_all_counterbalances():
    options = dict(seed=79079, left_key="f", right_key="j")
    for subject in range(101, 113):
        mapping = build_mapping(subject, **options)
        keys = {p.outcome_id: p.correct_key for p in mapping}
        plans = make_outcome_test_plans(mapping, cycles=2, **options)
        assert set(Counter(p.devalued_id for p in plans).values()) == {2}
        assert all(keys[p.outcome_id] == p.correct_key != keys[p.devalued_id] for p in plans)
        assert set(Counter((p.correct_key, p.left_outcome_id == p.outcome_id) for p in plans).values()) == {3}
        for phase in ("slips", "baseline"):
            ids = [p.outcome_id if phase == "slips" else p.stimulus_id for p in mapping]
            sets = devaluation_sets(ids, 6)
            assert Counter(item for pair in sets for item in pair) == Counter(ids * 2)
            for block, pair in enumerate(sets):
                rows = make_rapid_plans(mapping, phase=phase, seed=79079,
                    block_index=block, devalued=pair, repetitions=4)
                assert len(rows) == 24
                assert Counter(r.correct_key for r in rows if not r.valued) == {"f": 4, "j": 4}
                assert all(a.stimulus_id != b.stimulus_id for a, b in zip(rows, rows[1:]))


def test_scoring():
    assert [training_points(t, True) for t in (None, 1, 1.5, 2, 2.5, 2.51)] == [0, 5, 4, 3, 2, 1]
    assert rapid_outcome(True, "j", "f") == "wrong_key"
    assert rapid_outcome(True, None, "f") == "omission"
    assert rapid_outcome(False, None, "f") == "correct_withhold"
    assert rapid_outcome(False, "j", "f") == "slip"
    rows = [dict(phase="slips", value_state=state, response_made=made)
            for state, made in [("valued", True), ("devalued", False)]]
    assert summarize(rows)["slips_dsi"] == 1


def test_counts():
    for p in (ROOT / "config").glob("*.yaml"):
        cfg = yaml.safe_load(p.read_text(encoding="utf8"))["task"]
        n = cfg["training_blocks"] * cfg["training_repetitions_per_stimulus"]
        n += cfg["outcome_test_cycles"] + 2 * cfg["rapid_blocks"] * cfg["rapid_repetitions_per_stimulus"]
        assert cfg["total_trials"] == 6 * n
        assert cfg["total_blocks"] == cfg["training_blocks"] + 1 + 2 * cfg["rapid_blocks"]
