"""main.py : the hold-capacity project, assembled, with STAGE 4 (stability). Run this file:   python main.py

T. Santos, L. Batista · Ship and Ocean Systems Design 2026 · project skeleton for all groups (Baseline A defaults)

PROJECT TREE (all files in ONE folder)
    hold_capacity/
        main.py            <- this file: the control loop that assembles the stages (run it)
        inputs.py          <- EVERY input, by stage: the only file you change for your ship
        stage1.py          STAGE 1  main dimensions from the number of containers     run(), length(n_B)
        stage2.py          STAGE 2  count the containers in the real hull              count(hull, n_B, n_R, n_T, n_TD)
        stage3.py          STAGE 3  close the ship by draught                          close(n_B, L, B, D)
        stage4.py          STAGE 4  stability: GM at departure and arrival, ballast    check(ship, hull)
        freeboard.py       the freeboard of the closed ship (ICLL, type B)             freeboard(L, B, D, T, C_B)
        deadweight.py      DWT      cargo + fuel + stores (Baseline A gives no DWT)    deadweight(P)
        make_hull.py       HULL     a KCS-like hull at C_B, LCB, L, B, T, D            make_hull(...), hull_y(...)
        KCS_offsets.csv    the parent hull read by make_hull.py
        README.txt         how to make this folder by hand, and how to run it

    stage1.py, stage2.py, stage3.py, deadweight.py and make_hull.py are the files of the Stages 1-3 skeleton,
    unchanged. New: stage4.py, freeboard.py, the STAGE 4 block at the end of inputs.py, and this main.py.

THE CONTROL LOOP, for 10 shares in the hold (S_H_MIN, S_H_MAX, N_SHARES in inputs.py)
    FOR EVERY SHARE s_H
        STAGES 1-3   close_share(): Stage 1, then rounds of HULL -> STAGE 2 -> DWT -> STAGE 3 until NOT MOVED
                     (exactly the loop of the Stages 1-3 skeleton)
        STAGE 4      GM at departure and arrival. Short of GM_MIN? the tank pairs of water ballast that give it
        BALLAST      BALLAST_MODE "add_to_dwt": the ballast is deadweight. Close the ship AGAIN (Stages 2-3 rounds)
                     with DWT = cargo + fuel + stores + ballast: new draught, displacement, C_B, power, light ship,
                     hull and tanks; check again; repeat until the ballast moves less than TOL_BALLAST
                     BALLAST_MODE "keep_draught": no new closing; the same weight of containers stays ashore
        FREEBOARD    at the draught the ship ends with
        STATUS       STABLE (no ballast) | BALLASTED (ballast settled, freeboard OK) |
                     REJECTED: "tanks" (all tank pairs are not enough), "freeboard" (too deep), "hull" (cannot close);
                     a REJECTED share is reported WITHOUT ballast, with the two ways out: containers ashore
                     (keep_draught) or more rows (Stage 1, Munro-Smith)
    THE TABLES   Stages 1-3 as before (the ships without ballast); then Stage 4 and the least power among the
                 ACCEPTED ships.

CHECK (the defaults, Baseline A; about 20 s)
    Stages 1-3 as before: the least power is at s_H = 0.300 (11,414 kW), but that ship has GM -2.91 m.
    Stage 4: 0.300 and 0.322 REJECTED (tanks); 0.344 to 0.411 BALLASTED (2,421 to 5,007 t); 0.433 and 0.456 STABLE
    (10 rows, GM 2.36 and 2.50 m, 12,121 kW); 0.478 and 0.500 BALLASTED (785 and 449 t).
    LEAST POWER, ACCEPTED: s_H = 0.500, 11,989 kW, ballast 449 t.   LEAST POWER, NO BALLAST: s_H = 0.433, 12,121 kW.
"""
import inputs as I
import stage1
import stage2
import stage3
import stage4
from deadweight import deadweight
from stage1 import length
from make_hull import make_hull
from freeboard import freeboard

LINE = "=" * 118
def say(text):                                      # the round-by-round lines: printed only if SHOW_ROUNDS is True
    if I.SHOW_ROUNDS:
        print(text)


