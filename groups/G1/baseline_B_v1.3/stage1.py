"""stage1.py : STAGE 1, main dimensions from the number of containers, Baseline B.

    from stage1 import run, length
    s1 = run()              # a dictionary: N_H, N_D, L0, B0, D0, T0, n_R, n_T, n_B, L, B, D, n_TD, n_BB, k_U, ratios
    L = length(8)           # the length for another number of bays (with the battery bays of I.N_BAT)

What differs from Baseline A (Hold_Capacity_B_Stages_1_2_3.py, the first student program):
  * rows and tiers are CHOSEN (N_ROWS, N_TIERS + the versions add_row, add_tier): the statistics of the manual are for
    ships of 300 TEU and more, and are printed as a comparison only
  * the aft block is the azimuth thruster room at the transom and the machinery space, with deck bays of cargo over
    them (MR_DECK_OVER_AP)
    (N_MR_DECK_BAYS) and the aft crane's foundation at its forward end
  * the battery stack is an open-top hold in the middle of the cargo length, between two cargo blocks, with the forward
    crane's foundation just forward of it: L = aft block + cargo bays + battery block + forward block
  * the forward block is the auxiliary machinery space (gensets, bow thruster) and the fore peak, under the house
  * no sight-line rule: the bridge is forward of all the cargo; the deck tiers are the fewest that carry N_D
"""
from math import exp, log, ceil
import inputs as I


# ---- the blocks at the ends of the ship (step 5) ---------------------------------------------------------------------
def batt_per_bay():
    """Battery slots of one bay, nominal: the hold's rows x (the hold's tiers + BATT_DECK_TIERS)."""
    return (I.N_ROWS + I.add_row) * (I.N_TIERS + I.add_tier + I.BATT_DECK_TIERS)


def n_bb(n_bat):
    """Battery bays for n_bat containers."""
    return max(1, ceil(n_bat / batt_per_bay() - 1e-9))


def nbb_now():
    return I.N_BB if I.N_BB else n_bb(I.N_BAT)


def batt_block():
    """Length of the battery block: its bays, the extra bulkhead that closes it and the forward crane's gap."""
    return nbb_now() * I.BATT_BAY_H + I.BATT_BH + I.L_CRANE_m


def n_aft(n_B):
    """Cargo bays aft of the battery hold: BATT_AFT_BAYS (a design variable), or half the holds, rounded up."""
    if I.BATT_AFT_BAYS is not None:                 # the designer's choice (even, at most n_B)
        return min(n_B, I.BATT_AFT_BAYS)
    return 2 * ceil(n_B / 4)


def bay_x(k, n_B, L):
    """x (m from the AP) of the aft end of cargo bay k (0 = aftmost): the battery block sits after bay n_aft - 1."""
    x = L_AP(L) + L_ER(L) + I.bay * k
    return x + batt_block() if k >= n_aft(n_B) else x


def batt_x(n_B, L):
    """x of the aft end of the battery bays (the hold amidships, abaft its extra bulkhead)."""
    return L_AP(L) + L_ER(L) + I.bay * n_aft(n_B) + I.BATT_BH


def mr_deck_x(L):
    """x (aft ends) of the deck bays over the machinery space, from the aft crane's foundation (L_CRANE_m at the
    forward end of the machinery space) aft; over the thruster room too if MR_DECK_OVER_AP (L_ER makes room for
    them)."""
    return [L_AP(L) + L_ER(L) - I.L_CRANE_m - (j + 1) * I.bay for j in range(I.N_MR_DECK_BAYS)]


def crane_xs(n_B, L):
    """x of each crane of CRANE_LIST: the aft one at the forward end of the machinery space, the forward one in the
    gap forward of the battery stack (both on the centreline)."""
    aft = L_AP(L) + L_ER(L) - I.L_CRANE_m / 2
    fwd = batt_x(n_B, L) + nbb_now() * I.BATT_BAY_H + I.L_CRANE_m / 2
    return [aft, fwd][:len(I.CRANE_LIST)]


def deck_bays_x(n_B, L):
    """x of every deck bay that carries cargo: the cargo bays and those over the machinery space."""
    return [bay_x(k, n_B, L) for k in range(n_B)] + mr_deck_x(L)


def L_AP(L):
    """Aft peak, m."""
    return I.L_AP_m


def L_ER(L):
    """Machinery space, m (the name L_ER is kept from Baseline A): the least machinery space, or longer if the deck
    bays over it and the aft crane's foundation need it; with MR_DECK_OVER_AP the bays may also use the thruster
    room's deck, up to AFT_CLEAR from the AP."""
    over_ap = I.L_AP_m - I.AFT_CLEAR if I.MR_DECK_OVER_AP else 0.0
    return max(I.L_MR_MIN, I.N_MR_DECK_BAYS * I.bay + I.L_CRANE_m - over_ap)


