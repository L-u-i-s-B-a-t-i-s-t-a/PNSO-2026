"""stage2.py : STAGE 2, count the containers in the real hull, Baseline B (as Hold_Capacity_Stage2_Basic.py).

    from make_hull import make_hull
    from stage2 import count, battery_slots
    hull = make_hull(C_B, LCB, L, B, T, D, warn=False)
    hold, deck = count(hull, n_B, n_R, n_T, n_TD)
    slots = battery_slots(hull, n_bb)

For every hold (two bays) and every tier it asks the hull for its half-breadth and counts the rows that fit across.
On deck: the columns across the deck (at most the hold rows + DECK_EXTRA_ROWS, on one column grid, so they are lost in
symmetric pairs as in the hold), on the cargo bays and on the bays over the machinery space. No sight-line cap: the
bridge is forward. The cranes stand in their own gaps (L_CRANE_m) and take no slots.
The battery slots: the open-top hold amidships, the hold's rows at each tier + BATT_DECK_TIERS above the deck.
reach() gives the farthest stack from its nearest crane (the crane-reach constraint of optimize.py).
"""
from math import floor, ceil
from make_hull import hull_y
import inputs as I
from stage1 import bay_x, batt_x, mr_deck_x, nbb_now


def rows_in_hold(hull, xs, z_bottom, z_top):
    """Rows that fit across a hold: the narrowest section along its length rules (the cell guides are continuous)."""
    y = min(min(hull_y(hull, x, z_bottom), hull_y(hull, x, z_top)) for x in xs)
    room = 2 * (y - I.w_DH) - 2 * I.g_BC
    return max(0, floor((room + I.g_BF) / (I.b_c + I.g_BF) + 0.01))   # 0.01: tolerance for rounded offsets


def rows_on_deck(hull, x):
    """Columns the deck width carries at x (0.15 m overhang each side, as Baseline A)."""
    return floor((2 * (hull_y(hull, x, hull["D"]) + 0.15) + (I.deck_pitch - I.b_c)) / I.deck_pitch + 0.01)


def pairs(r, n_max):
    """Columns on one grid of n_max are lost in symmetric pairs (6 -> 4 -> 2): GA note of 24 Nov, stacks aligned."""
    r = min(r, n_max)
    return max(0, n_max - 2 * ceil((n_max - r) / 2))


def tiers_visible(hull, x_fwd):
    """Kept for the files of Baseline A: the bridge is forward of all the cargo, no cap."""
    return 99


def deck_bay(hull, k, n_TD, n_R=None, n_B=None):
    """Containers on deck bay k (from the aftmost cargo bay), before the crane pedestal."""
    n_R = I.N_ROWS + I.add_row if n_R is None else n_R
    x0 = bay_x(k, n_B if n_B is not None else 99, hull["L"])
    r = min(rows_on_deck(hull, x0 + 0.3), rows_on_deck(hull, x0 + I.bay - 0.3))
    return pairs(r, n_R + I.DECK_EXTRA_ROWS) * n_TD


def count(hull, n_B, n_R, n_T, n_TD, tank_bays=0):
    """Containers in the hold and on deck of this hull with n_B bays. Returns (hold, deck)."""
    L, D = hull["L"], hull["D"]
    hold = 0
    for k in range(0, n_B, 2):                     # a hold is two bays: they share the cell guides
        x_aft = bay_x(k, n_B, L) + 0.3
        x_fwd = bay_x(k, n_B, L) + 2 * I.bay - 0.3
        xs = [x_aft + (x_fwd - x_aft) * q / 4 for q in range(5)]
        for t in range(n_T):
            z0 = I.h_DB + t * (I.h_c + I.gap)
            z1 = min(z0 + I.h_c, D)
            hold += 2 * pairs(rows_in_hold(hull, xs, z0, z1), n_R)
    deck = sum(deck_bay(hull, k, n_TD, n_R, n_B) for k in range(n_B))
    for x0 in mr_deck_x(L):                        # over the machinery space
        r = min(rows_on_deck(hull, x0 + 0.3), rows_on_deck(hull, x0 + I.bay - 0.3))
        deck += pairs(r, n_R + I.DECK_EXTRA_ROWS) * n_TD
    return hold, max(0, deck)


def reach(hull, n_B, n_R, xs_cranes):
    """The largest distance, in plan, from the nearest crane (on the centreline at xs_cranes) to the centre of a deck
    stack or a battery stack: every deck bay (cargo and over the machinery space) and the battery bays. Returns m."""
    from math import hypot
    L = hull["L"]
    worst = 0.0
    bays = [(bay_x(k, n_B, L), I.bay, n_R + I.DECK_EXTRA_ROWS, I.deck_pitch) for k in range(n_B)]
    bays += [(x, I.bay, n_R + I.DECK_EXTRA_ROWS, I.deck_pitch) for x in mr_deck_x(L)]
    bays += [(batt_x(n_B, L) + I.BATT_BAY_H * k, I.BATT_BAY_H, n_R, I.b_c + I.g_BF) for k in range(nbb_now())]
    for x0, length, n_max, pitch in bays:
        r = min(rows_on_deck(hull, x0 + 0.3), rows_on_deck(hull, x0 + length - 0.3))
        n = pairs(r, n_max)
        if n == 0:
            continue
        ys = [(c - (n - 1) / 2) * pitch for c in range(n)]
        xm = x0 + length / 2
        worst = max(worst, max(min(hypot(xm - xc, y) for xc in xs_cranes) for y in ys))
    return worst


def battery_slots(hull, n_bb, n_B=None, n_R=None, n_T=None):
    """Battery slots of the open-top hold amidships: rows by the hull at each tier (as the cargo hold), n_T tiers
    from the tank top, then the hold's rows in BATT_DECK_TIERS tiers above the deck, in cell guides."""
    L, D = hull["L"], hull["D"]
    n_R = I.N_ROWS + I.add_row if n_R is None else n_R
    n_T = I.N_TIERS + I.add_tier if n_T is None else n_T
    x0 = batt_x(n_B, L)
    out = 0
    for k in range(n_bb):
        xs = [x0 + I.BATT_BAY_H * k + 0.3 + (I.BATT_BAY_H - 0.6) * q / 4 for q in range(5)]
        for t in range(n_T):
            z0 = I.h_DB + t * (I.h_c + I.gap)
            out += pairs(rows_in_hold(hull, xs, z0, min(z0 + I.h_c, D)), n_R)
        out += n_R * I.BATT_DECK_TIERS             # above the deck: the hold's rows, in cell guides
    return out


if __name__ == "__main__":          # python stage2.py : Stage 2 alone, on the Stage 1 ship and the assumed C_B, T0
    from make_hull import make_hull
    import stage1
    s1 = stage1.run(verbose=False)
    hull = make_hull(I.C_B_assumed, I.LCB, s1["L"], s1["B"], s1["T0"], s1["D"], warn=False)
    hold, deck = count(hull, s1["n_B"], s1["n_R"], s1["n_T"], s1["n_TD"])
    print(f"STAGE 2  hold {hold} (target {s1['N_H']}), deck {deck} (target {s1['N_D']}), total {hold + deck}; "
          f"battery slots {battery_slots(hull, stage1.n_bb(I.N_BAT), s1['n_B'])} for {I.N_BAT}")
