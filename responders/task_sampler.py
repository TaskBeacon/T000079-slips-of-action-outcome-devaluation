from __future__ import annotations

from psyflow.sim.contracts import Action


class TaskSamplerResponder:
    def __init__(
        self,
        learning_accuracy=0.92,
        valued_response_rate=0.90,
        devalued_withhold_rate=0.86,
        base_rt_s=0.18,
    ):
        self.learning_accuracy = float(learning_accuracy)
        self.valued_response_rate = float(valued_response_rate)
        self.devalued_withhold_rate = float(devalued_withhold_rate)
        self.base_rt_s = float(base_rt_s)
        self.rng = None

    def start_session(self, session, rng):
        self.rng = rng

    def on_feedback(self, feedback):
        pass

    def end_session(self):
        pass

    def _draw(self):
        return self.rng.random() if self.rng else 0.0

    def act(self, observation):
        keys = [str(key) for key in (observation.valid_keys or [])]
        factors = dict(getattr(observation, "task_factors", {}) or {})
        stage = str(factors.get("stage", getattr(observation, "phase", "")))
        if not keys:
            return Action(key=None, rt_s=None)
        if stage in {
            "instruction",
            "training_break",
            "outcome_instruction",
            "slips_instruction",
            "baseline_instruction",
            "good_bye",
        }:
            return Action(key="space", rt_s=0.02)

        correct_key = str(factors.get("correct_key", keys[0]))
        if stage == "rapid_choice":
            valued = bool(factors.get("valued", True))
            if valued:
                if self._draw() > self.valued_response_rate:
                    return Action(key=None, rt_s=None)
                return Action(key=correct_key, rt_s=self.base_rt_s)
            if self._draw() <= self.devalued_withhold_rate:
                return Action(key=None, rt_s=None)
            return Action(key=correct_key, rt_s=self.base_rt_s)

        choose_correct = self._draw() <= self.learning_accuracy
        response = correct_key if choose_correct else next(
            (key for key in keys if key != correct_key), keys[0]
        )
        return Action(key=response, rt_s=self.base_rt_s)
