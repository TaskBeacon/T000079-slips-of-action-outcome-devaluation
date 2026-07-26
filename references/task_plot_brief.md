# Task Plot Brief

Title: Slips-of-Action / Outcome Devaluation Task
Construct: habit control / goal-directed action

## Evidence Basis

- Canonical source: `T000079-slips-of-action-outcome-devaluation`.
- Flow evidence: `main.py`, `src/run_trial.py`, `src/utils.py`, `config/config.yaml`, and `references/task_logic_audit.md`.
- Stimulus vocabulary: closed gray fruit box, open cream fruit box, fruit icons, large red X, F/J responses, and withheld response.

## Participant-Visible Rows

1. Instrumental Training
   - Closed box with one fruit on the door and current points.
   - Press F or J within 3 s.
   - Correct: open box reveals a different fruit and +1 to +5 points for 1 s.
   - Incorrect/timeout: open empty box and +0.
   - Neutral fixation for 0.5 s.
2. Outcome Devaluation
   - Two open boxes show one left-associated and one right-associated outcome fruit.
   - One outcome carries a large red X.
   - Press F or J for the still-valued fruit within 6 s.
   - No trial-wise feedback; neutral fixation for 0.5 s.
3. Slips-of-Action
   - Block overview shows six outcome fruits in a 3×2 grid for 10 s; two carry red X marks.
   - Valued path: closed box predicts an uncrossed outcome; press the learned F/J key during the fixed 1 s display.
   - Devalued path: closed box predicts a crossed outcome; withhold both keys during the fixed 1 s display.
   - Neutral 1 s ITI; no feedback.
4. Stimulus-Devaluation Baseline
   - Block overview shows six stimulus fruits in a 3×2 grid for 10 s; two carry red X marks.
   - Unmarked path: respond with the learned F/J key during the fixed 1 s display.
   - Crossed path: withhold both keys during the fixed 1 s display.
   - Neutral 1 s ITI; no feedback.

## Layout Guidance

- Four horizontal rows in a 16:9 landscape canvas.
- Reserve the top 17% as a completely blank white header band.
- Use compact phase labels and timing labels beneath each gray participant-screen snapshot.
- Training and outcome rows use muted blue accents; slips uses amber; baseline uses teal.
- Show fruits as clean flat icons, boxes as simple gray/cream rectangles, and devaluation as an unmistakable red X.
- Do not draw a title, subtitle, logo, watermark, people, keyboard, monitor, lab, or decorative scenery.

