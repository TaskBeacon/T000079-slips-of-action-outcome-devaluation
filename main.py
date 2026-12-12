from __future__ import annotations

from contextlib import nullcontext
from functools import partial
from pathlib import Path

import pandas as pd
from psychopy import core
from psyflow import (
    BlockUnit,
    StimBank,
    StimUnit,
    SubInfo,
    TaskSettings,
    context_from_config,
    initialize_exp,
    initialize_triggers,
    load_config,
    parse_task_run_options,
    runtime_context,
    set_trial_context,
    reset_trial_counter,
)

from src.utils import overview_order
from src import (
    build_mapping,
    devaluation_sets,
    make_outcome_test_plans,
    make_rapid_plans,
    make_training_plans,
    run_trial,
    summarize,
)

MODES = ("human", "qa", "sim")
DEFAULT_CONFIG_BY_MODE = {
    "human": "config/config.yaml",
    "qa": "config/config_qa.yaml",
    "sim": "config/config_scripted_sim.yaml",
}


def _run_block(name, index, plans, settings, win, kb, bank, triggers, state, sink):
    (
        BlockUnit(
            block_id=name,
            block_idx=index,
            settings=settings,
            window=win,
            keyboard=kb,
        )
        .add_condition(plans)
        .on_start(lambda _: triggers.send(settings.triggers.get("block_start")))
        .on_end(lambda _: triggers.send(settings.triggers.get("block_end")))
        .run_trial(
            partial(
                run_trial,
                stim_bank=bank,
                state=state,
                trigger_runtime=triggers,
                block_id=name,
                block_idx=index,
            )
        )
        .to_dict(sink)
    )


def _show_overview(*, block_index, phase, devalued, mapping, settings, win, kb, bank, triggers):
    positions = [list(position) for position in settings.overview_positions]
    stimuli = [bank.get(f"{phase}_overview_heading")]
    order = overview_order(mapping, phase, block_index, int(settings.random_seed))
    for pair, position in zip(order, positions):
        identity = pair.outcome_id if phase == "slips" else pair.stimulus_id
        asset = pair.outcome_asset if phase == "slips" else pair.stimulus_asset
        stimuli.extend(
            [
                bank.rebuild("overview_card", pos=position),
                bank.rebuild("overview_fruit_icon", image=asset, pos=position),
            ]
        )
        if identity in devalued:
            stimuli.append(bank.rebuild("overview_devalue_mark", pos=position))
    unit = StimUnit("devaluation_overview", win, kb, runtime=triggers).add_stim(stimuli)
    set_trial_context(
        unit, trial_id=f"{phase}_overview_{block_index + 1}", phase="devaluation_overview",
        deadline_s=float(settings.devaluation_overview_duration), valid_keys=[],
        block_id=f"{phase}_{block_index + 1}", condition_id=f"{phase}_overview",
        task_factors={"stage": "devaluation_overview", "rapid_phase": phase,
                      "devalued_id": "|".join(devalued)},
        stim_id=f"{phase}_overview",
    )
    unit.show(
        duration=float(settings.devaluation_overview_duration),
        onset_trigger=settings.triggers.get("devaluation_overview"),
    )


def _subject_number(subject, fallback):
    digits = "".join(character for character in str(subject.get("subject_id", "")) if character.isdigit())
    return int(digits) if digits else int(fallback)


