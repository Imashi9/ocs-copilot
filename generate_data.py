"""Generate synthetic subscribers, usage records and correct bills.

Run:  python3 generate_data.py
Output: data/subscribers.json  (same file every run, because the seed is fixed)

All data is made up. Nothing comes from a real system.
"""
import json
import random
from dataclasses import asdict
from pathlib import Path

from data import BASIC, Record, Tariff, rate_month_records

SEED = 42
N_SUBSCRIBERS = 20
OUT_FILE = Path("data") / "subscribers.json"
MONTH = "2026-11"

# Three synthetic tariffs. BASIC comes from data.py; the others are variations.
LITE = Tariff(
    name="lite", monthly_fee=9.00,
    data_allowance_mb=2000, voice_allowance_min=50, sms_allowance=20,
    data_rate=0.003, voice_rate=0.06, sms_rate=0.10,
    roam_data_rate=0.015, roam_voice_rate=0.25, roam_sms_rate=0.20,
)
PLUS = Tariff(
    name="plus", monthly_fee=25.00,
    data_allowance_mb=15000, voice_allowance_min=300, sms_allowance=100,
    data_rate=0.0015, voice_rate=0.04, sms_rate=0.06,
    roam_data_rate=0.008, roam_voice_rate=0.15, roam_sms_rate=0.12,
)
TARIFFS = {t.name: t for t in (LITE, BASIC, PLUS)}


def make_records(rng: random.Random, tariff: Tariff, start_id: int) -> list[Record]:
    """Random usage for one month. Roughly half the subscribers go over an allowance."""
    # Target totals around the allowance (0.4x to 1.4x), so some go over and some don't.
    data_total = int(tariff.data_allowance_mb * rng.uniform(0.4, 1.4))
    voice_total = int(tariff.voice_allowance_min * rng.uniform(0.4, 1.4))
    sms_total = int(tariff.sms_allowance * rng.uniform(0.4, 1.4))

    records: list[Record] = []
    rid = start_id

    def split(total: int, kind: str, parts: int) -> None:
        """Split a total into `parts` whole-number records."""
        nonlocal rid
        if total <= 0:
            return
        cuts = sorted(rng.randint(0, total) for _ in range(parts - 1))
        pieces = [b - a for a, b in zip([0] + cuts, cuts + [total])]
        for amount in pieces:
            if amount > 0:
                records.append(Record(rid, kind, amount, False))
                rid += 1

    split(data_total, "data", rng.randint(3, 6))
    split(voice_total, "voice", rng.randint(2, 5))
    split(sms_total, "sms", rng.randint(2, 4))

    # About 1 in 4 subscribers also has one roaming record (abroad).
    if rng.random() < 0.25:
        kind = rng.choice(["data", "voice", "sms"])
        amount = {"data": rng.randint(50, 500),
                  "voice": rng.randint(5, 40),
                  "sms": rng.randint(3, 15)}[kind]
        records.append(Record(rid, kind, amount, True))

    rng.shuffle(records)  # records arrive in no particular order
    return records


def generate() -> dict:
    rng = random.Random(SEED)  # own generator, so the result never depends on other code
    subscribers = []
    next_record_id = 1

    for i in range(1, N_SUBSCRIBERS + 1):
        tariff = TARIFFS[rng.choice(list(TARIFFS))]
        records = make_records(rng, tariff, next_record_id)
        next_record_id += len(records) + 1

        correct = rate_month_records(records, tariff)

        subscribers.append({
            "subscriber_id": f"S{i:03d}",
            "name": f"Subscriber {i}",
            "tariff": tariff.name,
            "month": MONTH,
            "records": [asdict(r) for r in records],
            "billed_amount": correct,       # no errors injected yet
            "balance": round(rng.uniform(0, 30), 2),
        })

    return {
        "tariffs": {name: asdict(t) for name, t in TARIFFS.items()},
        "subscribers": subscribers,
    }


def main() -> None:
    dataset = generate()
    OUT_FILE.parent.mkdir(exist_ok=True)
    OUT_FILE.write_text(json.dumps(dataset, indent=2))
    print(f"Wrote {len(dataset['subscribers'])} subscribers to {OUT_FILE}")


if __name__ == "__main__":
    main()
