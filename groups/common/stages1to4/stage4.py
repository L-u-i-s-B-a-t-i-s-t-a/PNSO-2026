"""stage4.py : STAGE 4, the stability check: GM at departure and arrival, and water ballast if GM is short.

T. Santos, L. Batista · Ship and Ocean Systems Design 2026 · project skeleton, Baseline A defaults

    import stage4
    s4 = stage4.check(ship, hull)    # ship: the closed ship of Stage 3 (main.py builds it); hull: make_hull at its T, C_B

WHAT IT DOES (Papanikolaou 2026, sections 2.15.2 and 2.18; the stability presentation)
    1. KM    from the hull of make_hull.py (its own KB + BM); the approximate formulas only as a check
    2. KG    sum of W z / sum of W: light ship by groups (shares of D_S), containers tier by tier (bottom up, the
             centre at VCG_BOX of the container height), LNG, gas oil and stores at their tank heights
    3. GM  = KM - KG - free surface, in two loading conditions, which DECIDE:
             DEPARTURE  full load: all the containers, all the fuel and stores, tanks full (no free surface)
             ARRIVAL    full load: ARRIVAL share of the fuel and stores left, one slack gas-oil tank each side
       and, for completeness, two BALLAST conditions, INFORMATION ONLY (they never reject a ship):   # ADDED (update 2)
             BALLAST DEPARTURE / ARRIVAL   no containers, all the ballast tank pairs full; checked GM >= GM0_IS
    4. CHECK GM >= GM_MIN in both. If short: fill the BALLAST TANK PAIRS one at a time, in their order (make_tanks:
             lowest first, from the middle of the ship outwards), always full, until GM >= GM_MIN in both
    5. WAYS OUT when ballast cannot do it: containers off the top (keep_draught), or a wider ship (rows_for)
The loop that puts the ballast in the deadweight and closes the ship again with Stage 3 is in main.py.

Every input is in inputs.py (block "STAGE 4"). The KG shares, tank heights and free surface are ASSUMED (preliminary
design): replace them by your own. The large-angle criteria of the IS Code need the hull above the waterline: later.
"""
from math import ceil, sqrt
import inputs as I
from stage1 import L_AP, L_ER
from stage2 import rows_in_hold, rows_on_deck, tiers_visible
from make_hull import hull_y, hydrostatics          # hydrostatics: ADDED (update 2), for the ballast conditions


# ==== 1. KM =========================================================================================================
def km_formula(B, T, C_B, C_M, C_WP):
    """The approximate formulas: Schneekluth KB and Normand BM (Papanikolaou 2.18.1, 2.18.2). Returns KB, BM."""
    KB = T * (0.9 - 0.3 * C_M - 0.1 * C_B)
    BM = (0.096 + 0.89 * C_WP ** 2) * B ** 2 / (12 * T * C_B)
    return KB, BM


def km_at(hull, T_new):
    """KM at a draught near the hull's: the hull's KM, scaled as the approximate formulas change from T to T_new."""
    h = hull["h"]
    kb0, bm0 = km_formula(hull["B"], hull["T"], h["CB"], h["CM"], h["CWP"])
    kb1, bm1 = km_formula(hull["B"], T_new, h["CB"], h["CM"], h["CWP"])
    return h["KM"] * (kb1 + bm1) / (kb0 + bm0)


# ==== 2. KG: the light ship and the containers =======================================================================
def light_ship_kg(ship):
    """Light-ship groups as (name, W, z): steel, outfit, machinery at shares of D_S (Table 2.19); the deckhouse at half
    its height above the deck; the reserve KG_RES times the KG of the groups. Returns the list and D_S."""
    L, B, D = ship["L"], ship["B"], ship["D"]
    bridge = 0.22 * L + 0.28 * D ** 1.56 - 0.02 * L ** 0.806 * D ** 1.1     # bridge deck height (Stage 1, eq. 15)
    h_dh = bridge - D                                                       # deckhouse height
    DS = D + I.dh_l * h_dh * B / (L * B)                                    # D_S = D + volume of deckhouse / (L B)
    items = [("steel", ship["steel"], I.KG_ST * DS), ("outfit", ship["outfit"], I.KG_OT * DS),
             ("machinery", ship["machinery"], I.KG_M * DS), ("deckhouse", ship["deckhouse"], D + h_dh / 2)]
    kg = sum(w * z for _, w, z in items) / sum(w for _, w, _ in items)
    items.append(("reserve", ship["reserve"], I.KG_RES * kg))
    return items, DS


