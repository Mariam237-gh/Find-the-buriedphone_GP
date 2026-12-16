#!/usr/bin/env python3
"""
Use the Paper 6 dataset (IEEE DataPort, NYUSIM, 867.5 MHz) as the source of measured RSS.

Each row = one drone hearing the phone once. The phone is at the origin (0, 0, 0).
Columns used: X, Y, Z, Range, LOS, TotalReceivedPower_dBm (and LinkBudget_dB if present).
The CIR columns are NOT read here, so the script is fast.

Part 1  Fit  RSS = a - 10*beta*log10(Range)  for LOS and NLOS links (per drone height).
Part 2  Localize the phone with the Phase 1 RSS-ratio method (Gauss-Newton), using
        4 links picked one per quadrant around the phone, and report the position error.
        It compares 4 LOS links against 4 links of mixed type.

Usage:  python3 rss_from_dataset.py dataset.csv [--trials 2000] [--freq 867.5e6]
"""
import argparse
import numpy as np
import pandas as pd

RSS = "TotalReceivedPower_dBm"


def fit_log_distance(d, rss):
    """Least squares fit of rss = a - beta * 10*log10(d). Returns a, beta, sigma."""
    x = 10 * np.log10(d)
    A = np.column_stack([np.ones_like(x), -x])
    (a, beta), *_ = np.linalg.lstsq(A, rss, rcond=None)
    resid = rss - (a - beta * x)
    return a, beta, resid.std(ddof=2)


def localize(P, ax, ay, az, beta, max_iter=100):
    """Phase 1 method: RSS ratios against the strongest drone, then Gauss-Newton.
    Start = position of the strongest-RSS drone (uses no knowledge of the truth)."""
    order = np.argsort(-P)
    P, ax, ay, az = P[order], ax[order], ay[order], az[order]
    rho = 10 ** ((P[0] - P) / (10 * beta))          # rho_k = d_k / d_1
    x = np.array([ax[0], ay[0]], float)
    for _ in range(max_iter):
        dx, dy = x[0] - ax, x[1] - ay
        d = np.sqrt(dx**2 + dy**2 + az**2)
        r = d[1:] - rho[1:] * d[0]
        J = np.column_stack([dx[1:] / d[1:] - rho[1:] * dx[0] / d[0],
                             dy[1:] / d[1:] - rho[1:] * dy[0] / d[0]])
        step, *_ = np.linalg.lstsq(J, -r, rcond=None)
        n = np.linalg.norm(step)
        if n > 50:                                    # cap very large steps
            step *= 50 / n
        x = x + step
        if n < 1e-6:
            break
    return x


def pick_one_per_quadrant(g, rng):
    ang = np.arctan2(g["Y"].values, g["X"].values)
    quad = (((ang + np.pi) // (np.pi / 2)).astype(int)) % 4
    idx = []
    for q in range(4):
        cand = np.flatnonzero(quad == q)
        if len(cand) == 0:
            return None
        idx.append(rng.choice(cand))
    return g.iloc[idx]


def run_trials(g, beta, trials, rng):
    errs = []
    for _ in range(trials):
        s = pick_one_per_quadrant(g, rng)
        if s is None:
            break
        xh = localize(s[RSS].values, s["X"].values, s["Y"].values, s["Z"].values, beta)
        errs.append(np.hypot(*xh))                    # true phone position = origin
    return np.array(errs)


def summary(e):
    if len(e) == 0:
        return "no trials"
    return (f"median {np.median(e):6.1f} m | mean {e.mean():6.1f} m | "
            f"RMSE {np.sqrt((e**2).mean()):6.1f} m | 90th pct {np.percentile(e, 90):6.1f} m")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--freq", type=float, default=867.5e6)
    ap.add_argument("--trials", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)

    head = pd.read_csv(a.csv, nrows=0).columns
    cols = [c for c in ["X", "Y", "Z", "Range", "LOS", RSS, "LinkBudget_dB"] if c in head]
    df = pd.read_csv(a.csv, usecols=cols)
    print(f"Rows read: {len(df)}")

    pl0 = 20 * np.log10(4 * np.pi * a.freq / 299792458.0)
    print(f"Reference path loss at 1 m, {a.freq/1e6:.1f} MHz: PL0 = {pl0:.2f} dB")

    if "LinkBudget_dB" in df:
        off = df[RSS] - df["LinkBudget_dB"]
        print(f"RSS - LinkBudget: mean {off.mean():.2f} dB, std {off.std():.3f} dB "
              "(a constant means a fixed transmit-side offset)")

    print("\nPART 1: fitted model  RSS = a - 10*beta*log10(d)")
    print(f"{'class':6} {'height':>7} {'N':>6} {'a (dBm)':>9} {'a+PL0':>8} {'beta':>6} {'sigma(dB)':>10}")
    rows = [("ALL", None), ("LOS", 1), ("NLOS", 0)]
    for name, lab in rows:
        sub = df if lab is None else df[df.LOS == lab]
        for h in [None] + sorted(df.Z.unique()):
            s = sub if h is None else sub[sub.Z == h]
            if len(s) < 50:
                continue
            aa, bb, sg = fit_log_distance(s.Range.values, s[RSS].values)
            print(f"{name:6} {('all' if h is None else int(h)):>7} {len(s):6d} {aa:9.2f} {aa+pl0:8.2f} {bb:6.2f} {sg:10.2f}")

    aL, bL, _ = fit_log_distance(df[df.LOS == 1].Range.values, df[df.LOS == 1][RSS].values)
    aA, bA, _ = fit_log_distance(df.Range.values, df[RSS].values)

    print("\nPART 2: localization from RSS ratios (4 links, one per quadrant, phone at origin)")
    print("Each row gives ONE RSS sample (M = 1), so no averaging over time is possible.")
    for h in sorted(df.Z.unique()):
        g = df[df.Z == h]
        gl = g[g.LOS == 1]
        if len(gl) < 4 or len(g) < 4:
            continue
        e_los = run_trials(gl, bL, a.trials, rng)
        e_mix = run_trials(g, bA, a.trials, rng)
        print(f"\nHeight {int(h)} m")
        print(f"  4 LOS links   (beta={bL:.2f}): {summary(e_los)}")
        print(f"  4 mixed links (beta={bA:.2f}): {summary(e_mix)}")


if __name__ == "__main__":
    main()
