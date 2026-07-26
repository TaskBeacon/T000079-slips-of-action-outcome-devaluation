from __future__ import annotations

from typing import Any

from psyflow import StimUnit, next_trial_id, set_trial_context

from .utils import TrialPlan, training_points


def _context(unit, *, trial_id, block_id, plan, phase, deadline, keys, stim_id, extra=None):
    set_trial_context(
        unit,
        trial_id=trial_id,
        phase=phase,
        deadline_s=deadline,
        valid_keys=keys,
        block_id=block_id,
        condition_id=plan.condition_id,
        task_factors={**plan.to_dict(), "stage": phase, **(extra or {})},
        stim_id=stim_id,
    )


def _closed_box(stim_bank, fruit_asset: str, *, total_points: int | None = None):
    unit = [
        stim_bank.get("closed_box"),
        stim_bank.get("box_handle"),
        stim_bank.rebuild("fruit_icon", image=fruit_asset),
    ]
    if total_points is not None:
        unit.append(stim_bank.get_and_format("point_total", total_points=total_points))
    return unit


def _open_box(stim_bank, *, fruit_asset: str | None, points_stim=None):
    stimuli = [stim_bank.get("open_box"), stim_bank.get("open_lid")]
    if fruit_asset:
        stimuli.append(stim_bank.rebuild("fruit_icon", image=fruit_asset, pos=[0, 0.35]))
    else:
        stimuli.append(stim_bank.get("empty_box"))
    if points_stim is not None:
        stimuli.append(points_stim)
    return stimuli


def _iti(win, kb, settings, stim_bank, trigger_runtime, trial_id, block_id, plan, data, duration):
    unit = StimUnit("trial_iti", win, kb, runtime=trigger_runtime).add_stim(
        stim_bank.get("fixation")
    )
    _context(
        unit,
        trial_id=trial_id,
        block_id=block_id,
        plan=plan,
        phase="trial_iti",
        deadline=duration,
        keys=[],
        stim_id="fixation",
    )
    unit.show(
        duration=duration,
        onset_trigger=settings.triggers.get("trial_iti"),
    ).to_dict(data)


def _run_training(win, kb, settings, plan, stim_bank, trigger_runtime, trial_id, block_id, state):
    keys = [str(settings.left_key), str(settings.right_key)]
    data: dict[str, Any] = {
        "trial_id": trial_id,
        "phase": plan.phase,
        "block_id": block_id,
        **plan.to_dict(),
        "points_before": int(state["points"]),
    }
    choice = StimUnit("training_choice", win, kb, runtime=trigger_runtime).add_stim(
        _closed_box(stim_bank, plan.stimulus_asset, total_points=int(state["points"]))
    )
    deadline = float(settings.training_response_window)
    _context(
        choice,
        trial_id=trial_id,
        block_id=block_id,
        plan=plan,
        phase="training_choice",
        deadline=deadline,
        keys=keys,
        stim_id=f"closed_box_{plan.stimulus_id}",
        extra={"correct_key": plan.correct_key},
    )
    choice.capture_response(
        keys=keys,
        correct_keys=[plan.correct_key],
        duration=deadline,
        onset_trigger=settings.triggers.get("training_choice"),
        response_trigger={
            keys[0]: settings.triggers.get("training_left"),
            keys[1]: settings.triggers.get("training_right"),
        },
        timeout_trigger=settings.triggers.get("training_timeout"),
        terminate_on_response=True,
    ).to_dict(data)
    response = choice.get_state("response", None)
    rt = choice.get_state("rt", None)
    correct = response == plan.correct_key
    earned = training_points(rt, correct)
    state["points"] = int(state["points"]) + earned
    outcome = "timeout" if response is None else ("correct" if correct else "incorrect")
    data.update(
        response_key=str(response or ""),
        response_rt=rt,
        correct=correct,
        outcome=outcome,
        response_made=response is not None,
        points_earned=earned,
        points_after=int(state["points"]),
    )
    points_stim = stim_bank.get_and_format(
        "points_feedback",
        points_earned=earned,
        total_points=int(state["points"]),
    )
    feedback = StimUnit("training_feedback", win, kb, runtime=trigger_runtime).add_stim(
        _open_box(
            stim_bank,
            fruit_asset=plan.outcome_asset if correct else None,
            points_stim=points_stim,
        )
    )
    feedback_duration = float(settings.training_feedback_duration)
    _context(
        feedback,
        trial_id=trial_id,
        block_id=block_id,
        plan=plan,
        phase="training_feedback",
        deadline=feedback_duration,
        keys=[],
        stim_id=f"feedback_{outcome}",
        extra={"correct": correct, "points_earned": earned},
    )
    feedback.show(
        duration=feedback_duration,
        onset_trigger=settings.triggers.get(f"training_feedback_{outcome}"),
    ).to_dict(data)
    _iti(
        win,
        kb,
        settings,
        stim_bank,
        trigger_runtime,
        trial_id,
        block_id,
        plan,
        data,
        float(settings.training_iti),
    )
    return data


