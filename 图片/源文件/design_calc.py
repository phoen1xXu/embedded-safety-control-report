"""Design-value calculations for the single-foot vacuum adsorption loop.

Working point moved to 55 kPa on the vendor force curve; the loop is closed on
vacuum pressure, force is the static map. Prints the numbers quoted in 2.2/3.3.
"""
import numpy as np

# piab S.B50SF50 rated vertical holding force (kPa -> N)
P_RATED = np.array([20.0, 60.0, 90.0])
F_RATED = np.array([33.0, 65.0, 82.0])

# ---- mechanical requirement -------------------------------------------------
m, g, mu, n_s = 8.0, 9.81, 0.7, 3
G = m * g
N_req = G / (mu * n_s)
F_nom, F_warn, F_crit, F_max = 60.0, 45.0, 38.0, 68.0

# ---- pump / cup -------------------------------------------------------------
P_PUMP = 70.0         # kPa, TM30A-A ultimate vacuum
X_MAX = 65.0          # kPa, control ceiling (5 kPa margin to the pump limit)
P_W = 55.0            # kPa, design working point
V_CH, Q_P = 30e-3, 0.1  # L, L/s
TAU_C, TAU_P = 0.3, 0.05

print("G = %.1f N, N_req = %.2f N, SF at F_nom = %.2f" % (G, N_req, F_nom / N_req))
print("vendor force at %.0f kPa = %.1f N" % (P_W, np.interp(P_W, P_RATED, F_RATED)))
for name, f in (("F_crit", F_crit), ("F_warn", F_warn), ("F_nom", F_nom), ("F_max", F_max)):
    print("  %-7s %5.1f N -> %5.2f kPa" % (name, f, np.interp(f, F_RATED, P_RATED)))

K_F = (F_RATED[1] - F_RATED[0]) / (P_RATED[1] - P_RATED[0])   # N/kPa, 20-60 kPa segment
print("local force gain K_F = %.3f N/kPa (20-60 kPa)" % K_F)
print("plant gain K = %.1f kPa/unit command (control ceiling)" % X_MAX)
print("tau_c = V/Q_p = %.3f s" % (V_CH / Q_P))

# ---- PI loop on pressure ----------------------------------------------------
TI = 0.15
KP_NOM = 0.047 * 60.0 / X_MAX      # same closed-loop placement as the 60 kPa plant


def open_loop(w, kp, k=X_MAX, ti=TI):
    s = 1j * w
    return kp * k * (ti * s + 1) / (ti * s * (TAU_P * s + 1) * (TAU_C * s + 1))


def margins(kp, k=X_MAX, ti=TI):
    w = np.logspace(-2, 3, 40000)
    L = open_loop(w, kp, k, ti)
    mag, ph = np.abs(L), np.degrees(np.angle(L))
    i = np.argmin(np.abs(mag - 1.0))
    j = np.argmin(np.abs(ph + 180.0))
    gm = -20 * np.log10(mag[j]) if mag[j] > 0 else float("inf")
    return w[i], 180.0 + ph[i], gm


print("\nPI: Kp = %.4f, Ti = %.3f, Ki = %.3f" % (KP_NOM, TI, KP_NOM / TI))
for tag, kp in (("low", 0.85 * KP_NOM), ("mid", KP_NOM), ("high", 1.28 * KP_NOM)):
    wc, pm, gm = margins(kp)
    print("  %-5s Kp=%.4f Ki=%.4f -> wc %.2f rad/s, PM %.1f deg, GM %.1f dB"
          % (tag, kp, kp / TI, wc, pm, gm))

print("\nrobustness, fixed mid gain:")
for scale in (0.7, 1.0, 1.3):
    wc, pm, gm = margins(KP_NOM, k=X_MAX * scale)
    print("  K x %.1f -> wc %.2f rad/s, PM %.1f deg" % (scale, wc, pm))

# ---- discrete step response -------------------------------------------------
TS, H = 5e-3, 1e-4


def plant_rhs(x, u):
    # x = [v1, v2], transfer X_MAX/((TAU_P s+1)(TAU_C s+1))
    v1, v2 = x
    return np.array([(-v1 + u) / TAU_P, (-v2 + v1) / TAU_C])


def step_response(kp, ti, ref=X_MAX * 54 / 65, t_end=6.0, leak_at=None):
    n = int(t_end / TS)
    x = np.zeros(2)
    t = np.arange(n) * TS
    y = np.zeros(n)
    u, e1 = 0.0, 0.0
    for i in range(n):
        y[i] = X_MAX * x[1]
        e = ref - y[i]
        u = min(1.0, max(0.0, u + kp * (e - e1) + kp / ti * TS * e))
        e1 = e
        u_eff = u - (5.0 / X_MAX if leak_at is not None and t[i] >= leak_at else 0.0)
        for _ in range(int(TS / H)):
            k1 = plant_rhs(x, u_eff)
            k2 = plant_rhs(x + 0.5 * H * k1, u_eff)
            k3 = plant_rhs(x + 0.5 * H * k2, u_eff)
            k4 = plant_rhs(x + H * k3, u_eff)
            x = x + H / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
    def settle(frac):
        idx = np.where(np.abs(y - ref) > frac * ref)[0]
        return t[idx[-1]] + TS if len(idx) else 0.0
    return t, y, settle(0.10), settle(0.02), y.max()


for leak in (None, 3.0):
    t, y, ts90, ts2, ymax = step_response(KP_NOM, TI, leak_at=leak)
    print("\nstep%s: peak %.2f kPa, 90%% settling %.2f s, 2%% settling %.2f s, ss %.2f kPa"
          % (" +5 kPa leak @3 s" if leak else "", ymax, ts90, ts2, y[-1]))
