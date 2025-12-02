"""Recovery engine module for Equilibria prototype (Kadeem section)."""
from dataclasses import dataclass
from typing import Literal, Dict

DayType = Literal["heavy_day", "moderate_day", "light_or_rest"]


@dataclass
class RecoveryInputs:
    """Container for daily self-reported recovery inputs."""
    sleep_hours: float   # hours slept last night
    soreness: float      # 1–10 (higher = more sore)
    energy: float        # 1–10 (higher = more energetic)


# --------- Normalization helpers --------- #

def _normalize_sleep(sleep_hours: float) -> float:
    """Map sleep hours to a 0–10 readiness score."""
    if sleep_hours <= 0:
        return 0.0
    if sleep_hours <= 4:
        # 0–4h -> 0..2
        return 2.0 * (sleep_hours / 4.0)
    if 4 < sleep_hours <= 7:
        # 4h -> 2, 7h -> 8
        return 2.0 + (sleep_hours - 4.0) * (6.0 / 3.0)
    if 7 < sleep_hours <= 9:
        # 7h -> 8, 9h -> 10
        return 8.0 + (sleep_hours - 7.0) * (2.0 / 2.0)
    # 9+ hours: slight penalty if much higher than 9h
    return max(7.0, 10.0 - (sleep_hours - 9.0))


def _normalize_soreness(soreness: float) -> float:
    """Convert soreness 1–10 (high = bad) into 0–10 recovery (high = good)."""
    s = max(1.0, min(10.0, soreness))
    # Map [1, 10] -> [10, 0]
    return 10.0 - ((s - 1.0) * (10.0 / 9.0))


def _normalize_energy(energy: float) -> float:
    """Convert energy 1–10 into 0–10 readiness scale."""
    e = max(1.0, min(10.0, energy))
    return (e - 1.0) * (10.0 / 9.0)


# --------- Recovery score + recommendation --------- #

def compute_recovery_score(inputs: RecoveryInputs, weights: Dict[str, float] | None = None) -> float:
    """Compute a 1–10 recovery score using weighted components."""
    if weights is None:
        weights = {"sleep": 0.4, "soreness": 0.3, "energy": 0.3}

    sleep_score = _normalize_sleep(inputs.sleep_hours)
    soreness_score = _normalize_soreness(inputs.soreness)
    energy_score = _normalize_energy(inputs.energy)

    weighted_sum = (
        sleep_score * weights["sleep"]
        + soreness_score * weights["soreness"]
        + energy_score * weights["energy"]
    )

    return max(1.0, min(10.0, round(weighted_sum, 1)))


def classify_day(score: float) -> DayType:
    """Return machine-friendly label for training day type."""
    if score >= 8.0:
        return "heavy_day"
    elif score >= 5.0:
        return "moderate_day"
    return "light_or_rest"


def recommend_activity(score: float) -> str:
    """Return user-facing text recommendation based on recovery score."""
    if score >= 8.0:
        return "Proceed with a heavy lifting day."
    elif score >= 5.0:
        return "Dial back intensity with accessory or mobility work."
    return "Take a rest day or keep it extremely light."


# --------- 1RM estimation, adjusted by recovery --------- #

def estimate_1rm_epley(weight: float, reps: int) -> float:
    """Base 1RM estimate using the Epley formula."""
    if reps <= 0:
        raise ValueError("Reps must be positive.")
    return weight * (1.0 + reps / 30.0)


def adjust_1rm_for_recovery(base_1rm: float, recovery_score: float) -> float:
    """Scale 1RM based on recovery score (1–10)."""
    rs = max(1.0, min(10.0, recovery_score))
    min_adj = -0.15   # -15% at score 1
    max_adj = 0.025   # +2.5% at score 10
    frac = (rs - 1.0) / 9.0
    adj = min_adj + frac * (max_adj - min_adj)
    return round(base_1rm * (1.0 + adj), 2)


def predict_today_1rm(weight: float, reps: int, inputs: RecoveryInputs) -> float:
    """Convenience helper: compute recovery-adjusted 1RM for today."""
    score = compute_recovery_score(inputs)
    base_1rm = estimate_1rm_epley(weight, reps)
    return adjust_1rm_for_recovery(base_1rm, score)
