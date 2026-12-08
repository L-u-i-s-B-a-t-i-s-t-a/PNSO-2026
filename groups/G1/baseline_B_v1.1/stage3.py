"""stage3.py : STAGE 3, close the ship by draught, Baseline B (as Hold_Capacity_Stage3_Displacement_Basic.py).

    from stage3 import close
    s3 = close(n_B, L, B, D, form=power.form(hull), plant=dict(n_bat=.., gen_kw=.., bt_kw=..))
    # a dictionary: T, C_B, Delta, P, P_op, LWT and its groups, passes, converged

The hull carries 1.030 x C_B x L x B x T tonnes; the ship weighs light ship + deadweight, and the light ship depends
on T, C_B and the power. Guess, compute, correct and repeat until T moves less than 1 cm.

LIGHT SHIP OF BASELINE B (Manual 6.3 to 6.5 for the hull; the electric plant ASSUMED, inputs.py block STAGE 3. B)
    steel       Schneekluth, eq. (23), with the hatch coamings (as Baseline A)
    deckhouse   the forward house, dh_layers layers of H_LAYER over dh_l (Manual 6.3, eq. 25)
    outfit      K_OT x L x B
    machinery   K_EM x installed motor kW (motors, converters, azimuth units) + K_GEN x gensets + K_BT x bow thruster
                + MACH_AUX_T
    battery     the fixed part of the battery system: BATT_FIX_T + BATT_FIX_SLOT x slots (the containers are deadweight)
    cranes      the two centreline cranes of CRANE_LIST (mass each, ASSUMED)
    reserve     R_frac of the groups
"""
from math import sqrt
import inputs as I
from power import service, admiralty


def light_ship(L, B, D, T, C_B, P, n_B, plant):
    """Light ship groups at this draught, block coefficient and power. plant: dict(slots, gen_kw, bt_kw) of the
    round: battery slots, the gensets' total rating and the bow thruster's kW. Returns a dictionary."""
    n_HO = n_B // 2                                    # holds (two bays each)
    l_hold = 2 * I.g_LB + 2 * I.l_c + I.g_LF           # length of one hold, eq. (6)
    C_BD = C_B + I.C_1 * (D - T) / T * (1 - C_B)        # block coefficient up to the deck
    vol_U = L * B * D * C_BD + n_HO * l_hold * (B - 2 * I.w_DH) * I.h_CO
    steel = (vol_U * I.C_ST * (1 + 2e-6 * (L - 120) ** 2) * (1 + 0.057 * (L / D - 12)) * sqrt(30 / (D + 14))
             * (1 + 0.1 * (B / D - 2.1) ** 2) * (1 + 0.2 * (T / D - 0.85)) * (0.92 + (1 - C_BD) ** 2))   # eq. (23)
    k1 = 1 + 0.02 * (I.H_LAYER - 2.6)
    k3 = min(1.0, max(0.95, 0.95 + 0.05 * (L - 100) / 20))
    deckhouse = sum(I.C_DH[:I.dh_layers - 1] + I.C_DH[-1:]) / 1000 * I.dh_l * B * I.H_LAYER * k1 * k3   # eq. (25)
    outfit = I.K_OT * L * B
    P_inst = P / I.ENGINE_LOAD                         # installed motor power, both motors
    machinery = I.K_EM * P_inst + I.K_GEN * plant["gen_kw"] + I.K_BT * plant["bt_kw"] + I.MACH_AUX_T
    battery = I.BATT_FIX_T + I.BATT_FIX_SLOT * plant["slots"]
    cranes = sum(c[1] for c in I.CRANE_LIST)
    groups = steel + deckhouse + outfit + machinery + battery + cranes
    return dict(steel=steel, deckhouse=deckhouse, outfit=outfit, machinery=machinery, battery=battery, cranes=cranes,
                tank=0.0, reserve=groups * I.R_frac, LWT=groups * (1 + I.R_frac), P_inst=P_inst)


