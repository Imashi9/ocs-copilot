"""Synthetic data for OCS Copilot. All data is made up; nothing comes from a Real System.

Step 1: define the data model and the rating rules, then compute a correct bill.
"""
from dataclasses import dataclass

# ---- Tariff 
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
    roam_data_rate: float   # EUR per MB abroad
    roam_voice_rate: float  # EUR per minute abroad
    roam_sms_rate: float    # EUR per SMS abroad

BASIC = Tariff(
    name="basic",
    monthly_fee=15.00,
    data_allowance_mb=5000,
    voice_allowance_min=100,
    sms_allowance=50,
    data_rate=0.002,
    voice_rate=0.05,
    sms_rate=0.08,
    roam_data_rate=0.01,
    roam_voice_rate=0.20,
    roam_sms_rate=0.15
)


# ---- Usage 

@dataclass(frozen=True)
class Usage:
    data_mb: float
    voice_min: float
    sms: int

@dataclass(frozen=True)
class Record:
    record_id: int
    kind: str       # "data", "voice" or "sms"
    amount: float   # MB, minutes or number of SMS
    roaming: bool   # True if used abroad

# ---- Rating 

def overage(used: float, allowance: float) -> float:
    """Units above the allowance, never negative."""
    return max(0, used - allowance)

def rate_month(usage: Usage, tariff: Tariff) -> float:
    """Total bill in EUR: monthly fee + data/voice/SMS overage charges."""
    return round(tariff.monthly_fee + 
                 overage(usage.data_mb, tariff.data_allowance_mb) * tariff.data_rate +
                 overage(usage.voice_min, tariff.voice_allowance_min) * tariff.voice_rate +
                 overage(usage.sms, tariff.sms_allowance) * tariff.sms_rate, 2)

def rate_record(record: Record, tariff: Tariff, used_before: float) -> float:
    """Charge for ONE usage record, given how much was already used this month."""
    # Case 1: roaming. No allowance, flat roaming rate.
    if record.roaming:
        if record.kind == "data":
            return record.amount * tariff.roam_data_rate
        if record.kind == "voice":
            return record.amount * tariff.roam_voice_rate
        return record.amount * tariff.roam_sms_rate        # sms

    # Case 2: normal usage. Pick the allowance and rate for this kind.
    if record.kind == "data":
        allowance = tariff.data_allowance_mb
        rate = tariff.data_rate
    elif record.kind == "voice":
        allowance = tariff.voice_allowance_min
        rate = tariff.voice_rate
    else:  # sms
        allowance = tariff.sms_allowance
        rate = tariff.sms_rate

    # Only the part of THIS record above the allowance is charged.
    extra = overage(used_before + record.amount, allowance) - overage(used_before, allowance)
    return extra * rate

def rate_month_records(records: list[Record], tariff: Tariff) -> float:
    """Bill for a month, built by rating each record in order."""
    total = tariff.monthly_fee
    used = {"data": 0, "voice": 0, "sms": 0}  # running non-roaming totals

    for rec in records:
        total += rate_record(rec, tariff, used[rec.kind])
        if not rec.roaming:
            used[rec.kind] += rec.amount

    return round(total, 2)

# ---- Checks 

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

    # Same worked example, split into records. Must match rate_month.
    records = [
        Record(1, "data", 2000, False),
        Record(2, "data", 2000, False),
        Record(3, "data", 1800, False),
        Record(4, "voice", 60, False),
        Record(5, "voice", 60, False),
        Record(6, "sms", 25, False),
        Record(7, "sms", 15, False),
    ]
    assert rate_month_records(records, BASIC) == 17.60

    # Roaming: 100 MB abroad adds exactly EUR 1.00 and doesn't touch the allowance
    roam = records + [Record(8, "data", 100, True)]
    assert rate_month_records(roam, BASIC) == 18.60
    
    print("All checks passed.")
