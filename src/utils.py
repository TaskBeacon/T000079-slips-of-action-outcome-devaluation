from __future__ import annotations

from dataclasses import asdict, dataclass
import random
from typing import Any, Iterable


FRUIT_IDS = (
    "apple",
    "banana",
    "cherries",
    "grapes",
    "lemon",
    "orange",
    "pear",
    "pineapple",
    "strawberry",
    "watermelon",
    "plum",
    "peach",
)


@dataclass(frozen=True)
class FruitPair:
    stimulus_id: str
    outcome_id: str
    correct_key: str

    @property
    def stimulus_asset(self) -> str:
        return f"assets/fruits/{self.stimulus_id}.png"

    @property
    def outcome_asset(self) -> str:
        return f"assets/fruits/{self.outcome_id}.png"


@dataclass(frozen=True)
class TrialPlan:
    phase: str
    block_index: int
    trial_index: int
    condition_id: str
    stimulus_id: str = ""
    outcome_id: str = ""
    stimulus_asset: str = ""
    outcome_asset: str = ""
    correct_key: str = ""
    valued: bool | None = None
    devalued_id: str = ""
    left_outcome_id: str = ""
    right_outcome_id: str = ""
    left_outcome_asset: str = ""
    right_outcome_asset: str = ""

    def __str__(self):
        return self.condition_id

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["value_state"] = (
            "not_applicable"
            if self.valued is None
            else ("valued" if self.valued else "devalued")
        )
        return payload


def _subject_number(subject_id: Any, fallback: int) -> int:
    digits = "".join(character for character in str(subject_id) if character.isdigit())
    return int(digits) if digits else int(fallback)


def build_mapping(subject_id: Any, *, seed: int, left_key: str, right_key: str) -> list[FruitPair]:
    group = _subject_number(subject_id, seed) % 12
    stimuli = list(FRUIT_IDS[:6])
    outcomes = list(FRUIT_IDS[6:])
    shift = group % 6
    outcomes = outcomes[shift:] + outcomes[:shift]
    if group >= 6:
        outcomes.reverse()
    keys = [left_key, right_key] * 3
    keys = keys[shift:] + keys[:shift]
    return [
        FruitPair(stimulus_id=stimulus, outcome_id=outcome, correct_key=key)
        for stimulus, outcome, key in zip(stimuli, outcomes, keys)
    ]


def _shuffle_without_immediate_repeat(items: Iterable[FruitPair], rng: random.Random) -> list[FruitPair]:
    pool = list(items)
    # Restart the permutation if the final pair would repeat.
    if len({p.stimulus_id for p in pool}) < 2 and len(pool) > 1:
        raise ValueError("At least two distinct fruits are required")
    for _ in range(1000):
        rng.shuffle(pool)
        if all(a != b for a, b in zip(pool, pool[1:])):
            return pool
    raise ValueError("Unable to avoid immediate repeats")


def make_training_plans(
    mapping: list[FruitPair],
    *,
    block_index: int,
    repetitions: int,
    seed: int,
) -> list[TrialPlan]:
    rng = random.Random(int(seed) + int(block_index) * 1009 + 79)
    ordered = _shuffle_without_immediate_repeat(mapping * int(repetitions), rng)
    return [
        TrialPlan(
            phase="training",
            block_index=block_index,
            trial_index=index,
            condition_id=f"training_b{block_index + 1:02d}_t{index + 1:02d}_{pair.stimulus_id}",
            stimulus_id=pair.stimulus_id,
            outcome_id=pair.outcome_id,
            stimulus_asset=pair.stimulus_asset,
            outcome_asset=pair.outcome_asset,
            correct_key=pair.correct_key,
        )
        for index, pair in enumerate(ordered)
    ]