def tiers(hull, n_B, n_R, n_T, n_TD):
    """The container slots, tier by tier, counted in the real hull as in Stage 2.
    Returns hold, deck: lists of (slots, z), z = height of the centre of the containers of that tier."""
    L, D = hull["L"], hull["D"]
    x0 = L_AP(L) + L_ER(L)                              # aft end of the cargo space
    hold = []
    for t in range(n_T):
        z_base = I.h_DB + t * (I.h_c + I.gap)
        n = 0
        for k in range(0, n_B, 2):                      # one hold = 2 bays
            xa, xf = x0 + I.bay * k + 0.3, x0 + I.bay * (k + 2) - 0.3
            xs = [xa + (xf - xa) * q / 4 for q in range(5)]
            r = min(rows_in_hold(hull, xs, z_base, min(z_base + I.h_c, D)), n_R)
            r = max(0, n_R - 2 * ceil((n_R - r) / 2))   # rows are lost in pairs (symmetry)
            n += 2 * r                                   # 2 bays
        hold.append((n, z_base + I.VCG_BOX * I.h_c))
    z_hatch = D + I.h_CO + I.t_cover                    # the deck containers stand on the hatch covers
    deck = []
    for j in range(n_TD):
        n = 0
        for k in range(n_B + I.n_l):
            xb = x0 + I.bay * (k - I.n_l)
            r = min(rows_on_deck(hull, xb + 0.3), rows_on_deck(hull, xb + I.bay - 0.3))
            top = n_TD if k < I.n_l else min(n_TD, tiers_visible(hull, xb + I.bay))   # the sight line limits the tiers
            if j < top:
                n += r
        deck.append((n, z_hatch + j * (I.h_c + I.gap) + I.VCG_BOX * I.h_c))
    return hold, deck


def fill(tier_list, n_boxes):
    """Put n_boxes containers in the tiers, from the bottom up. Returns (boxes placed, their mean z)."""
    left, placed, mz = n_boxes, 0, 0.0
    for slots, z in tier_list:
        n = min(slots, left)
        placed, mz, left = placed + n, mz + n * z, left - n
    return placed, (mz / placed if placed else 0.0)


# ==== 3. ONE LOADING CONDITION ======================================================================================
def condition(ship, hull, hold_t, deck_t, ballast=(), share=1.0, boxes_off=0):
    """GM of one loading condition.
        ballast    full ballast tanks, as tank dictionaries (make_tanks)
        share      share of the fuel and stores on board (1.0 departure, ARRIVAL at arrival)
        boxes_off  containers left ashore, taken from the top of the deck first (keep_draught)
    Returns dict(rows, Delta, T, KM, KG, FS, GM, boxes)."""
    D, B = ship["D"], ship["B"]
    rows, DS = light_ship_kg(ship)
    n_D = max(0, ship["N_D"] - boxes_off)               # deck containers first ...
    n_H = max(0, ship["N_H"] - max(0, boxes_off - ship["N_D"]))   # ... then the hold
    extra = max(0, n_D - sum(s for s, _ in deck_t))     # deck containers with no slot on deck go to the hold
    pH, zH = fill(hold_t, n_H + extra)
    pD, zD = fill(deck_t, n_D)
    rows = rows + [("containers in the hold", pH * I.t_per_TEU, zH), ("containers on deck", pD * I.t_per_TEU, zD),
                   ("LNG", ship["lng"] * share, I.KG_LNG * D),
                   ("gas oil (double bottom)", ship["gas_oil"] * share, I.h_DB / 2),
                   ("stores", ship["stores"] * share, I.KG_STORES * D)]
    rows += [("ballast " + t["name"], t["mass"], t["z"]) for t in ballast]     # full tanks: no free surface
    Delta = sum(w for _, w, _ in rows)
    KG = sum(w * z for _, w, z in rows) / Delta
    # draught of this condition: parallel sinkage from the closed draught (small differences only: fuel used, tanks
    # being tried). The new draught WITH the ballast comes from Stage 3: main.py closes the ship again.
    T = ship["T"] + (Delta - ship["Delta"]) / (1.030 * hull["h"]["CWP"] * ship["L"] * B)
    KM = km_at(hull, T)
    b = B / 2 - I.w_DH                                  # breadth of one slack gas-oil tank (double bottom, each side)
    FS = 2 * I.RHO_GO * I.FS_L * b ** 3 / 12 / Delta if share < 1.0 else 0.0  # sum of rho i_T / Delta, i_T = l b^3/12
    return dict(rows=rows, Delta=Delta, T=T, KM=KM, KG=KG, FS=FS, GM=KM - KG - FS, boxes=pH + pD)


