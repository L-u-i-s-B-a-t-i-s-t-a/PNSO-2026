"""Hold Capacity · CONTROL PROGRAM: Stages 1, 2 and 3 and make_hull in one run.

T. Santos, L. Batista · Ship and Ocean Systems Design 2026          Group 3, test version: please report anything that does not run or does not match

The three course programs, joined so that the numbers pass from one stage to the next by themselves:

  Hold_Capacity_Stage1_Basic.py               STAGE 1  main dimensions from the number of containers
  make_hull.py                                HULL     a KCS-like hull at C_B, LCB, L, B, T, D (Lackenby + stretch)
  Hold_Capacity_Stage2_Basic.py               STAGE 2  count the containers in that hull, bay by bay, tier by tier
  Hold_Capacity_Stage3_Displacement_Basic.py  STAGE 3  close the ship by draught: light ship + deadweight = displacement

How the control works (the same loop as the handout "From capacity to displacement"):

  INPUTS (all of them, by stage)  ->  STAGE 1 once
  ROUND 1, 2, ...
      HULL     make the hull at C_B_hull, T_hull (round 1: the assumed C_B and T0 of the statistics)
      STAGE 2  count. If the hold holds fewer than N_H containers: two bays more (one hold), L grows, count again
      STAGE 3  close by draught at the present number of bays
      CHECK    closed C_B and T against the ones the hull was made with:
                 MOVED      -> the next round makes the hull at the closed C_B and T
                 NOT MOVED  -> done: the hull of Stage 2 is the hull of the closed ship

The formulas are the ones of the three released programs, unchanged. Only the inputs that Stage 2 and Stage 3 used to
copy by hand from the stage before (L, B, D, T, n_B, N_H, ...) are now computed.

CHECK (the defaults): Stage 1 gives 14 bays, L 128.4, B 22.05, D 11.33 m, T0 7.87 m.
Round 1 (hull at C_B 0.680, T 7.87 m): 14 bays hold 258 of 268 -> 16 bays, L 141.5 m. Stage 3 closes at T 6.68 m,
C_B 0.631, 6,336 kW, light ship 4,661 t, displacement 13,554 t: MOVED.  Round 2 (hull at C_B 0.631, T 6.68 m) counts
again, closes at the same values and prints NOT MOVED.

RUN IT
  Python 3 and numpy. Put make_hull.py (Week 3) and KCS_offsets.csv (Tools and resources) in the same folder as this file (or paste this program in a
  new cell at the end of the Demo 8 notebook, after the cells that define make_hull and hull_y). Change the INPUTS, run.
  Set SHOW_PASSES = True to see every pass of the draught loop of Stage 3.

Disclaimer: this example is a generalization that illustrates the process. It does not address a ship with the
superstructure positioned forward, nor the space for LNG equipment and tanks. Both change the arrangement (bridge and
sight line, length, hold and deck space), so the equations might have to be adapted.
Not modelled separately (omitted for clarity): the transverse bulkheads between holds, the ends of the hatch coamings,
the tank top, girders, cell guides and the contents of the engine room. Their space is inside the 6.55 m per 20 ft bay
and inside the allowances L_AP, L_ER and L_FP.
"""
from math import exp, log, floor, ceil, sqrt

try:
    make_hull, hull_y                      # already defined (Demo 8 notebook)?
except NameError:
    from make_hull import make_hull, hull_y

# ======================================================================================================================
# INPUTS: everything the program is given, by stage, and where each number comes from
# ======================================================================================================================

# ---- STAGE 1. A. THE BRIEF and the designer's choices ----------------------------------------------------------------
N_TEU = 596            # total containers (TEU), from the owner's brief
s_H = 0.45             # share carried in the hold (a choice; the manual sweeps 0.30 to 0.50)
add_row, add_tier = 1, 1   # 0 or 1: one more row or tier than the whole number of step 3

# ---- STAGE 1. B. FROM SIMILAR SHIPS: the lengths at the ends of the ship ---------------------------------------------
# Give them in metres (USE_RATIOS = False) or as fractions of the length L (USE_RATIOS = True).
USE_RATIOS = False
L_AP_m, L_ER_m, L_FP_m = 4.0, 17.6, 15.1     # aft peak, engine room, fore peak (m)
r_AP, r_ER, r_FP = 0.035, 0.156, 0.134       # the same three as fractions of L