# ==== STAGES 1-3: the loop of the skeleton, with an optional ballast in the deadweight ===============================
def close_share(s_H, ballast=0.0):
    """Stage 1, then the rounds HULL -> STAGE 2 -> DWT -> STAGE 3 until NOT MOVED, for one share, with `ballast` t of
    water ballast added to the deadweight (0 the first time). Returns (ship, hull, status)."""
    I.s_H = s_H                                     # Stage 1 reads I.s_H
    s1 = stage1.run(verbose=I.SHOW_ROUNDS)
    n_B, B, D = s1["n_B"], s1["B"], s1["D"]
    n_R, n_T, n_TD = s1["n_R"], s1["n_T"], s1["n_TD"]
    C_B_hull, T_hull = I.C_B_assumed, s1["T0"]      # round 1: the assumed C_B and the first draught
    P_dwt = I.P_START                               # round 1: the fuel of the deadweight at an assumed power
    status = f"MAX_ROUNDS ({I.MAX_ROUNDS}) reached without NOT MOVED"
    try:
        for rnd in range(1, I.MAX_ROUNDS + 1):
            say(f"ROUND {rnd}: hull made at C_B {C_B_hull:.4f}, T {T_hull:.3f} m, LCB {I.LCB:+.1f} %"
                + (f", ballast {ballast:.0f} t in the deadweight" if ballast else ""))
            # ---- HULL + STAGE 2: count; two bays more while the hold is short
            for attempt in range(10):
                L = length(n_B)
                hull = make_hull(C_B_hull, I.LCB, L, B, T_hull, D, warn=False)
                hold, deck = stage2.count(hull, n_B, n_R, n_T, n_TD)
                say(f"STAGE 2  {n_B} bays, L {L:.1f} m: hold {hold} (target {s1['N_H']}), deck {deck} (target {s1['N_D']})")
                if hold >= s1["N_H"]:
                    break
                n_B += 2
                say(f"         the hold is short: two bays more ({n_B}), the hull is made again at the new length")
            # ---- DEADWEIGHT: from the brief, the fuel at the power of the round before; + the ballast of Stage 4
            dw = deadweight(P_dwt, verbose=I.SHOW_ROUNDS)
            I.DWT = dw["DWT"] + ballast             # Stage 3 reads I.DWT
            # ---- STAGE 3: close by draught
            s3 = stage3.close(n_B, L, B, D, verbose=I.SHOW_ROUNDS)
            dwt_new = deadweight(s3["P"])["DWT"] + ballast
            P_dwt = s3["P"]
            # ---- CHECK: is the hull the hull of the closed ship?
            if (abs(s3["C_B"] - C_B_hull) > I.TOL_CB or abs(s3["T"] - T_hull) > I.TOL_T
                    or abs(dwt_new - I.DWT) > I.TOL_DWT):
                say(f"MOVED: C_B {C_B_hull:.4f} -> {s3['C_B']:.4f}, T {T_hull:.3f} -> {s3['T']:.3f} m, "
                    f"deadweight {I.DWT:.0f} -> {dwt_new:.0f} t. The next round makes the hull at the closed values.")
                C_B_hull, T_hull = s3["C_B"], s3["T"]
            else:
                status = "NOT MOVED" if s3["converged"] else "Stage 3 NOT CONVERGED"
                break
    except ValueError as e:                         # make_hull cannot make this hull
        status = f"DROPPED: {e}"
    if status != "NOT MOVED":
        return None, None, status
    dw = deadweight(s3["P"])
    hull = make_hull(s3["C_B"], I.LCB, L, B, s3["T"], D, warn=False)   # the hull of the closed ship: KM and tanks
    ship = dict(s_H=s_H, n_B=n_B, n_R=n_R, n_T=n_T, n_TD=n_TD, N_H=s1["N_H"], N_D=s1["N_D"], hold=hold, deck=deck,
                L=L, B=B, D=D, rounds=rnd, ballast=ballast, DWT=dw["DWT"] + ballast,
                out=[k for k, (v, lo, hi) in s1["ratios"].items() if not lo <= v <= hi],
                **{k: s3[k] for k in ("T", "C_B", "Delta", "LWT", "P", "steel", "deckhouse", "outfit", "machinery",
                                      "reserve")},
                **{k: dw[k] for k in ("cargo", "lng", "gas_oil", "stores")})
    return ship, hull, status


