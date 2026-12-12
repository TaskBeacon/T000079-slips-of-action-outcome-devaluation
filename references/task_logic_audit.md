# Task Logic Audit

This audit was derived directly from the selected papers before task code was written. The implementation uses the standard-only six-pair fruit-box variant and retains the original devaluation, slips-of-action, and stimulus-devaluation control logic.

## 1. Paradigm Intent

- Task: Slips-of-Action / Outcome Devaluation Task.
- Primary construct: relative balance of goal-directed outcome-sensitive control and stimulus-response habitual control.
- Manipulated factors: phase (`training`, `outcome_devaluation`, `slips`, `baseline`), current value (`valued`, `devalued`), response side (`left`, `right`), and fruit identity.
- Dependent measures: training accuracy and response time, outcome-action knowledge accuracy, valued response rate, devalued response rate (slips), devaluation sensitivity index (valued response percentage minus devalued response percentage), and the matched stimulus-devaluation baseline index.
- Key citations: `W2146676986` (primary protocol), `W2086685463` (slips/baseline interpretation), `W2785310965` (standard-only adaptation and habit-induction limits), and `W2162158577` (independent validation).

## 2. Block/Trial Workflow

### Block Structure

- Instrumental training: 6 blocks × 12 trials; every one of six discriminative fruit stimuli appears twice per block.
- Instructed outcome-devaluation test: 1 block × 12 trials; each trial shows one left-associated and one right-associated outcome, with one crossed out.
- Slips-of-action test: 6 blocks × 24 trials; each stimulus appears four times per block. Two of six outcomes are crossed out for 10 s before each block; every outcome is devalued in two blocks.
- Baseline stimulus-devaluation control: 6 blocks × 24 trials, structurally matched to slips-of-action, but the discriminative stimuli rather than outcomes are crossed out.
- Test order: slips and baseline are counterbalanced by participant ID parity.
- Randomization/counterbalancing: deterministic participant mapping assigns six stimulus fruits to six distinct outcome fruits, balances three left and three right correct responses, rotates identities by participant counterbalance group, and shuffles trials from documented seeds. Training and rapid blocks reject adjacent repeats within each block.
- Condition weight policy: not applicable. The required exact per-fruit repetitions and rotating devaluation sets are preplanned rather than sampled from independent label weights.
- Condition generation method: custom preplanned generator in `src/utils.py`. Simple condition labels cannot express the mandatory six-item mapping, balanced left/right responses, exact repetitions, participant counterbalancing, and block-level devaluation schedule.
- Generated condition shape: an immutable `TrialPlan` containing phase, block/trial index, stimulus/outcome IDs and assets, correct key, value state, devalued identity, and an auditable condition ID.
- Runtime-generated trial values: none of the experimental factors are generated in `run_trial.py`; only response-contingent correctness and points are computed there.

### Trial State Machine

1. `training_choice`
   - Onset trigger: `training_choice`.
   - Stimuli shown: closed gray box with one fruit picture on the door and running point total above.
   - Valid keys: config-defined left (`f`) and right (`j`) keys.
   - Timeout behavior: after 3 s, record no response, award 0 points, and show timeout/empty feedback.
   - Next state: `training_feedback`.
2. `training_feedback`
   - Onset trigger: correct, incorrect, or timeout feedback trigger.
   - Stimuli shown: open box with the earned outcome fruit and `+1` to `+5` points for correct responses; otherwise an empty box and `+0`.
   - Valid keys: none.
   - Timeout behavior: fixed 1 s.
   - Next state: `trial_iti`.
3. `outcome_choice`
   - Onset trigger: `outcome_choice`.
   - Stimuli shown: two open boxes, one left-associated outcome and one right-associated outcome; one outcome has a large red X.
   - Valid keys: `f`, `j`.
   - Timeout behavior: after 6 s, record incorrect/no response.
   - Next state: `trial_iti`; no trial-wise feedback.
4. `devaluation_overview` (block-level state in `main.py`)
   - Onset trigger: `devaluation_overview`.
   - Stimuli shown: all six fruit identities in a 3×2 grid; the two currently devalued identities carry red X marks.
   - Valid keys: none.
   - Timeout behavior: fixed 10 s.
   - Next state: first rapid test trial.
5. `rapid_choice` (`slips` or `baseline`)
   - Onset trigger: phase- and value-specific trigger.
   - Stimuli shown: closed box with the discriminative stimulus fruit.
   - Valid keys: `f`, `j`; participants respond with the trained key for valued trials and withhold both keys for devalued trials.
   - Timeout behavior: the display always lasts 1 s; no response is correct only on devalued trials.
   - Next state: `trial_iti`; no trial-wise feedback (nominal extinction).
6. `trial_iti`
   - Onset trigger: `trial_iti`.
   - Stimuli shown: fixation cross/blank neutral screen.
   - Valid keys: none.
   - Timeout behavior: 0.5 s after training/outcome-choice and 1 s after rapid tests.
   - Next state: next planned trial or phase transition.

## 3. Condition Semantics

- `training`: learn by trial and error which left/right response opens each fruit-marked box and which outcome fruit it contains.
- `outcome_devaluation`: select the response that previously produced the still-valued outcome; the crossed outcome is worth no points.
- `slips_valued`: respond with the trained key because the stimulus predicts an outcome that remains valuable.
- `slips_devalued`: withhold; any response is a slip of action because the predicted outcome is crossed out and would cost points.
- `baseline_valued`: respond with the trained key because the currently shown stimulus is not crossed out in the block overview.
- `baseline_devalued`: withhold to a stimulus explicitly crossed out in the overview; this controls for memory/update and response inhibition without outcome retrieval.
- Participant-facing text source: all instructions, labels, point messages, and summaries are config stimuli; fruit identity is conveyed through generated reference assets.
- Auditability: plans log both IDs and asset paths, and all static copy is centralized in YAML.
- Localization: swapping config stimuli and labels changes language without editing `run_trial.py`.