def both(ship, hull, hold_t, deck_t, ballast=(), boxes_off=0):
    """Departure and arrival, with the same ballast."""
    return (condition(ship, hull, hold_t, deck_t, ballast, 1.0, boxes_off),
            condition(ship, hull, hold_t, deck_t, ballast, I.ARRIVAL, boxes_off))


# ==== 3b. THE BALLAST CONDITIONS (information only) =================================================== ADDED (update 2)
def at_draught(hull, Delta):
    """Draught and KM of the hull for a displacement far from its own (the ship in ballast is much lighter):
    1.030 x volume (as in Stage 3), waterline by waterline of make_hull, between two waterlines by interpolation."""
    x, y, z, L, B = hull["x"], hull["y"], hull["z"], hull["L"], hull["B"]
    prev = None
    for T in z[z > 0.5]:
        h = hydrostatics(x, y, z, L, B, T)
        if 1.030 * h["V"] >= Delta:
            if prev is None:
                return T, h["KM"]
            f = (Delta - 1.030 * prev[1]["V"]) / (1.030 * (h["V"] - prev[1]["V"]))
            return prev[0] + f * (T - prev[0]), prev[1]["KM"] + f * (h["KM"] - prev[1]["KM"])
        prev = (T, h)
    return float("nan"), float("nan")


def in_ballast(ship, hull, hold_t, deck_t, tanks):
    """The two BALLAST conditions: no containers, all the tank pairs full, the fuel and stores at departure and arrival.
    The ship is far lighter than loaded, so its draught and KM come from the hull itself (at_draught)."""
    out = []
    for share in (1.0, I.ARRIVAL):
        c = condition(ship, hull, hold_t, deck_t, tanks, share, boxes_off=ship["N_H"] + ship["N_D"])
        T, KM = at_draught(hull, c["Delta"])
        out.append(dict(c, T=T, KM=KM, GM=KM - c["KG"] - c["FS"], ok=KM - c["KG"] - c["FS"] >= I.GM0_IS))
    return out


# ==== 4. THE BALLAST TANKS ==========================================================================================
def make_tanks(ship, hull):
    """The ballast tank pairs (port + starboard), made from the hull. Under and beside each hold (2 bays):
        DB    double bottom   breadth: the hull's half-breadth          height: 0 to h_DB
        LOW   double hull     breadth: w_DH (less where the hull is)    height: h_DB to half-way up to D
        HIGH  double hull     breadth: w_DH (less where the hull is)    height: half-way up to D
    breadth = the mean at 5 stations along the hold and 3 heights in the tank;
    mass = 2 sides x length x breadth x height x TANK_NET x RHO_BW;  z = mid-height of the tank.
    Returned in FILLING ORDER: all DB, then all LOW, then all HIGH; at each level from the middle hold outwards."""
    D = hull["D"]
    x0 = L_AP(hull["L"]) + L_ER(hull["L"])
    n_hold = ship["n_B"] // 2
    z_mid = (I.h_DB + D) / 2
    levels = {"DB": (0.0, I.h_DB), "LOW": (I.h_DB, z_mid), "HIGH": (z_mid, D)}
    x_mid = x0 + I.bay * ship["n_B"] / 2
    holds = sorted(range(n_hold), key=lambda k: abs(x0 + I.bay * (2 * k + 1) - x_mid))   # middle hold first
    tanks = []
    for kind, (z0, z1) in levels.items():
        for k in holds:
            xa, xf = x0 + I.bay * 2 * k, x0 + I.bay * 2 * (k + 1)
            pts = [(xa + (xf - xa) * i / 4, z0 + (z1 - z0) * j / 2) for i in range(5) for j in range(3)]
            if kind == "DB":
                b = sum(hull_y(hull, x, z) for x, z in pts) / 15
            else:
                b = sum(min(I.w_DH, hull_y(hull, x, z)) for x, z in pts) / 15
            tanks.append(dict(name=f"{kind} {n_hold - k}", mass=2 * (xf - xa) * b * (z1 - z0) * I.TANK_NET * I.RHO_BW,
                              z=(z0 + z1) / 2, b=b))   # holds numbered from forward, as on a real ship
    return tanks


