#!/usr/bin/env python3
"""Analyze Saleae CSV exports for channel frequency, duty, complement, and phase."""
import argparse
import csv
from pathlib import Path


def parse_value(text, previous):
    value = text.strip()
    if value == "":
        return previous
    return 1 if value in {"1", "High", "HIGH", "true", "True"} else 0


def load_rows(path, channels):
    rows = []
    with open(path, newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        last = [None] * len(channels)
        for row in reader:
            if len(row) < max(channels) + 2:
                continue
            try:
                t = float(row[0])
            except ValueError:
                continue
            vals = []
            for idx, ch in enumerate(channels):
                vals.append(parse_value(row[ch + 1], last[idx]))
            last = vals
            if all(v is not None for v in vals):
                rows.append((t, vals))
    return header, rows


def channel_stats(rows, idx):
    trans = []
    high = low = 0.0
    pt, pv = rows[0][0], rows[0][1][idx]
    for t, vals in rows[1:]:
        v = vals[idx]
        dt = max(0.0, t - pt)
        if pv == 1:
            high += dt
        else:
            low += dt
        if v != pv:
            trans.append((t, pv, v))
        pt, pv = t, v
    rises = [t for t, a, b in trans if a == 0 and b == 1]
    falls = [t for t, a, b in trans if a == 1 and b == 0]
    periods = [rises[i + 1] - rises[i] for i in range(len(rises) - 1) if rises[i + 1] > rises[i]]
    avg_period = sum(periods) / len(periods) if periods else None
    return {
        "transitions": len(trans),
        "rising": len(rises),
        "falling": len(falls),
        "frequency_hz": (1.0 / avg_period) if avg_period else None,
        "period_s": avg_period,
        "duty": high / (high + low) if (high + low) else None,
        "high_time": high,
        "low_time": low,
        "rises": rises,
    }


def ratio(rows, left, right, relation):
    count = 0
    for _, vals in rows:
        if relation(vals[left], vals[right]):
            count += 1
    return count / len(rows) if rows else 0.0


def delay_after(a, b):
    delays = []
    j = 0
    for t in a[: min(1000, len(a))]:
        while j < len(b) and b[j] < t:
            j += 1
        if j < len(b):
            delays.append(b[j] - t)
    if not delays:
        return None
    return min(delays), sum(delays) / len(delays), max(delays)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_path")
    parser.add_argument("--channels", type=int, nargs="+", default=[0, 1, 2, 3])
    args = parser.parse_args()

    path = Path(args.csv_path)
    header, rows = load_rows(path, args.channels)
    if not rows:
        raise SystemExit(f"No channel data rows found in {path}")

    print(f"FILE {path}")
    print(f"ROWS {len(rows)}")
    print(f"DURATION_S {rows[-1][0] - rows[0][0]:.12g}")
    stats = []
    for idx, ch in enumerate(args.channels):
        s = channel_stats(rows, idx)
        stats.append(s)
        freq = s["frequency_hz"]
        duty = s["duty"]
        print(
            f"CH{ch}: transitions={s['transitions']} rising={s['rising']} "
            f"freq_hz={freq:.2f} period_s={s['period_s']:.12g} duty={duty:.5f}"
            if freq and duty is not None
            else f"CH{ch}: no measurable waveform"
        )
    if len(args.channels) >= 4:
        print(f"CH{args.channels[0]}_NE_CH{args.channels[1]}_RATIO {ratio(rows, 0, 1, lambda a,b: a != b):.5f}")
        print(f"CH{args.channels[2]}_NE_CH{args.channels[3]}_RATIO {ratio(rows, 2, 3, lambda a,b: a != b):.5f}")
        d = delay_after(stats[0]["rises"], stats[2]["rises"])
        if d:
            print(f"CH{args.channels[2]}_AFTER_CH{args.channels[0]}_DELAY_S min={d[0]:.12g} avg={d[1]:.12g} max={d[2]:.12g}")


if __name__ == "__main__":
    main()
