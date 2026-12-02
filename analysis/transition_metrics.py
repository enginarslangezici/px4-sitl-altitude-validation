from pyulog import ULog
import numpy as np, sys
u = ULog(sys.argv[1])
est = u.get_dataset("vehicle_local_position")
t0 = int(est.data["timestamp"][0])
sec = lambda x: (x.astype("int64") - t0) / 1e6
te = sec(est.data["timestamp"])
alt = -est.data["z"]
gs = np.hypot(est.data["vx"], est.data["vy"])
vs = u.get_dataset("vtol_vehicle_status")
tv = sec(vs.data["timestamp"])
st = vs.data["vehicle_vtol_state"].astype(int)
ev = [(tv[i], int(st[i])) for i in np.where(np.diff(st) != 0)[0] + 1]
def first(code):
    return next(t for t, s in ev if s == code)
to_fw, fw, to_mc, mc = first(1), first(4), first(2), first(3)
a = u.get_dataset("airspeed_validated")
key = next(k for k in ("calibrated_airspeed_m_s", "true_airspeed_m_s") if k in a.data)
ta, aa = sec(a.data["timestamp"]), a.data[key]
win = lambda t, x, lo, hi: x[(t >= lo) & (t <= hi)]
ref = win(te, alt, to_fw - 5, to_fw).mean()
seg_t = te[(te >= to_fw) & (te <= fw + 15)]
seg = win(te, alt, to_fw, fw + 15)
print("Gecis MC->FW suresi: %.1f s" % (fw - to_fw))
print("Gecis oncesi irtifa (5 s ort): %.2f m" % ref)
print("Gecis sirasinda en dusuk irtifa: %.2f m (kayip %.2f m, gecis basindan %.1f s sonra)" % (seg.min(), ref - seg.min(), seg_t[seg.argmin()] - to_fw))
print("Gecis sirasinda en yuksek irtifa: %.2f m (kazanc %.2f m)" % (seg.max(), seg.max() - ref))
print("Hava hizi tepe (gecis +10 s icinde, alan: %s): %.1f m/s" % (key, win(ta, aa, fw - 1, fw + 10).max()))
cr = win(ta, aa, fw + 15, to_mc - 3)
ca = win(te, alt, fw + 15, to_mc - 3)
print("FW seyir: hava hizi %.1f +- %.1f m/s | irtifa %.2f +- %.2f m (min %.1f max %.1f)" % (cr.mean(), cr.std(), ca.mean(), ca.std(), ca.min(), ca.max()))
print("Geri gecis FW->MC suresi: %.1f s" % (mc - to_mc))
after_t = te[te >= to_mc]
after_g = gs[te >= to_mc]
slow = after_t[after_g < 0.5]
print("Geri gecis baslangicindan yer hizi < 0.5 m/s olana kadar: %s" % ("%.1f s" % (slow[0] - to_mc) if len(slow) else "olmadi"))
w = win(te, alt, to_mc, mc + 20)
print("Geri gecis boyunca irtifa araligi: %.2f .. %.2f m" % (w.min(), w.max()))