def make_outcome_test_plans(
    mapping: list[FruitPair],
    *,
    cycles: int,
    seed: int,
    left_key: str,
    right_key: str,
) -> list[TrialPlan]:
    left_pairs = [pair for pair in mapping if pair.correct_key == left_key]
    right_pairs = [pair for pair in mapping if pair.correct_key == right_key]
    base: list[tuple[FruitPair, FruitPair, FruitPair]] = []
    for index, pair in enumerate(left_pairs):
        base.append((pair, right_pairs[index % len(right_pairs)], pair))
    for index, pair in enumerate(right_pairs):
        base.append((left_pairs[(index + 1) % len(left_pairs)], pair, pair))
    rng = random.Random(int(seed) + 7901)
    # Reverse each pair on its second presentation. Display side cannot
    # identify the trained action or predict which outcome remains valued.
    trials = [
        (b, a, devalued) if (cycle + i) % 2 else (a, b, devalued)
        for cycle in range(int(cycles))
        for i, (a, b, devalued) in enumerate(base)
    ]
    rng.shuffle(trials)
    plans = []
    for index, (left_pair, right_pair, devalued_pair) in enumerate(trials):
        correct_key = right_key if devalued_pair.correct_key == left_key else left_key
        plans.append(
            TrialPlan(
                phase="outcome_devaluation",
                block_index=0,
                trial_index=index,
                condition_id=f"outcome_t{index + 1:02d}_devalue_{devalued_pair.outcome_id}",
                correct_key=correct_key,
                outcome_id=(right_pair if devalued_pair == left_pair else left_pair).outcome_id,
                valued=True,
                devalued_id=devalued_pair.outcome_id,
                left_outcome_id=left_pair.outcome_id,
                right_outcome_id=right_pair.outcome_id,
                left_outcome_asset=left_pair.outcome_asset,
                right_outcome_asset=right_pair.outcome_asset,
            )
        )
    return plans


def devaluation_sets(ids: list[str], block_count: int) -> list[tuple[str, str]]:
    if len(ids) != 6:
        raise ValueError("Slips-of-action task requires exactly six identities")
    pattern = ((0, 1), (2, 3), (4, 5), (0, 3), (2, 5), (4, 1))
    return [
        (ids[first], ids[second])
        for first, second in (pattern[index % len(pattern)] for index in range(int(block_count)))
    ]


def make_rapid_plans(
    mapping: list[FruitPair],
    *,
    phase: str,
    block_index: int,
    repetitions: int,
    devalued: tuple[str, str],
    seed: int,
) -> list[TrialPlan]:
    if phase not in {"slips", "baseline"}:
        raise ValueError(f"Unsupported rapid phase: {phase}")
    rng = random.Random(int(seed) + int(block_index) * 2053 + (179 if phase == "slips" else 379))
    ordered = _shuffle_without_immediate_repeat(mapping * int(repetitions), rng)
    plans = []
    for index, pair in enumerate(ordered):
        identity = pair.outcome_id if phase == "slips" else pair.stimulus_id
        valued = identity not in devalued
        plans.append(
            TrialPlan(
                phase=phase,
                block_index=block_index,
                trial_index=index,
                condition_id=f"{phase}_b{block_index + 1:02d}_t{index + 1:02d}_{'valued' if valued else 'devalued'}_{pair.stimulus_id}",
                stimulus_id=pair.stimulus_id,
                outcome_id=pair.outcome_id,
                stimulus_asset=pair.stimulus_asset,
                outcome_asset=pair.outcome_asset,
                correct_key=pair.correct_key,
                valued=valued,
                devalued_id="|".join(devalued),
            )
        )
    return plans


def overview_order(mapping, phase, block_index, seed):
    order = list(mapping)
    random.Random(seed + 3011 * block_index + (473 if phase == "slips" else 479)).shuffle(order)
    return order


def rapid_outcome(valued, response, trained_key):
    if not valued:
        return "correct_withhold" if response is None else "slip"
    if response is None:
        return "omission"
    return "correct_go" if response == trained_key else "wrong_key"


def training_points(rt: float | None, correct: bool) -> int:
    if not correct or rt is None:
        return 0
    if rt <= 1.0:
        return 5
    if rt <= 1.5:
        return 4
    if rt <= 2.0:
        return 3
    if rt <= 2.5:
        return 2
    return 1


def summarize(rows: list[dict[str, Any]]) -> dict[str, float]:
    def rate(items: list[dict[str, Any]], field: str) -> float:
        return (
            sum(str(item.get(field)).lower() == "true" for item in items) / len(items)
            if items
            else 0.0
        )

    training = [row for row in rows if row.get("phase") == "training"]
    outcome = [row for row in rows if row.get("phase") == "outcome_devaluation"]
    metrics: dict[str, float] = {
        "training_accuracy": rate(training, "correct"),
        "outcome_accuracy": rate(outcome, "correct"),
        "total_points": float(sum(int(row.get("points_earned", 0) or 0) for row in training)),
    }
    for phase in ("slips", "baseline"):
        phase_rows = [row for row in rows if row.get("phase") == phase]
        valued = [row for row in phase_rows if row.get("value_state") == "valued"]
        devalued = [row for row in phase_rows if row.get("value_state") == "devalued"]
        valued_rate = rate(valued, "response_made")
        devalued_rate = rate(devalued, "response_made")
        metrics[f"{phase}_valued_response_rate"] = valued_rate
        metrics[f"{phase}_devalued_response_rate"] = devalued_rate
        metrics[f"{phase}_dsi"] = valued_rate - devalued_rate
    return metrics
