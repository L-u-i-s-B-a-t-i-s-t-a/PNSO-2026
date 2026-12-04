"""stage3.py : STAGE 3, close the ship by draught (as Hold_Capacity_Stage3_Displacement_Basic.py).

    from stage3 import close
    s3 = close(n_B, L, B, D)    # a dictionary: T, C_B, Delta, P, LWT and its groups, passes, converged

The hull carries 1.030 x C_B x L x B x T tonnes; the ship weighs light ship + deadweight, and the light ship depends
on T and C_B. Guess, compute, correct and repeat until T moves less than 1 cm.
"""
from math import sqrt
import inputs as I


def light_ship(L, B, D, T, C_B, P, n_B):
    """Light ship groups (Manual 6.3 to 6.5) at this draught, block coefficient and power. Returns a dictionary."""
    n_HO = n_B // 2                                    # holds (two bays each)
    l_hold = 2 * I.g_LB + 2 * I.l_c + I.g_LF           # length of one hold, eq. (6)
    bridge = 0.22 * L + 0.28 * D ** 1.56 - 0.02 * L ** 0.806 * D ** 1.1     # eq. (15)
    h_layer = (bridge - D) / I.dh_layers

    C_BD = C_B + I.C_1 * (D - T) / T * (1 - C_B)        # block coefficient up to the deck
    vol_U = L * B * D * C_BD + n_HO * l_hold * (B - 2 * I.w_DH) * I.h_CO
    steel = (vol_U * I.C_ST * (1 + 2e-6 * (L - 120) ** 2) * (1 + 0.057 * (L / D - 12)) * sqrt(30 / (D + 14))
             * (1 + 0.1 * (B / D - 2.1) ** 2) * (1 + 0.2 * (T / D - 0.85)) * (0.92 + (1 - C_BD) ** 2))   # eq. (23)
    k1 = 1 + 0.02 * (h_layer - 2.6)
    k3 = min(1.0, max(0.95, 0.95 + 0.05 * (L - 100) / 20))
    deckhouse = sum(I.C_DH[:I.dh_layers]) / 1000 * I.dh_l * B * h_layer * k1 * k3                     # eq. (25)
    outfit = I.K_OT * L * B
    machinery = 12 * (P / I.rpm) ** I.mach_exp + 0.69 * P ** 0.70                                     # eq. (28)
    groups = steel + deckhouse + outfit + machinery
    return dict(steel=steel, deckhouse=deckhouse, outfit=outfit, machinery=machinery,
                reserve=groups * I.R_frac, LWT=groups * (1 + I.R_frac))


def katsoulis(L, B, weight):
    """C_B and T together for this weight (Katsoulis, eq. 19): a small loop of its own."""
    T_try = B / 2.9
    for _ in range(50):
        C_B = 0.8217 * L ** 0.42 * B ** -0.3072 * T_try ** 0.1721 * I.V ** -0.6135
        T = weight / (1.030 * C_B * L * B)
        if abs(T - T_try) < 0.01:
            break
        T_try = T
    return C_B, T


def close(n_B, L, B, D, verbose=True):
    C_B, T = I.C_B_assumed, B / 2.9                    # starting values: the first pass replaces them
    converged = False
    for i in range(I.MAX_PASSES):
        displ = 1.030 * C_B * L * B * T                # 1 what the hull displaces
        P = displ ** (2 / 3) * I.V ** 3 / I.C_N        # 2 power (Admiralty, eq. 21)
        w = light_ship(L, B, D, T, C_B, P, n_B)        # 3 light ship
        weight = w["LWT"] + I.DWT                      # 4 the weight the ship really has
        C_B_new, T_new = katsoulis(L, B, weight)       # 5 new C_B and T together
        if I.SHOW_PASSES:
            print(f"         pass {i + 1}: T {T:.2f} m, weight {weight:.0f} t, hull {displ:.0f} t, "
                  f"shortfall {weight - displ:+.0f} t -> T {T_new:.2f} m, C_B {C_B_new:.3f}")
        moved = abs(T_new - T)                         # 6 compare with the start of the pass
        C_B, T = C_B_new, T_new
        if moved < 0.01:
            converged = True
            break

    Delta = 1.030 * C_B * L * B * T
    P = Delta ** (2 / 3) * I.V ** 3 / I.C_N
    if verbose:
        if not converged:
            print(f"STAGE 3  NOT CONVERGED after {I.MAX_PASSES} passes: do not use these numbers.")
        print(f"STAGE 3  closed in {i + 1} passes: T {T:.3f} m, C_B {C_B:.4f}, displacement {Delta:.0f} t, "
              f"power {P:.0f} kW, freeboard {D - T:.2f} m")
        print(f"         light ship {w['LWT']:.0f} t (steel {w['steel']:.0f}, deckhouse {w['deckhouse']:.0f}, "
              f"outfit {w['outfit']:.0f}, machinery {w['machinery']:.0f}, reserve {w['reserve']:.0f}) + deadweight {I.DWT:.0f} t")
    return dict(T=T, C_B=C_B, Delta=Delta, P=P, passes=i + 1, converged=converged, **w)


if __name__ == "__main__":          # python stage3.py : Stage 3 alone, at the bays and dimensions of Stage 1
    import stage1
    s1 = stage1.run(verbose=False)
    if I.DWT is None:               # Baseline A: no deadweight in the brief, build it up at the starting power
        from deadweight import deadweight
        I.DWT = deadweight(I.P_START)["DWT"]
    close(s1["n_B"], s1["L"], s1["B"], s1["D"])