# ==== STAGE 4: stability, the ballast loop back to Stage 3, the freeboard ===========================================
def design(s_H, verbose=False):
    """Stages 1-3 for one share, then Stage 4. Returns dict(ship0, ship, s4, first, status, why, fb, fall) or None."""
    ship0, hull0, st = close_share(s_H)
    if ship0 is None:
        print(f"  {st}: do not use this share.")
        return None
    first = s4 = stage4.check(ship0, hull0, verbose)
    ship, hull, why = ship0, hull0, ""
    if first["ok"]:
        status = "STABLE"
    elif not first["fits"]:
        status, why = "REJECTED", "tanks"
    elif I.BALLAST_MODE == "keep_draught":
        status = "KEEP_DRAUGHT"
    else:                                           # add_to_dwt: the ballast goes into the deadweight, close again
        status, why = "REJECTED", "hull"            # unless the loop settles
        for k in range(1, I.MAX_BALLAST_ROUNDS + 1):
            w = s4["ballast"]
            if verbose:
                print(f"STAGE 4 -> STAGE 3  round {k}: {w:.0f} t of ballast in the deadweight, close the ship again")
            shipk, hullk, st = close_share(s_H, w)
            if shipk is None:
                break                               # REJECTED (hull)
            ship, hull = shipk, hullk
            s4 = stage4.check(ship, hull, verbose)
            if not s4["fits"]:
                why = "tanks"
                break
            if abs(s4["ballast"] - w) < I.TOL_BALLAST:
                status, why = "BALLASTED", ""
                break
    fb = None
    if status != "REJECTED":                        # the freeboard, at the draught the ship ends with
        fb = freeboard(ship["L"], ship["B"], ship["D"], ship["T"], ship["C_B"])
        if verbose:
            print(f"FREEBOARD  T {ship['T']:.2f} m, deepest allowed {fb['T_max']:.2f} m; bow height {fb['bow']:.0f} / "
                  f"{fb['F_b']:.0f} mm: " + ("OK" if fb["ok"] else "NOT ENOUGH"))
        if not fb["ok"]:
            status, why = "REJECTED", "freeboard"
    fall = None
    if status in ("REJECTED", "KEEP_DRAUGHT"):     # no ballast in the deadweight: the ship of round 0, ways out
        if status == "REJECTED":
            ship, hull, s4 = ship0, hull0, first
        fall = stage4.keep_draught(ship0, hull0, first)
        fall["rows_more"] = stage4.rows_for(ship0, first["dB_share"])
        if verbose and status == "REJECTED":
            print(f"REJECTED ({why}): the share stays as the ship without ballast. Ways out: "
                  + (f"{fall['boxes_off']} containers ashore and {fall['n_keep']} tank pair(s)" if fall["n_keep"] is not None
                     else "containers ashore: impossible") + f"; or {fall['rows_more']} row(s) more (Stage 1)")
    return dict(ship0=ship0, hull0=hull0, ship=ship, s4=s4, first=first, status=status, why=why, fb=fb, fall=fall)


