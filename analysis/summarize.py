import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
from pyulog import ULog

from analysis.lib import hover_window, mean_in, reference_before, seconds_since, takeoff_time


def summarize_log(path):
    u = ULog(path)
    est = pd.DataFrame(u.get_dataset("vehicle_local_position").data)
    sp = pd.DataFrame(u.get_dataset("vehicle_local_position_setpoint").data)
    gt = pd.DataFrame(u.get_dataset("vehicle_local_position_groundtruth").data)
    cmd = float(u.initial_parameters.get("MIS_TAKEOFF_ALT", 2.5))

    t0 = est["timestamp"].iloc[0]
    te, ae = seconds_since(est["timestamp"], t0), (-est["z"]).to_numpy()
    ts, asp = seconds_since(sp["timestamp"], t0), (-sp["z"]).to_numpy()
    tg, ag = seconds_since(gt["timestamp"], t0), (-gt["z"]).to_numpy()
    ok = ~np.isnan(asp)
    ts, asp = ts[ok], asp[ok]

    f0 = takeoff_time(te, ae)
    ag = ag - ag[tg < f0 - 10].mean()
    h0, h1, peak = hover_window(ts, asp)
    ref = reference_before(te, ae, ts[0])

    sp_h = mean_in(ts, asp, h0, h1)
    es_h = mean_in(te, ae, h0, h1)
    gt_h = mean_in(tg, ag, h0, h1)
    return {
        "log": os.path.basename(path).replace(".ulg", ""),
        "bekleme_s": round(f0),
        "ref_tahmin_m": round(ref, 3),
        "ima_edilen_ref_m": round(peak - cmd, 3),
        "sp_hover_m": round(sp_h, 3),
        "tahmin_hover_m": round(es_h, 3),
        "gt_hover_m": round(gt_h, 3),
        "tahmin_eksi_gt_m": round(es_h - gt_h, 3),
        "hover_s": round(h1 - h0, 1),
    }


def main():
    rows = [summarize_log(p) for p in sorted(glob.glob("logs/*.ulg"))]
    df = pd.DataFrame(rows)
    print(df.to_string(index=False))
    df.to_csv("reports/summary.csv", index=False)
    print("Kaydedildi: reports/summary.csv")


if __name__ == "__main__":
    main()