def _run_outcome_test(win, kb, settings, plan, stim_bank, trigger_runtime, trial_id, block_id):
    keys = [str(settings.left_key), str(settings.right_key)]
    positions = (-5.0, 5.0)
    stimuli = []
    for side, asset, identity, x in (
        ("left", plan.left_outcome_asset, plan.left_outcome_id, positions[0]),
        ("right", plan.right_outcome_asset, plan.right_outcome_id, positions[1]),
    ):
        stimuli.extend(
            [
                stim_bank.rebuild("choice_open_box", pos=[x, 0]),
                stim_bank.rebuild("choice_open_lid", pos=[x, 2.1]),
                stim_bank.rebuild("choice_fruit_icon", image=asset, pos=[x, 0.3]),
                stim_bank.get(f"{side}_choice_label"),
            ]
        )
        if identity == plan.devalued_id:
            stimuli.append(stim_bank.rebuild("devalue_mark", pos=[x, 0.3]))
    data: dict[str, Any] = {
        "trial_id": trial_id,
        "phase": plan.phase,
        "block_id": block_id,
        **plan.to_dict(),
    }
    choice = StimUnit("outcome_choice", win, kb, runtime=trigger_runtime).add_stim(stimuli)
    deadline = float(settings.outcome_response_window)
    _context(
        choice,
        trial_id=trial_id,
        block_id=block_id,
        plan=plan,
        phase="outcome_choice",
        deadline=deadline,
        keys=keys,
        stim_id=f"outcome_pair_{plan.left_outcome_id}_{plan.right_outcome_id}",
        extra={"correct_key": plan.correct_key},
    )
    choice.capture_response(
        keys=keys,
        correct_keys=[plan.correct_key],
        duration=deadline,
        onset_trigger=settings.triggers.get("outcome_choice"),
        response_trigger={
            keys[0]: settings.triggers.get("outcome_left"),
            keys[1]: settings.triggers.get("outcome_right"),
        },
        timeout_trigger=settings.triggers.get("outcome_timeout"),
        terminate_on_response=True,
    ).to_dict(data)
    response = choice.get_state("response", None)
    correct = response == plan.correct_key
    data.update(
        response_key=str(response or ""),
        response_rt=choice.get_state("rt", None),
        response_made=response is not None,
        correct=correct,
        outcome="timeout" if response is None else ("correct" if correct else "incorrect"),
        points_earned=0,
    )
    _iti(
        win,
        kb,
        settings,
        stim_bank,
        trigger_runtime,
        trial_id,
        block_id,
        plan,
        data,
        float(settings.outcome_iti),
    )
    return data


def _run_rapid(win, kb, settings, plan, stim_bank, trigger_runtime, trial_id, block_id):
    keys = [str(settings.left_key), str(settings.right_key)]
    data: dict[str, Any] = {
        "trial_id": trial_id,
        "phase": plan.phase,
        "block_id": block_id,
        **plan.to_dict(),
    }
    choice = StimUnit("rapid_choice", win, kb, runtime=trigger_runtime).add_stim(
        _closed_box(stim_bank, plan.stimulus_asset)
    )
    deadline = float(settings.rapid_response_window)
    _context(
        choice,
        trial_id=trial_id,
        block_id=block_id,
        plan=plan,
        phase="rapid_choice",
        deadline=deadline,
        keys=keys,
        stim_id=f"closed_box_{plan.stimulus_id}",
        extra={"correct_key": plan.correct_key, "valued": bool(plan.valued)},
    )
    choice.capture_response(
        keys=keys,
        correct_keys=[plan.correct_key] if plan.valued else [],
        duration=deadline,
        onset_trigger=settings.triggers.get(
            f"{plan.phase}_{'valued' if plan.valued else 'devalued'}"
        ),
        response_trigger={
            keys[0]: settings.triggers.get("rapid_left"),
            keys[1]: settings.triggers.get("rapid_right"),
        },
        timeout_trigger=settings.triggers.get("rapid_withhold"),
        terminate_on_response=False,
    ).to_dict(data)
    response = choice.get_state("response", None)
    correct = response == plan.correct_key if plan.valued else response is None
    data.update(
        response_key=str(response or ""),
        response_rt=choice.get_state("rt", None),
        response_made=response is not None,
        correct=correct,
        slip=bool(not plan.valued and response is not None),
        omission=bool(plan.valued and response is None),
        outcome=(
            "correct_go"
            if plan.valued and correct
            else "omission"
            if plan.valued
            else "correct_withhold"
            if correct
            else "slip"
        ),
        points_earned=0,
    )
    _iti(
        win,
        kb,
        settings,
        stim_bank,
        trigger_runtime,
        trial_id,
        block_id,
        plan,
        data,
        float(settings.rapid_iti),
    )
    return data


def run_trial(
    win,
    kb,
    settings,
    condition,
    stim_bank,
    state,
    trigger_runtime,
    block_id=None,
    block_idx=None,
):
    if not isinstance(condition, TrialPlan):
        raise TypeError("Slips-of-action task requires a TrialPlan")
    plan = condition
    trial_id = next_trial_id()
    block_name = str(block_id or plan.phase)
    if plan.phase == "training":
        return _run_training(
            win, kb, settings, plan, stim_bank, trigger_runtime, trial_id, block_name, state
        )
    if plan.phase == "outcome_devaluation":
        return _run_outcome_test(
            win, kb, settings, plan, stim_bank, trigger_runtime, trial_id, block_name
        )
    return _run_rapid(
        win, kb, settings, plan, stim_bank, trigger_runtime, trial_id, block_name
    )