if __name__ == "__main__":
    SHARES = [round(I.S_H_MIN + (I.S_H_MAX - I.S_H_MIN) * k / (I.N_SHARES - 1), 3) for k in range(I.N_SHARES)]
    res = []
    for s_H in SHARES:
        print(LINE)
        print(f"SHARE IN THE HOLD s_H = {s_H:.3f}")
        r = design(s_H, verbose=I.SHOW_ROUNDS)
        if r is None:
            res.append(dict(s_H=s_H, r=None))
            continue
        s, f = r["ship0"], r["first"]
        print(f"  STAGES 1-3: {s['rounds']} rounds, NOT MOVED: {s['n_B']} bays, {s['n_R']} rows x {s['n_T']} tiers + "
              f"{s['n_TD']} on deck; L {s['L']:.1f}, B {s['B']:.2f}, D {s['D']:.2f}, T {s['T']:.2f} m, C_B {s['C_B']:.3f}; "
              f"{s['Delta']:.0f} t, {s['P']:.0f} kW")
        warn = len(r["hull0"]["warnings"])
        if s["out"] or warn:
            print(f"  check: Stage 1 ratios out of range {s['out'] if s['out'] else 'none'}; hull warnings {warn}")
        gm0 = min(f["dep0"]["GM"], f["arr0"]["GM"])
        t = r["ship"]
        print(f"  STAGE 4: GM without ballast {gm0:.2f} m -> {r['status']}" + (f" ({r['why']})" if r["why"] else "")
              + (f": ballast {t['ballast']:.0f} t, T {t['T']:.2f} m, {t['P']:.0f} kW, GM "
                 f"{min(r['s4']['dep']['GM'], r['s4']['arr']['GM']):.2f} m" if r["status"] == "BALLASTED" else ""))
        res.append(dict(s_H=s_H, r=r, gm0=gm0, warn=warn + len(s["out"])))

    # ==== TABLE 1: Stages 1-3, the ships without ballast (as the Stages 1-3 skeleton) ===============================
    print(LINE)
    print("STAGES 1-3: THE SHARES COMPARED (design objective of Baseline A: minimum propulsion power)")
    print("  s_H   bays rows tiers deck  hold  deck      L      B      D      T    C_B   displ.   light    DWT   power  rnd warn")
    for q in res:
        if q["r"] is None:
            print(f"  {q['s_H']:.3f}  dropped")
            continue
        s = q["r"]["ship0"]
        print(f"  {q['s_H']:.3f} {s['n_B']:4d} {s['n_R']:4d} {s['n_T']:5d} {s['n_TD']:4d} {s['hold']:5d} {s['deck']:5d} "
              f"{s['L']:6.1f} {s['B']:6.2f} {s['D']:6.2f} {s['T']:6.2f} {s['C_B']:6.3f} {s['Delta']:8.0f} {s['LWT']:7.0f} "
              f"{s['DWT']:6.0f} {s['P']:7.0f} {s['rounds']:4d} {q['warn']:4d}")

    best = min((q for q in res if q["r"]), key=lambda q: q["r"]["ship0"]["P"], default=None)
    if best:
        print(f"LEAST POWER (Stages 1-3): s_H = {best['s_H']:.3f}, {best['r']['ship0']['P']:.0f} kW: is it stable? See Stage 4.")

    # ==== TABLE 2: Stage 4 ==========================================================================================
    print(LINE)
    print(f"STAGE 4: STABILITY (GM_MIN {I.GM_MIN:.2f} m, ballast mode {I.BALLAST_MODE})")
    print("  s_H   rows    B      D  GM0[m]  ballast      T  T_max   power  GM[m]  status")
    ok = []
    for q in res:
        r = q["r"]
        if r is None:
            continue
        s, s4 = r["ship"], r["s4"]
        gm = min(s4["dep"]["GM"], s4["arr"]["GM"]) if r["status"] != "REJECTED" else q["gm0"]
        if r["status"] == "KEEP_DRAUGHT" and r["fall"]["n_keep"] is not None:
            gm = min(r["fall"]["dep_keep"]["GM"], r["fall"]["arr_keep"]["GM"])
        tmax = f"{r['fb']['T_max']:6.2f}" if r["fb"] else "     -"
        print(f"  {q['s_H']:.3f} {s['n_R']:4d} {s['B']:6.2f} {s['D']:6.2f} {q['gm0']:7.2f} {s['ballast']:8.0f} "
              f"{s['T']:6.2f} {tmax} {s['P']:7.0f} {gm:6.2f}  {r['status']}" + (f" ({r['why']})" if r["why"] else ""))
        if r["status"] == "KEEP_DRAUGHT":
            fa = r["fall"]
            print(f"        -> {fa['boxes_off']} TEU ashore, {fa['ballast_keep']:.0f} t of ballast in their place")
        if r["status"] == "REJECTED":
            fa = r["fall"]
            print(f"        -> ways out: " + (f"{fa['boxes_off']} TEU ashore" if fa["n_keep"] is not None else "containers ashore impossible")
                  + f"; or Stage 1 with {fa['rows_more']} row(s) more")
        if r["status"] in ("STABLE", "BALLASTED", "KEEP_DRAUGHT"):
            ok.append(q)
    if ok:
        b = min(ok, key=lambda q: q["r"]["ship"]["P"])
        print(f"LEAST POWER, ACCEPTED: s_H = {b['s_H']:.3f}, {b['r']['ship']['P']:.0f} kW, {b['r']['status']}, "
              f"ballast {b['r']['ship']['ballast']:.0f} t, T {b['r']['ship']['T']:.2f} m")
        nb = [q for q in ok if q["r"]["status"] == "STABLE"]
        if nb:
            b = min(nb, key=lambda q: q["r"]["ship"]["P"])
            print(f"LEAST POWER, NO BALLAST: s_H = {b['s_H']:.3f}, {b['r']['ship']['P']:.0f} kW")
    else:
        print("No share is accepted: change the beam (rows) or the tiers on deck (Stage 1).")
