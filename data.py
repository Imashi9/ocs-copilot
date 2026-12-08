"""Synthetic data for OCS Copilot. All data is made up; nothing comes from Dialog.

Step 1 (today): define the data model and the rating rules, then compute a correct bill.
"""
from dataclasses import dataclass

# ---- Tariff -------------------------------------------------------------

@dataclass(frozen=True)
class Tariff:
    name: str
    monthly_fee: float      # EUR
    data_allowance_mb: int
    voice_allowance_min: int
    sms_allowance: int
    data_rate: float        # EUR per MB above allowance
    voice_rate: float       # EUR per minute above allowance
    sms_rate: float         # EUR per SMS above allowance


BASIC = Tariff(
    name="basic",
    monthly_fee=15.00,
    data_allowance_mb=5000,
    voice_allowance_min=100,
    sms_allowance=50,
    data_rate=0.002,
    voice_rate=0.05,
    sms_rate=0.08,
)


# ---- Usage --------------------------------------------------------------

@dataclass(frozen=True)
class Usage:
    data_mb: float
    voice_min: float
    sms: int


# ---- Rating (TODO: you write this) --------------------------------------

def overage(used: float, allowance: float) -> float:
    """Units above the allowance, never negative."""
    # TODO: return how much `used` exceeds `allowance` (0 if it doesn't).
    return max(0, used - allowance)

def rate_month(usage: Usage, tariff: Tariff) -> float:
    """Total bill in EUR: monthly fee + data/voice/SMS overage charges."""
    # TODO: fee + overage(...) * rate for each of the three services.
    # Hint: round the final result to 2 decimals (money!).
    return round(tariff.monthly_fee + 
                 overage(usage.data_mb, tariff.data_allowance_mb) * tariff.data_rate +
                 overage(usage.voice_min, tariff.voice_allowance_min) * tariff.voice_rate +
                 overage(usage.sms, tariff.sms_allowance) * tariff.sms_rate, 2)


# ---- Checks -------------------------------------------------------------

if __name__ == "__main__":
    # Worked example from the brief: 5,800 MB, 120 min, 40 SMS -> EUR 17.60
    example = Usage(data_mb=5800, voice_min=120, sms=40)
    assert overage(5800, 5000) == 800
    assert overage(40, 50) == 0
    assert rate_month(example, BASIC) == 17.60, rate_month(example, BASIC)

    # Within allowance: just the monthly fee
    assert rate_month(Usage(1000, 10, 5), BASIC) == 15.00

    # Injected error from the brief: data billed at 0.02 instead of 0.002 -> 32.00
    wrong = Tariff(**{**BASIC.__dict__, "data_rate": 0.02})
    assert rate_month(example, wrong) == 32.00
    assert round(32.00 - 17.60, 2) == 14.40

    print("All checks passed.")
