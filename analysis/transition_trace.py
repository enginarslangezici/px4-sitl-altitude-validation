from pyulog import ULog
import numpy as np, sys
LOG = sys.argv[1]
u = ULog(LOG)
est = u.get_dataset("vehicle_local_position")
t0 = int(est.data["timestamp"][0])
sec = lambda x: (x.astype("int64") - t0) / 1e6
te = sec(est.data["timestamp"])
alt = -est.data["z"]
gs = np.hypot(est.data["vx"], est.data["vy"])
up = np.where(alt > 0.3)[0]
f0, f1 = te[up[0]], te[up[-1]]
print("ilgili topic'ler:", sorted(set(d.name for d in u.data_list if any(k in d.name for k in ("vtol", "airspeed", "land_detected", "vehicle_status")))))
names = {0: "UNDEFINED", 1: "TRANSITION_TO_FW", 2: "TRANSITION_TO_MC", 3: "MC", 4: "FW"}
try:
    d = u.get_dataset("vtol_vehicle_status")
    t = sec(d.data["timestamp"])
    st = d.data["vehicle_vtol_state"].astype(int)
    print("VTOL durumu (t-f0 saniye):")
    print("  ilk: %s (t-f0=%.1f)" % (names.get(st[0], st[0]), t[0] - f0))
    for i in np.where(np.diff(st) != 0)[0] + 1:
        print("  t-f0=%.1f -> %s" % (t[i] - f0, names.get(st[i], st[i])))
except Exception as e:
    print("vtol_vehicle_status okunamadi:", type(e).__name__, e)
ta, aa = None, None
try:
    a = u.get_dataset("airspeed_validated")
    key = next((k for k in ("calibrated_airspeed_m_s", "true_airspeed_m_s") if k in a.data), None)
    if key:
        ta, aa = sec(a.data["timestamp"]), a.data[key]
    else:
        print("airspeed_validated alanlari:", list(a.data.keys()))
except Exception as e:
    print("airspeed_validated yok:", type(e).__name__)
print("\nkalkis t=%.1f s | havada %.0f s" % (f0, f1 - f0))
print("%7s %9s %10s %9s" % ("t-f0", "irtifa_m", "yer_hizi", "hava_hizi"))
for dt in np.arange(0, f1 - f0 + 5, 5):
    t = f0 + dt
    h = np.interp(t, ta, aa) if ta is not None else float("nan")
    print("%7.0f %9.1f %10.1f %9.1f" % (dt, np.interp(t, te, alt), np.interp(t, te, gs), h))
