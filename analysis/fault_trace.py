from pyulog import ULog
import numpy as np, sys

u = ULog(sys.argv[1])
est = u.get_dataset("vehicle_local_position")
t0 = int(est.data["timestamp"][0])
sec = lambda a: (np.asarray(a).astype("int64") - t0) / 1e6

gt = u.get_dataset("vehicle_local_position_groundtruth")
tg = sec(gt.data["timestamp"])
x, y = gt.data["x"], gt.data["y"]
z = -gt.data["z"]
z = z - np.median(z[:300])
f0 = tg[np.where(z > 0.3)[0][0]]

msgs = [(float(sec([m.timestamp])[0]), m.log_level_str(), m.message) for m in u.logged_messages]
print("--- log mesajlari (t-f0 saniye) ---")
for t, lv, tx in msgs:
    if t >= f0 - 1:
        print("%7.1f %-8s %s" % (t - f0, lv, tx))

tf = next((t for t, lv, tx in msgs if "injected" in tx.lower()), None)
tfs = next((t for t, lv, tx in msgs if "failsafe activated" in tx.lower()), None)
if tf is None:
    print("DURDUM: 'Injected' mesaji bulunamadi")
    sys.exit(1)

land = tg[(tg > tf) & (z < 0.3)]
tl = land[0] if len(land) else None
i0 = int(np.argmin(abs(tg - tf)))
hd = lambda t: float(np.hypot(np.interp(t, tg, x) - x[i0], np.interp(t, tg, y) - y[i0]))
end = tl if tl is not None else tg[-1]

print("\nAriza enjeksiyonu: t-f0=%.1f s | irtifa %.2f m" % (tf - f0, np.interp(tf, tg, z)))
if tfs is not None:
    print("Failsafe aktif: arizadan %.2f s sonra" % (tfs - tf))
if tl is not None:
    print("Yere temas (GT irtifa < 0.3 m): arizadan %.1f s sonra" % (tl - tf))
ts = np.linspace(tf, end, 200)
print("En buyuk yatay sapma: %.2f m | yere temasta: %.2f m" % (max(hd(t) for t in ts), hd(end)))

print("\n t-tf   irtifa  dikey_hiz  yatay_sapma")
for dt in np.arange(-4, end - tf + 2, 2):
    t = tf + dt
    vz = (np.interp(t + 1, tg, z) - np.interp(t - 1, tg, z)) / 2
    print("%5.0f %8.2f %9.2f %10.2f" % (dt, np.interp(t, tg, z), vz, hd(t)))

vs = u.get_dataset("vehicle_status")
tv = sec(vs.data["timestamp"])
ns = vs.data["nav_state"].astype(int)
fl = vs.data["failsafe"].astype(int) if "failsafe" in vs.data else np.zeros(len(ns), int)
j = max(int(np.searchsorted(tv, tf)) - 1, 0)
print("\nAriza aninda: nav_state=%d failsafe=%d" % (ns[j], fl[j]))
print("nav_state / failsafe degisimleri (t-tf):")
prev = None
for t, n, f in zip(tv, ns, fl):
    if (n, f) != prev:
        if t >= tf - 30:
            print("%7.1f  nav_state=%d failsafe=%d" % (t - tf, n, f))
        prev = (n, f)