# ---- STAGE 1. C. FROM A REFERENCE SHIP (Design Manual I.3, I.5, III.1), metres ---------------------------------------
w_DH, h_DB, h_CO, c_HC = 2.1, 0.8, 1.6, 0.49   # double hull, double bottom, coaming, margin under the hatch cover
t_cover = 0.6                                  # hatch cover
n_l = 2                                        # deck bays over the engine room
x_eye, h_eye = 10.8, 1.8                       # officer's eye: distance from the stern, height above the bridge deck
C_B_assumed = 0.68                             # assumed block coefficient: k_U, the first hull and the start of Stage 3

# ---- STAGE 1. D. FROM TABLES AND STANDARDS ---------------------------------------------------------------------------
g_BC, g_BF = 0.15, 0.08                        # beam gaps, Table 2.9.2 (lower values)
b_c, h_c = 2.438, 2.896                        # high-cube container: width, height
gap, bay = 0.013, 6.55                         # gap added to each tier; length of one bay

# ---- STAGE 2 (HULL). The hull form -----------------------------------------------------------------------------------
LCB = -1.0             # centre of buoyancy, per cent of L from midship (+ forward); the KCS has about -0.7
deck_pitch = 2.464     # m, container pitch across the deck (rows on deck)

# ---- STAGE 3. A. FROM THE BRIEF --------------------------------------------------------------------------------------
V = 16.5               # service speed, knots
DWT = 8893.0           # deadweight, t (fixed by the brief of the Manual)

# ---- STAGE 3. B. FROM THE REFERENCE SHIP AND THE MANUAL (sections 6.1 to 6.6) ----------------------------------------
C_N = 403.0                       # Admiralty constant of the reference ship (Manual 6.1)
g_LB, g_LF, l_c = 0.115, 0.180, 6.058          # guide clearances and 20 ft container length (m)
C_ST, C_1 = 0.093, 0.25           # Schneekluth steel constant; C_BD constant (Manual 6.3)
K_OT, R_frac = 0.36, 0.02         # outfit, t per m2; reserve margin (Manual 6.5)
C_DH = [57, 55, 52, 53, 40]       # deckhouse weights, kp per m3, layers I-IV and wheelhouse (Manual 6.3)
dh_l, dh_layers = 12.0, 5         # deckhouse length (m) and number of layers
rpm, mach_exp = 500.0, 1.0        # engine speed; exponent of the machinery weight as printed in the Manual (eq. 28)

# ---- CONTROL ---------------------------------------------------------------------------------------------------------
MAX_ROUNDS = 6         # hull -> count -> close; a loop must have a limit
MAX_PASSES = 50        # passes of the draught loop of Stage 3
TOL_CB, TOL_T = 0.003, 0.05       # MOVED if the closed C_B or T differ more than this from the hull's
SHOW_PASSES = False    # True: print every pass of the draught loop


# ======================================================================================================================
# STAGE 1: MAIN DIMENSIONS FROM THE NUMBER OF CONTAINERS (as Hold_Capacity_Stage1_Basic.py)
# ======================================================================================================================
k_U = 0.5 * C_B_assumed + 0.4                  # eq. (8): hold utilisation

# ---- 1. split
N_H = round(s_H * N_TEU)                       # containers in the hold
N_D = N_TEU - N_H                              # containers on deck

# ---- 2. first estimate from statistics (Panama fit, B <= 32.2 m)
L0 = 113.5 + 0.082 * N_H - 3607.5 / N_H
B0 = exp(0.674 - 2.7e-4 * N_H + 0.44 * log(N_H))
D0 = exp(0.249 - 5.36e-6 * N_H + 0.375 * log(N_H))
T0 = -6.05 + 2.49 * log(N_H)

# ---- 3. whole rows and tiers
n_R = floor((B0 - 2 * w_DH) / 2.54) + add_row
n_T = floor((D0 + h_CO - h_DB - c_HC) / (h_c + gap)) + add_tier