def run(options):
    root = Path(__file__).resolve().parent
    config = load_config(str(options.config_path))
    output_dir, scope, context = None, nullcontext(), None
    if options.mode in ("qa", "sim"):
        context = context_from_config(task_dir=root, config=config, mode=options.mode)
        output_dir, scope = context.output_dir, runtime_context(context)

    with scope:
        if options.mode == "qa":
            subject = {"subject_id": "qa"}
        elif options.mode == "sim":
            subject = {"subject_id": str(context.session.participant_id or "sim")}
        else:
            subject = SubInfo(config["subform_config"]).collect()

        settings = TaskSettings.from_dict(config["task_config"])
        settings.run_mode = options.mode
        if output_dir is not None:
            settings.save_path = str(output_dir)
        settings.add_subinfo(subject)
        if output_dir is not None:
            output_dir.mkdir(parents=True, exist_ok=True)
            settings.res_file = str(output_dir / f"{options.mode}_trace.csv")
            settings.log_file = str(output_dir / f"{options.mode}_psychopy.log")
            settings.json_file = str(output_dir / f"{options.mode}_settings.json")

        settings.triggers = config["trigger_config"]
        triggers = (
            initialize_triggers(mock=True)
            if options.mode in ("qa", "sim")
            else initialize_triggers(config)
        )
        win, kb = initialize_exp(settings)
        bank = StimBank(win, config["stim_config"]).preload_all()
        settings.save_to_json()
        triggers.send(settings.triggers.get("experiment_start"))

        reset_trial_counter()
        def page(name, **fields):
            unit = StimUnit(name, win, kb, runtime=triggers)
            unit.add_stim(bank.get_and_format(name, **fields) if fields else bank.get(name))
            set_trial_context(
                unit, trial_id=name, phase=name, valid_keys=["space"], deadline_s=None,
                block_id=name, condition_id=name, task_factors={"stage": name}, stim_id=name,
            )
            unit.wait_and_continue(terminate=name == "good_bye")

        page("instruction")
        seed = int(settings.random_seed)
        mapping = build_mapping(
            subject.get("subject_id"),
            seed=seed,
            left_key=str(settings.left_key),
            right_key=str(settings.right_key),
        )
        state = {"points": 0}
        rows = []

        for block_index in range(int(settings.training_blocks)):
            _run_block(
                f"training_{block_index + 1}",
                block_index,
                make_training_plans(
                    mapping,
                    block_index=block_index,
                    repetitions=int(settings.training_repetitions_per_stimulus),
                    seed=seed,
                ),
                settings,
                win,
                kb,
                bank,
                triggers,
                state,
                rows,
            )
            if block_index < int(settings.training_blocks) - 1:
                page(
                    "training_break", completed=block_index + 1,
                    total=int(settings.training_blocks), total_points=int(state["points"]),
                )

        page("outcome_instruction")
        _run_block(
            "outcome_devaluation",
            0,
            make_outcome_test_plans(
                mapping,
                cycles=int(settings.outcome_test_cycles),
                seed=seed,
                left_key=str(settings.left_key),
                right_key=str(settings.right_key),
            ),
            settings,
            win,
            kb,
            bank,
            triggers,
            state,
            rows,
        )

        test_order = (
            ("slips", "baseline")
            if _subject_number(subject, seed) % 2 == 0
            else ("baseline", "slips")
        )
        for phase in test_order:
            page(f"{phase}_instruction")
            identities = [
                pair.outcome_id if phase == "slips" else pair.stimulus_id
                for pair in mapping
            ]
            sets = devaluation_sets(identities, int(settings.rapid_blocks))
            for block_index, devalued in enumerate(sets):
                _show_overview(
                    block_index=block_index,
                    phase=phase,
                    devalued=devalued,
                    mapping=mapping,
                    settings=settings,
                    win=win,
                    kb=kb,
                    bank=bank,
                    triggers=triggers,
                )
                _run_block(
                    f"{phase}_{block_index + 1}",
                    block_index,
                    make_rapid_plans(
                        mapping,
                        phase=phase,
                        block_index=block_index,
                        repetitions=int(settings.rapid_repetitions_per_stimulus),
                        devalued=devalued,
                        seed=seed,
                    ),
                    settings,
                    win,
                    kb,
                    bank,
                    triggers,
                    state,
                    rows,
                )

        metrics = summarize(rows)
        rows[-1].update(metrics)
        page(
            "good_bye",
            total_points=int(metrics["total_points"]),
            training_accuracy=f"{metrics['training_accuracy']:.1%}",
            outcome_accuracy=f"{metrics['outcome_accuracy']:.1%}",
        )
        triggers.send(settings.triggers.get("experiment_end"))
        pd.DataFrame(rows).to_csv(settings.res_file, index=False)
        triggers.close()
        core.quit()


def main():
    run(
        parse_task_run_options(
            task_root=Path(__file__).resolve().parent,
            description="Run the Slips-of-Action / Outcome Devaluation Task",
            default_config_by_mode=DEFAULT_CONFIG_BY_MODE,
            modes=MODES,
        )
    )


if __name__ == "__main__":
    main()
