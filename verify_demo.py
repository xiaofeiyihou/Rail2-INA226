"""Verify the bundled SIMULATED example with Python 3. No board is required."""
import csv
from math import isclose
from pathlib import Path


def check(condition, message):
    if not condition:
        raise ValueError(message)


def expect(row, field, expected):
    value = float(row[field])
    check(isclose(value, expected, abs_tol=1e-6, rel_tol=0),
          f"{row['time_ms']} ms: {field} = {value}, expected {expected}")


def main():
    path = Path(__file__).with_name("Rail2_SIMULATED.csv")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    check(len(rows) == 401, "Example must have 401 frames")
    charge = {"A": 0.0, "B": 0.0}
    energy = {"A": 0.0, "B": 0.0}
    previous = {}
    for i, row in enumerate(rows):
        check(row["model"] == "Rail2" and row["origin"] == "SIMULATED",
              f"Unexpected source at frame {i}")
        time_ms = int(row["time_ms"])
        check(time_ms == i * 200, f"Unexpected time at frame {i}")
        for ch, ma_per_code in (("A", 0.05), ("B", 0.0025)):
            ma = int(row["raw_" + ch]) * ma_per_code
            volts = int(row["vraw_" + ch]) * 0.00125
            mw = ma * volts
            expect(row, ch + "_mA", ma)
            expect(row, "V_" + ch, volts)
            expect(row, ch + "_mW", mw)
            if ch in previous:
                last_ms, last_ma, last_mw = previous[ch]
                hours = (time_ms - last_ms) / 3_600_000
                charge[ch] += (ma + last_ma) * hours / 2
                energy[ch] += (mw + last_mw) * hours / 2
            expect(row, ch + "_mAh", charge[ch])
            expect(row, ch + "_mWh", energy[ch])
            previous[ch] = (time_ms, ma, mw)
    expect(rows[0], "A_mW", 2969.90625)
    expect(rows[-1], "A_mWh", 31.7374914)
    expect(rows[-1], "B_mWh", 1.0632366)
    print("Rail2 | SIMULATED | 401 frames | 80.0 s")
    for ch in ("A", "B"):
        print(f"{ch}  {charge[ch]:.5f} mAh  {energy[ch]:.5f} mWh")


if __name__ == "__main__":
    main()