# ---- 4. bays: the smallest even number that holds N_H
n_B = ceil(N_H / (n_R * n_T * k_U) - 1e-9)
if n_B % 2 == 1:
    n_B = n_B + 1                              # bays go in pairs

# ---- 5. the dimensions
def L_AP(L):
    return r_AP * L if USE_RATIOS else L_AP_m
def L_ER(L):
    return r_ER * L if USE_RATIOS else L_ER_m
def L_FP(L):
    return r_FP * L if USE_RATIOS else L_FP_m
def length(nb):
    """L for nb bays: the bays plus the three allowances (repeated until it settles when they are ratios)."""
    L = bay * nb
    for _ in range(20):
        L = bay * nb + L_AP(L) + L_ER(L) + L_FP(L)
    return L

L = length(n_B)
B = 2 * w_DH + 2 * g_BC + n_R * b_c + g_BF * (n_R - 1)
D = n_T * (h_c + gap) + h_DB + c_HC - h_CO

# ---- 6. ratio check: the manual's table, Panama row chosen by N_H
if N_H < 1000:
    rng = {"L/B": (5.2, 6.5), "B/D": (1.7, 2.2), "B/T": (2.4, 3.2), "L/D": (10.5, 13.0), "T/D": (0.63, 0.79)}
elif N_H < 1500:
    rng = {"L/B": (5.7, 7.5), "B/D": (1.6, 1.9), "B/T": (2.4, 3.1), "L/D": (10.5, 12.7), "T/D": (0.57, 0.70)}
else:
    rng = {"L/B": (6.5, 8.5), "B/D": (1.5, 1.7), "B/T": (2.4, 2.9), "L/D": (11.0, 13.5), "T/D": (0.55, 0.65)}
value = {"L/B": L / B, "B/D": B / D, "B/T": B / T0, "L/D": L / D, "T/D": T0 / D}

# ---- 7. deck tiers (the sight line is checked bay by bay in Stage 2)
per_tier = (n_B + n_l) * (n_R + 2)             # containers in one deck tier
for n_TD in range(1, 6):
    if per_tier * n_TD >= N_D:
        break

z_BR = 0.22 * L + 0.28 * D ** 1.56 - 0.02 * L ** 0.806 * D ** 1.1     # bridge deck height (eq. 15)

print("=" * 110)
print("STAGE 1")
print(f"hold {N_H} + deck {N_D} = {N_TEU} TEU")
print(f"first estimate  L0 {L0:.1f}  B0 {B0:.2f}  D0 {D0:.2f}  T0 {T0:.2f} m")
print(f"rows {n_R}, tiers {n_T}, bays {n_B}  ->  L {L:.1f}  B {B:.2f}  D {D:.2f} m;  deck tiers {n_TD}")
print("  " + ",  ".join(f"{k} {value[k]:.2f} [{lo}-{hi}] {'ok' if lo <= value[k] <= hi else 'OUT'}"
                        for k, (lo, hi) in rng.items()))