# ==== 5. THE CHECK ==================================================================================================
def check(ship, hull, verbose=True):
    """Stage 4 for one closed ship. Fills the tank pairs one at a time until GM >= GM_MIN at departure and arrival.
    Returns dict(dep0, arr0 = no ballast; dep, arr = with the ballast found; tanks; n_tanks = pairs needed (None if
    all of them are not enough); ballast [t]; ok = no ballast needed; fits = the tanks can do it; dB_share; ...)."""
    hold_t, deck_t = tiers(hull, ship["n_B"], ship["n_R"], ship["n_T"], ship["n_TD"])
    tanks = make_tanks(ship, hull)
    dep0, arr0 = both(ship, hull, hold_t, deck_t)
    n_need, dep, arr = None, dep0, arr0
    for n in range(len(tanks) + 1):                    # THE TANK ALGORITHM
        d, a = both(ship, hull, hold_t, deck_t, tanks[:n])
        if min(d["GM"], a["GM"]) >= I.GM_MIN:
            n_need, dep, arr = n, d, a
            break
    h = hull["h"]
    KB_f, BM_f = km_formula(ship["B"], ship["T"], h["CB"], h["CM"], h["CWP"])
    worst = min(dep0, arr0, key=lambda c: c["GM"])
    s4 = dict(dep0=dep0, arr0=arr0, dep=dep, arr=arr, tanks=tanks, n_tanks=n_need, hold_t=hold_t, deck_t=deck_t,
              ballast=sum(t["mass"] for t in tanks[:n_need]) if n_need is not None else float("inf"),
              ballast_in=ship.get("ballast", 0.0), ok=n_need == 0, fits=n_need is not None,
              KM_hull=h["KM"], KB_f=KB_f, BM_f=BM_f, dB_share=beam_for(worst["GM"], worst["KG"], KB_f),
              unplaced=max(0, ship["N_H"] + ship["N_D"] - dep0["boxes"]))
    s4["bal_dep"], s4["bal_arr"] = in_ballast(ship, hull, hold_t, deck_t, tanks)        # ADDED (update 2): information
    if verbose:
        report(ship, hull, s4)
    return s4


def roll_period(ship, T, GM):
    """IS Code 2008 approximation (Papanikolaou eq. 2.40): T_roll = 2 C B / sqrt(GM)."""
    if GM <= 0:
        return float("nan")
    C = 0.373 + 0.023 * ship["B"] / T - 0.043 * (1.02 * ship["L"]) / 100
    return 2 * C * ship["B"] / sqrt(GM)


# ==== 6. THE WAYS OUT =================================================================================================
def beam_for(GM, KG, KB):
    """Munro-Smith (Papanikolaou 2.18.6), T and D kept: 100 dB/B = 100 dGM/GM x 1 / (2 (1 + BG/GM)).
    Returns dB/B for GM to reach GM_MIN (a small positive GM is used when GM <= 0)."""
    gm = GM if GM > 0 else 0.05
    return (I.GM_MIN - GM) / gm / (2 * (1 + (KG - KB) / gm))


def rows_for(ship, dB_share):
    """Rows to add for dB/B: one row adds b_c + g_BF of beam (back to Stage 1)."""
    return 0 if dB_share <= 0 else max(1, ceil(dB_share * ship["B"] / (I.b_c + I.g_BF)))


