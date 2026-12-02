from pyulog import ULog
import numpy as np, sys
u = ULog(sys.argv[1])
est = u.get_dataset("vehicle_local_position")
t0 = int(est.data["timestamp"][0])
sec = lambda a: (np.asarray(a).astype("int64") - t0) / 1e6
gt = u.get_dataset("vehicle_local_position_groundtruth")
tg = sec(gt.data["timestamp"])
z = -gt.data["z"]
z = z - np.median(z[:300])
at = u.get_dataset("vehicle_attitude_groundtruth")
ta = sec(at.data["timestamp"])
q = [at.data["q[%d]" % i] for i in range(4)]
roll = np.degrees(np.arctan2(2 * (q[0] * q[1] + q[2] * q[3]), 1 - 2 * (q[1] ** 2 + q[2] ** 2)))
pitch = np.degrees(np.arcsin(np.clip(2 * (q[0] * q[2] - q[3] * q[1]), -1, 1)))
msgs = [(float(sec([m.timestamp])[0]), m.message) for m in u.logged_messages]
tf = next(t for t, tx in msgs if "injected" in tx.lower())
print("ariza t=%.1f s" % tf)
print(" t-tf  irtifa  roll_deg  pitch_deg")
for dt in np.arange(-2, 40, 1.0):
    t = tf + dt
    if t > ta[-1]:
        break
    print("%5.0f %7.2f %9.1f %10.1f" % (dt, np.interp(t, tg, z), np.interp(t, ta, roll), np.interp(t, ta, pitch)))
after = ta > tf
big = [i for i in np.where((abs(roll) > 45) | (abs(pitch) > 45))[0] if ta[i] > tf]
print("\n|roll| veya |pitch| 45 dereceyi ilk asti: %s" % ("arizadan %.1f s sonra" % (ta[big[0]] - tf) if big else "asmadi"))
print("Maks |roll| %.0f, maks |pitch| %.0f derece (arizadan sonra)" % (abs(roll[after]).max(), abs(pitch[after]).max()))