## 4. Response and Scoring Rules

- Response mapping: `f` = left box/response and `j` = right box/response.
- Response key source: `task.left_key` and `task.right_key` in config.
- Missing-response policy: training/outcome trials record timeout; rapid-test no-response is correct for devalued trials and an omission for valued trials.
- Correctness logic: training and outcome test require the planned correct key. Rapid valued trials require the planned key; rapid devalued trials require no response.
- Reward/penalty updates: training correct responses earn 5 points (≤1 s), 4 (≤1.5 s), 3 (≤2 s), 2 (≤2.5 s), or 1 (>2.5 s); errors/timeouts earn 0. Rapid tests run in nominal extinction, so consequences are described but not shown trial by trial.
- Running metrics: total training points, phase accuracy, valued/devalued response percentages, slips, and phase-specific devaluation sensitivity.

## 5. Stimulus Layout Plan

- Training choice: one 6.5×5.2 deg gray box centered at `[0, 0]`; 3.0×3.0 deg fruit icon centered on the box door; point total at `[0, 4.4]`.
- Training feedback: open-box base centered at `[0, 0]`, 3.0×3.0 deg outcome fruit centered slightly above box base, points message at `[0, -3.6]`.
- Outcome choice: open boxes centered at `[-5, 0]` and `[5, 0]`; outcome icons centered over each; a red X marks the devalued fruit. Left/right positions reverse across cycles, with no side prompts.
- Devaluation overview: six cards in a 3×2 grid at x = `[-6, 0, 6]`, y = `[1.7, -2.3]`; each fruit is 2.4×2.4 deg and crossed items receive a centered red X. Heading remains at `[0, 5.1]`.
- Rapid test: one centered box and fruit icon, with no redundant key reminder to avoid clutter and response priming.
- Readability/overlap checks: all multi-item positions are explicit; QA screenshots and `task_flow.png` must show distinct boxes, icons, labels, and X marks at 1280×800 without overlap.
- Rationale: faithfully mirrors the fruit-on-closed-box versus fruit-inside-open-box distinction in the cited figures while remaining legible across local and web variants.

## 6. Trigger Plan

- Experiment lifecycle: `experiment_start=1`, `block_start=10`, `block_end=90`, `experiment_end=99`.
- Training: `training_choice=20`, `training_left=21`, `training_right=22`, `training_timeout=23`, feedback `30–32`.
- Outcome knowledge: `outcome_choice=40`, responses `41–42`, timeout `43`.
- Block devaluation overview: `devaluation_overview=50`.
- Slips valued/devalued onsets: `60–61`; baseline valued/devalued onsets: `62–63`; rapid responses: `64–65`; rapid timeout/withhold: `66`.
- ITI: `70`.

## 7. Architecture Decisions (Auditability)

- `main.py` runtime flow style: one explicit phase sequence with small helpers for block execution and overview presentation.
- `utils.py` used: yes.
- Exact purpose: immutable trial plans, deterministic six-pair counterbalancing, exact repetition/devaluation schedules, point scoring, and summary computation.
- Custom controller used: no. A small shared state dictionary stores cumulative points only.
- Legacy/backward-compatibility fallback logic required: no.

## 8. Inference Log

- Decision: use a 3 s training deadline and 0.5 s training ITI.
  - Why inference was required: the primary paper reports latency-dependent points through responses slower than 2.5 s but not a maximum deadline or training ITI.
  - Citation-supported rationale: preserves all five reported point bands while bounding runtime; marked inferred in parameter mapping.
- Decision: use a 6 s deadline and 0.5 s ITI for the instructed outcome-devaluation choice.
  - Why inference was required: the paper reports the choice logic and no feedback but does not state a fixed response deadline.
  - Citation-supported rationale: long enough for outcome retrieval and consistent with reported multi-second response times; marked inferred.
- Decision: use a standard-only six-pair adaptation rather than mixing standard, congruent, and incongruent discriminations.
  - Why inference was required: the original high-impact paper mixed three discrimination types, while later task-family work frequently isolates standard discriminations.
  - Citation-supported rationale: `W2785310965` supports the standard-only adaptation; this avoids condition-specific associative conflicts and yields a cleaner general TaskBeacon baseline.
- Decision: include the stimulus-devaluation baseline test and counterbalance its order with slips-of-action.
  - Why inference was required: the primary 2011 protocol focused on slips; later work formalized baseline as a matched control.
  - Citation-supported rationale: `W2086685463` documents the slips-versus-baseline comparison.



### Implementation audit · 2026-12-13

Each outcome pair appears in both spatial arrangements over the two cycles. The correct key depends on the learned association. The six-card overview is independently shuffled by phase and block, and each devalued pair contains one outcome or stimulus per trained key. All 372 trial rows retain their condition ID. For rapid trials `wrong_key` counts as a response when computing devaluation sensitivity. `omission` means no key was pressed on a valued trial. The last trial row also stores the aggregate `slips_dsi` and `baseline_dsi` as proportions, and `total_points` records training rewards only. Display counterbalancing, independent overview order and left/right balancing within devalued pairs are inferred controls to prevent positional shortcuts.