def keep_draught(ship, hull, s4):
    """The ship keeps its draught: for each tank pair filled, the same weight of containers stays ashore (from the top
    of the deck). If all the pairs are full and GM is still short, more containers stay ashore.
    Returns dict(n_keep, ballast_keep, boxes_off, dep_keep, arr_keep); n_keep None: impossible."""
    tanks, hold_t, deck_t = s4["tanks"], s4["hold_t"], s4["deck_t"]
    total = ship["N_H"] + ship["N_D"]
    tries = [(n, ceil(sum(t["mass"] for t in tanks[:n]) / I.t_per_TEU)) for n in range(len(tanks) + 1)]
    tries += [(len(tanks), off) for off in range(tries[-1][1], total + 1, 5)]
    for n, off in tries:
        d, a = both(ship, hull, hold_t, deck_t, tanks[:n], off)
        if min(d["GM"], a["GM"]) >= I.GM_MIN:
            return dict(n_keep=n, ballast_keep=sum(t["mass"] for t in tanks[:n]), boxes_off=off, dep_keep=d, arr_keep=a)
    return dict(n_keep=None, ballast_keep=0.0, boxes_off=total, dep_keep=None, arr_keep=None)


# ==== 7. THE REPORT ===================================================================================================
def report(ship, hull, s4):
    dep, arr, tk = s4["dep0"], s4["arr0"], s4["tanks"]
    print(f"STAGE 4  T {ship['T']:.2f} m: KM {s4['KM_hull']:.2f} m from the hull "
          f"(approximate formulas: KB {s4['KB_f']:.2f} + BM {s4['BM_f']:.2f} = {s4['KB_f'] + s4['BM_f']:.2f} m)")
    print(f"         {'condition':<10} {'Delta':>8} {'T':>6} {'KM':>6} {'KG':>6} {'FS':>5} {'GM':>6}  roll period"
          + (f"   (ballast in the deadweight: {s4['ballast_in']:.0f} t)" if s4["ballast_in"] else "   (no ballast)"))
    for name, c in (("departure", dep), ("arrival", arr)):
        print(f"         {name:<10} {c['Delta']:8.0f} {c['T']:6.2f} {c['KM']:6.2f} {c['KG']:6.2f} {c['FS']:5.2f} "
              f"{c['GM']:6.2f}  " + (f"{roll_period(ship, c['T'], c['GM']):5.1f} s" if c["GM"] > 0 else "  -  (GM < 0)"))
    print("         weights at departure: " + ";  ".join(f"{n} {w:.0f} t at {z:.2f} m" for n, w, z in dep["rows"] if w))
    print("         ballast tanks, in filling order: " + ";  ".join(f"{t['name']} {t['mass']:.0f} t" for t in tk))
    if s4["unplaced"]:
        print(f"         {s4['unplaced']} containers have no slot: left ashore in this check")
    for name, c in (("ballast departure", s4["bal_dep"]), ("ballast arrival", s4["bal_arr"])):     # ADDED (update 2)
        print(f"         {name:<18} {c['Delta']:8.0f} t  T {c['T']:5.2f}  KM {c['KM']:5.2f}  KG {c['KG']:5.2f}  "
              f"FS {c['FS']:4.2f}  GM {c['GM']:5.2f} m  " + ("OK" if c["ok"] else f"below {I.GM0_IS:.2f} m")
              + "   (no containers, all tanks full: information only)")
    gm = min(dep["GM"], arr["GM"])
    if s4["ok"]:
        print(f"         GM >= {I.GM_MIN:.2f} m in both conditions: STABLE, no ballast")
        if gm > I.GM_HIGH:
            print(f"         note: GM above {I.GM_HIGH:.2f} m: a stiff ship (short roll period)")
    elif not s4["fits"]:
        print(f"         GM {gm:.2f} m: all {len(tk)} tank pairs full are not enough -> back to Stage 1: "
              f"B about {100 * s4['dB_share']:+.0f} % (Munro-Smith)")
    else:
        n = s4["n_tanks"]
        print(f"         GM {gm:.2f} m < {I.GM_MIN:.2f} m: fill {n} tank pair(s) ({', '.join(t['name'] for t in tk[:n])})"
              f" = {s4['ballast']:.0f} t -> GM {s4['dep']['GM']:.2f} / {s4['arr']['GM']:.2f} m (departure / arrival)")
        print(f"         or without ballast: B about {100 * s4['dB_share']:+.0f} % (Munro-Smith) -> back to Stage 1")


if __name__ == "__main__":          # python stage4.py : the share s_H of inputs.py, Stages 1 to 3, then Stage 4
    from main import design
    design(I.s_H, verbose=True)
