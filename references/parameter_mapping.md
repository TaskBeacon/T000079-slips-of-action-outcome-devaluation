# Parameter Mapping

## Mapping Table

| Parameter ID | Config Path | Implemented Value | Source Paper ID | Evidence (quote/figure/table) | Decision Type | Notes |
|---|---|---|---|---|---|---|
| `training_blocks` | `task.training_blocks` | `6` | `W2146676986` | Methods: six blocks of 12 instrumental-training trials | `direct` | Each of six stimuli appears twice per block. |
| `training_repetitions` | `task.training_repetitions_per_stimulus` | `2` | `W2146676986` | Six stimuli across 12 trials per block | `direct` | Exact per-stimulus balance is preplanned. |
| `training_deadline` | `timing.training_response_window` | `3.0 s` | `W2146676986` | Five reward bands include responses slower than 2.5 s | `inferred` | A 3 s bound preserves every published band while preventing unbounded trials. |
| `training_points` | `src.utils.training_points` | `5/4/3/2/1 by RT band` | `W2146676986` | Methods: 5 points ≤1 s; 4 at 1–1.5 s; 3 at 1.5–2 s; 2 at 2–2.5 s; 1 after 2.5 s | `direct` | Incorrect or absent responses earn 0. |
| `training_feedback` | `timing.training_feedback_duration` | `1.0 s` | `W2146676986` | Figure 1B: correct response opens the box and reveals outcome plus points | `inferred` | Feedback content is direct; duration is conservative task-typical timing. |
| `training_iti` | `timing.training_iti` | `0.5 s` | `W2146676986` | Trial separation is shown but exact duration is not reported | `inferred` | Neutral fixation prevents visual carry-over. |
| `outcome_trials` | `task.outcome_test_cycles` | `2 cycles = 12 trials` | `W2146676986` | Instructed outcome-devaluation test contains 12 trials and devalues every outcome twice | `direct` | Each cycle includes every outcome once as devalued. |
| `outcome_deadline` | `timing.outcome_response_window` | `6.0 s` | `W2146676986` | Outcome test requires retrieval and reports multi-second response times, without a fixed deadline | `inferred` | No feedback is given. |
| `rapid_blocks` | `task.rapid_blocks` | `6 per test` | `W2146676986` | Slips test contains six test blocks | `direct` | Baseline is matched to the same structure. |
| `rapid_repetitions` | `task.rapid_repetitions_per_stimulus` | `4` | `W2146676986` | 144 trials over six blocks; each of six stimuli appears four times per block | `direct` | Produces 24 trials per block. |
| `overview_duration` | `timing.devaluation_overview_duration` | `10.0 s` | `W2146676986` | Each test block begins with a 10 s screen showing all six identities and two crossed out | `direct` | Slips crosses outcomes; baseline crosses stimuli. |
| `rapid_window` | `timing.rapid_response_window` | `1.0 s` | `W2146676986` | Closed box shown for 1 s | `direct` | Display remains for the full window even after a response. |
| `rapid_iti` | `timing.rapid_iti` | `1.0 s` | `W2146676986` | Explicit 1 s intertrial interval | `direct` | No trial-wise feedback. |
| `devalued_per_block` | `src.utils.devaluation_sets` | `2 of 6` | `W2146676986` | Two outcomes carry red crosses at each block start | `direct` | Six-block schedule devalues every identity twice. |
| `test_order` | `main.py test_order` | `slips/baseline counterbalanced` | `W2086685463` | Slips and stimulus-devaluation baseline tests are compared as matched phases | `adapted` | Participant ID parity sets order deterministically. |
| `standard_only` | `src.utils.build_mapping` | `six standard S-R-O pairs` | `W2785310965` | Appetitive slips-of-action work isolates standard discriminations | `adapted` | Avoids congruent/incongruent associative conflicts in the reusable baseline task. |
| `difference_score` | `src.utils.summarize` | `valued response rate − devalued response rate` | `W2086685463` | Slips-of-action difference score definition | `direct` | Computed separately for slips and baseline. |
| `response_keys` | `task.left_key`, `task.right_key` | `F`, `J` | `W2146676986` | Original used spatial left/right keys (`z`/`m`) | `adapted` | F/J preserve spatial separation on modern keyboards. |