def katsoulis(L, B, weight):
    """C_B and T together for this weight (Katsoulis, eq. 19): a small loop of its own."""
    T_try = B / 4.0
    for _ in range(50):
        C_B = 0.8217 * L ** 0.42 * B ** -0.3072 * T_try ** 0.1721 * I.V ** -0.6135
        T = weight / (1.030 * C_B * L * B)
        if abs(T - T_try) < 0.01:
            break
        T_try = T
    return C_B, T


def power_at(L, B, T, C_B, form, V=None):
    """Service power at V (default: the service speed I.V), kW, the brake power of the motors with the sea margin.
    Holtrop-Mennen on the form of the round's hull (power.py, two azimuth units); without a form, Admiralty."""
    V = I.V if V is None else V
    if form is None:
        return admiralty(1.030 * C_B * L * B * T, V)
    return service(L, B, T, C_B, form, V)["P"]


def close(n_B, L, B, D, verbose=True, form=None, plant=None):
    plant = plant or dict(slots=16, gen_kw=500.0, bt_kw=200.0)
    C_B, T = I.C_B_assumed, B / 4.0
    converged = False
    for i in range(I.MAX_PASSES):
        displ = 1.030 * C_B * L * B * T                # 1 what the hull displaces
        P = power_at(L, B, T, C_B, form)               # 2 power at the service speed
        w = light_ship(L, B, D, T, C_B, P, n_B, plant) # 3 light ship
        weight = w["LWT"] + I.DWT                      # 4 the weight the ship really has
        C_B_new, T_new = katsoulis(L, B, weight)       # 5 new C_B and T together
        if I.SHOW_PASSES:
            print(f"         pass {i + 1}: T {T:.2f} m, weight {weight:.0f} t, hull {displ:.0f} t, "
                  f"shortfall {weight - displ:+.0f} t -> T {T_new:.2f} m, C_B {C_B_new:.3f}")
        moved = abs(T_new - T)
        C_B, T = C_B_new, T_new
        if moved < 0.01:
            converged = True
            break
    Delta = 1.030 * C_B * L * B * T
    P = power_at(L, B, T, C_B, form)
    w = light_ship(L, B, D, T, C_B, P, n_B, plant)
    P_adm = admiralty(Delta, I.V)
    prop = service(L, B, T, C_B, form, I.V) if form is not None else None
    P_op = power_at(L, B, T, C_B, form, I.V_OP)        # at the operating speed: the battery
    P_tr = power_at(L, B, T, C_B, form, I.V_TR)        # at the mainland transit speed: the gensets
    if verbose:
        if not converged:
            print(f"STAGE 3  NOT CONVERGED after {I.MAX_PASSES} passes: do not use these numbers.")
        print(f"STAGE 3  closed in {i + 1} passes: T {T:.3f} m, C_B {C_B:.4f}, displacement {Delta:.0f} t, "
              f"power {P:.0f} kW at {I.V:.1f} kn (Admiralty {P_adm:.0f}), {P_op:.0f} kW at {I.V_OP:.2f} kn, "
              f"{P_tr:.0f} kW at {I.V_TR:.1f} kn, freeboard {D - T:.2f} m")
        print(f"         light ship {w['LWT']:.0f} t (steel {w['steel']:.0f}, deckhouse {w['deckhouse']:.0f}, "
              f"outfit {w['outfit']:.0f}, machinery {w['machinery']:.0f}, battery system {w['battery']:.0f}, "
              f"cranes {w['cranes']:.0f}, reserve {w['reserve']:.0f}) + deadweight {I.DWT:.0f} t")
    return dict(T=T, C_B=C_B, Delta=Delta, P=P, P_adm=P_adm, prop=prop, P_op=P_op, P_tr=P_tr, passes=i + 1,
                converged=converged, **w)


if __name__ == "__main__":          # python stage3.py : Stage 3 alone, at the bays and dimensions of Stage 1
    import stage1
    from deadweight import deadweight
    from make_hull import make_hull
    from power import form
    s1 = stage1.run(verbose=False)
    dw = deadweight(None, verbose=True)
    I.DWT = dw["DWT"]
    hull = make_hull(I.C_B_assumed, I.LCB, s1["L"], s1["B"], s1["T0"], s1["D"], warn=False)
    close(s1["n_B"], s1["L"], s1["B"], s1["D"], form=form(hull))