def L_FP(L):
    """Forward block, m: the auxiliary machinery space and the fore peak (at least FP_MIN x L, SOLAS II-1/12)."""
    return I.L_AUX_m + max(I.L_FP_m, I.FP_MIN * L)


def length(n_B):
    """L for n_B cargo bays: the aft block, the bays and the forward block (repeated: the fore peak depends on L)."""
    L = I.bay * n_B
    for _ in range(20):
        L = L_AP(L) + L_ER(L) + I.bay * n_B + batt_block() + L_FP(L)
    return L


def breadth(n_R):
    return 2 * I.w_DH + 2 * I.g_BC + n_R * I.b_c + I.g_BF * (n_R - 1)


def run(verbose=True):
    k_U = 0.5 * I.C_B_assumed + 0.4 if I.K_U is None else I.K_U   # hold utilisation: eq. (8), or K_U of inputs.py

    # 1. split
    N_H = round(I.s_H * I.N_TEU)
    N_D = I.N_TEU - N_H

    # 2. the statistics of the manual (Panama fit): a COMPARISON only, the ship is far below their range
    L0 = 113.5 + 0.082 * N_H - 3607.5 / N_H
    B0 = exp(0.674 - 2.7e-4 * N_H + 0.44 * log(N_H))
    D0 = exp(0.249 - 5.36e-6 * N_H + 0.375 * log(N_H))
    T0_stat = -6.05 + 2.49 * log(N_H)

    # 3. rows and tiers: chosen
    n_R = I.N_ROWS + I.add_row
    n_T = I.N_TIERS + I.add_tier
    B = breadth(n_R)
    I.h_DB = I.h_db(B)                             # the double bottom of this breadth, for every stage
    D = n_T * (I.h_c + I.gap) + I.h_DB + I.c_HC - I.h_CO
    T0 = 0.72 * D                                  # the first draught, to start the hull (ASSUMED, T/D of the GA)

    # 4. bays: the smallest even number that holds N_H
    n_B = ceil(N_H / (n_R * n_T * k_U) - 1e-9)
    if n_B % 2 == 1:
        n_B += 1

    # 5. the dimensions (the battery bays of the first round)
    L = length(n_B)

    # 6. ratios: against the range of make_hull (its parent) and of small feeders (Baseline_B_reference_ships.md)
    rng = {"L/B": (5.0, 7.0), "B/D": (2.0, 3.2), "B/T": (2.5, 4.2), "L/D": (12.0, 17.0), "T/D": (0.60, 0.80)}
    value = {"L/B": L / B, "B/D": B / D, "B/T": B / T0, "L/D": L / D, "T/D": T0 / D}
    ratios = {k: (value[k], lo, hi) for k, (lo, hi) in rng.items()}

    # 7. deck tiers: the fewest that carry N_D (no sight-line cap: the bridge is forward)
    per_tier = (n_B + I.N_MR_DECK_BAYS) * (n_R + I.DECK_EXTRA_ROWS)
    n_TD = next((t for t in range(1, I.N_TD_MAX + 1) if per_tier * t >= N_D), I.N_TD_MAX)

    if verbose:
        print("STAGE 1")
        print(f"hold {N_H} + deck {N_D} = {I.N_TEU} TEU; statistics (comparison only): L0 {L0:.1f}  B0 {B0:.2f}  "
              f"D0 {D0:.2f}  T0 {T0_stat:.2f} m")
        print(f"chosen rows {n_R}, tiers {n_T}; bays {n_B}  ->  L {L:.1f}  B {B:.2f}  D {D:.2f} m (h_DB {I.h_DB:.2f}); "
              f"deck tiers {n_TD} ({per_tier} per tier); aft block {L_AP(L) + L_ER(L):.1f} m "
              f"({nbb_now()} battery bays amidships), forward block {L_FP(L):.1f} m")
        print("  " + ",  ".join(f"{k} {v:.2f} [{lo}-{hi}] {'ok' if lo <= v <= hi else 'OUT'}"
                                for k, (v, lo, hi) in ratios.items()))

    return dict(N_H=N_H, N_D=N_D, L0=L0, B0=B0, D0=D0, T0=T0, n_R=n_R, n_T=n_T, n_B=n_B,
                L=L, B=B, D=D, n_TD=n_TD, k_U=k_U, ratios=ratios)


if __name__ == "__main__":          # python stage1.py : Stage 1 alone
    run()