# ======================================================================================================================
# ROUNDS: HULL -> STAGE 2 (count) -> STAGE 3 (close by draught) -> CHECK (MOVED / NOT MOVED)
# ======================================================================================================================
C_B_hull, T_hull = C_B_assumed, T0             # round 1: the hull is made with the assumed C_B and the first draught
for rnd in range(1, MAX_ROUNDS + 1):
    print("=" * 110)
    print(f"ROUND {rnd}: hull made at C_B {C_B_hull:.4f}, T {T_hull:.3f} m, LCB {LCB:+.1f} %")

    # ================================== HULL + STAGE 2: COUNT IN THE REAL HULL ==================================
    # (as Hold_Capacity_Stage2_Basic.py; if the hold is short, two bays more and count again)
    for attempt in range(10):
        L = length(n_B)
        L_AP_ER = L_AP(L) + L_ER(L)            # the aft block with no cargo
        hull = make_hull(C_B_hull, LCB, L, B, T_hull, D, warn=False)

        def rows_in_hold(xs, z_bottom, z_top):
            """Rows that fit across a hold: the narrowest section along its length rules."""
            y = min(min(hull_y(hull, x, z_bottom), hull_y(hull, x, z_top)) for x in xs)
            room = 2 * (y - w_DH) - 2 * g_BC
            return max(0, floor((room + g_BF) / (b_c + g_BF) + 0.01))

        hold = 0
        for k in range(0, n_B, 2):                         # a hold is two bays: they share the cell guides
            x_aft = L_AP_ER + bay * k + 0.3
            x_fwd = L_AP_ER + bay * (k + 2) - 0.3
            xs = [x_aft + (x_fwd - x_aft) * q / 4 for q in range(5)]
            for t in range(n_T):
                z0 = h_DB + t * (h_c + gap)
                z1 = min(z0 + h_c, D)
                r = min(rows_in_hold(xs, z0, z1), n_R)
                r = max(0, n_R - 2 * ceil((n_R - r) / 2))  # rows leave in symmetric pairs (7 -> 5 -> 3)
                hold += 2 * r

        def rows_on_deck(x):
            return floor((2 * (hull_y(hull, x, D) + 0.15) + (deck_pitch - b_c)) / deck_pitch + 0.01)

        z_BR = 0.22 * L + 0.28 * D ** 1.56 - 0.02 * L ** 0.806 * D ** 1.1     # bridge deck height
        z_eye, x_sea = z_BR + h_eye, L + min(2 * L, 500)

        def tiers_visible(x_fwd):
            """Deck tiers a bay can carry under the sight line (SOLAS), at the draught of the hull."""
            z_line = T_hull + (z_eye - T_hull) * (x_sea - x_fwd) / (x_sea - x_eye)
            return max(0, floor((z_line - (D + h_CO + t_cover)) / (h_c + gap)))

        deck = 0
        for k in range(n_B + n_l):                         # the bays over the engine room count too
            x0 = L_AP_ER + bay * (k - n_l)
            r = min(rows_on_deck(x0 + 0.3), rows_on_deck(x0 + bay - 0.3))
            tiers = n_TD if k < n_l else min(n_TD, tiers_visible(x0 + bay))
            deck += r * tiers

        k_U_real = hold / (n_B * n_R * n_T)
        print(f"STAGE 2  {n_B} bays, L {L:.1f} m: hold {hold} (target {N_H}), real k_U {k_U_real:.2f} (Stage 1 used {k_U:.2f}),"
              f" deck {deck} (target {N_D}), total {hold + deck} for {N_TEU}")
        for w_ in hull["warnings"]:
            print("         hull warning:", w_)
        if hold >= N_H:
            break
        n_B += 2
        print(f"         the hold is short: two bays more ({n_B}), the hull is made again at the new length")
    if deck < N_D:
        print(f"         the deck is short by {N_D - deck}: the hold can take them, or add a deck tier (n_TD)")

    # ================================== STAGE 3: CLOSE THE SHIP BY DRAUGHT ==================================
    # (as Hold_Capacity_Stage3_Displacement_Basic.py, at the bays and length of Stage 2)
    C_B = C_B_assumed                              # starting values: the first pass replaces them
    T = B / 2.9
    n_HO = n_B // 2                                # holds (two bays each)
    l_hold = 2 * g_LB + 2 * l_c + g_LF             # length of one hold, eq. (6)
    bridge = 0.22 * L + 0.28 * D ** 1.56 - 0.02 * L ** 0.806 * D ** 1.1     # eq. (15)
    h_layer = (bridge - D) / dh_layers

    for i in range(MAX_PASSES):
        # 1. What the hull displaces at the present C_B and T
        displ = 1.030 * C_B * L * B * T
        # 2. The power for that displacement (Admiralty, eq. 21)
        P = displ ** (2 / 3) * V ** 3 / C_N
        # 3. The light ship at the present T and C_B and that power
        C_BD = C_B + C_1 * (D - T) / T * (1 - C_B)
        vol_U = L * B * D * C_BD + n_HO * l_hold * (B - 2 * w_DH) * h_CO
        w_steel = (vol_U * C_ST * (1 + 2e-6 * (L - 120) ** 2) * (1 + 0.057 * (L / D - 12)) * sqrt(30 / (D + 14))
                   * (1 + 0.1 * (B / D - 2.1) ** 2) * (1 + 0.2 * (T / D - 0.85)) * (0.92 + (1 - C_BD) ** 2))   # eq. (23)
        k1 = 1 + 0.02 * (h_layer - 2.6)
        k3 = min(1.0, max(0.95, 0.95 + 0.05 * (L - 100) / 20))
        w_deckhouse = sum(C_DH[:dh_layers]) / 1000 * dh_l * B * h_layer * k1 * k3                               # eq. (25)
        w_outfit = K_OT * L * B
        w_machinery = 12 * (P / rpm) ** mach_exp + 0.69 * P ** 0.70                                             # eq. (28)
        groups = w_steel + w_deckhouse + w_outfit + w_machinery
        LWT = groups * (1 + R_frac)
        # 4. The weight the ship really has, and the shortfall of the hull
        weight = LWT + DWT
        shortfall = weight - displ
        # 5. New C_B and T for that weight, together (Katsoulis, eq. 19)
        T_try = B / 2.9
        for j in range(50):
            C_B_new = 0.8217 * L ** 0.42 * B ** -0.3072 * T_try ** 0.1721 * V ** -0.6135
            T_new = weight / (1.030 * C_B_new * L * B)
            if abs(T_new - T_try) < 0.01:
                break
            T_try = T_new
        if SHOW_PASSES:
            print(f"         pass {i + 1}: T {T:.2f} m, weight {weight:.0f} t, hull {displ:.0f} t, "
                  f"shortfall {shortfall:+.0f} t -> T {T_new:.2f} m, C_B {C_B_new:.3f}")
        # 6. Compare with the draught this pass started from
        moved = abs(T_new - T)
        C_B, T = C_B_new, T_new
        if moved < 0.01:
            break
    else:
        print(f"STAGE 3  NOT CONVERGED after {MAX_PASSES} passes: do not use these numbers.")

    Delta = 1.030 * C_B * L * B * T
    P = Delta ** (2 / 3) * V ** 3 / C_N
    print(f"STAGE 3  closed in {i + 1} passes: T {T:.3f} m, C_B {C_B:.4f}, displacement {Delta:.0f} t, power {P:.0f} kW,"
          f" freeboard {D - T:.2f} m")
    print(f"         light ship {LWT:.0f} t (steel {w_steel:.0f}, deckhouse {w_deckhouse:.0f}, outfit {w_outfit:.0f},"
          f" machinery {w_machinery:.0f}, reserve {LWT - groups:.0f}) + deadweight {DWT:.0f} t")

    # ================================== CHECK: IS THE HULL THE HULL OF THE CLOSED SHIP? ==================================
    if abs(C_B - C_B_hull) > TOL_CB or abs(T - T_hull) > TOL_T:
        print(f"MOVED: C_B {C_B_hull:.4f} -> {C_B:.4f}, T {T_hull:.3f} -> {T:.3f} m. The next round makes the hull at the closed values.")
        C_B_hull, T_hull = C_B, T
    else:
        print("NOT MOVED: the hull of Stage 2 is the hull of the closed ship. Done.")
        break
else:
    print(f"MAX_ROUNDS ({MAX_ROUNDS}) reached without NOT MOVED: do not use these numbers.")

# ======================================================================================================================
# THE DESIGN
# ======================================================================================================================
print("=" * 110)
print(f"DESIGN: {N_TEU} TEU ({hold} hold + {deck} deck counted), {n_B} bays, {n_R} rows, {n_T} tiers, {n_TD} deck tiers")
print(f"        L {L:.1f} m, B {B:.3f} m, D {D:.3f} m, T {T:.3f} m, C_B {C_B:.4f}, displacement {Delta:.0f} t,"
      f" light ship {LWT:.0f} t, power {P:.0f} kW at {V} kn")
print(f"        hull: V {hull['h']['V']:,.0f} m3, C_P {hull['h']['CP']:.4f}, C_M {hull['h']['CM']:.4f},"
      f" C_WP {hull['h']['CWP']:.4f}, KB {hull['h']['KB']:.2f} m, KM {hull['h']['KM']:.2f} m")
