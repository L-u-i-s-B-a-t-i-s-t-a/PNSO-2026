"""main.py : the Baseline B program, assembled, with STAGE 4 (stability). Run this file:   python main.py

T. Santos, L. Batista · Ship and Ocean Systems Design 2026 · Baseline B (Azores Feeder), built on the Baseline A
program: the same files, the same loop, the same design(x); what changes is the ship.

PROJECT TREE (all files in ONE folder; README.txt says in which order to read them)
    main.py            <- this file: the control loop that assembles the stages (run it)
    inputs.py          <- EVERY input, by stage: the only file you change for your ship
    stage1.py          STAGE 1  main dimensions from the number of containers      run(), length(n_B)
    stage2.py          STAGE 2  count the containers and the battery slots         count(...), battery_slots(...)
    stage3.py          STAGE 3  close the ship by draught                          close(n_B, L, B, D, ...)
    stage4.py          STAGE 4  stability: GM, ballast, the crane lift             check(ship, hull)
    freeboard.py       the freeboard of the closed ship (ICLL, type B)             freeboard(L, B, D, T, C_B)
    deadweight.py      DWT      cargo + batteries + MGO + stores                   deadweight(dims)
    battery.py         the electric load, the battery set, the gensets             energy(P_op, P_tr, P_inst, L, T)
    power.py           POWER    Holtrop-Mennen, two azimuth units                  service(...), curve(...)
    make_hull.py       HULL     a KCS-like hull at C_B, LCB, L, B, T, D            make_hull(...), hull_y(...)
    economics.py       tonnage, the week, building cost, electricity, RFR, NPV     run(ship)
    compliance.py      EEDI/CII (why not), energy per TEU-mile, ECA, ports         run(r, econ)
    optimize.py        the least battery that completes both loops in a week (D6) sweep(), choose(rows)
    review.py          the D-items that review Baseline B without changing it      run(r, ev)
    report.py          Baseline B written once: results/ and baseline_B.json       (run it)
    baseline.py        how a specialization reads Baseline B                       load(), variant(...)

ONE CANDIDATE = ONE x
    x = {"s_H": 0.25, "add_row": 1, "add_tier": 1, "V_OP": 8.5, "h_CO": 2.0, "batt_aft": 4, "mr_bays": 1}: the design
    variables of one candidate (batt_aft: cargo bays aft of the battery stack; mr_bays: deck bays over the machinery
    space). design(x) closes that ship (Stages 1-4, freeboard) and returns it.

THE CONTROL LOOP: 20 candidate ships at V_OP_SET (Rev. 1: 7 kn)
    FOR EVERY VERSION (add_row, add_tier) in COMBOS: 4 or 5 rows, 2 or 3 tiers in the hold
    FOR EVERY SHARE s_H, N_SHARES of them from S_H_MIN to S_H_MAX
        design(x)
        STAGES 1-3   close_share(): Stage 1, then rounds of DWT (batteries, MGO) -> HULL -> STAGE 2 -> STAGE 3 until
                     NOT MOVED. The batteries come from the power at V_OP, so they are inside the rounds, and their
                     bays set the battery block amidships: when the battery bays change, the ship is made again at
                     its new length
        STAGE 4      GM at departure and arrival; water ballast if short (as Baseline A); the heel while a crane lifts
        FREEBOARD    at the draught the ship ends with
    THE TABLES   Stages 1-3, Stage 4, the economics, the compliance; the ship with the LEAST BATTERY, then the
                 least power among the accepted ships.
"""
import inputs as I
import stage1
import stage2
import stage3
import stage4
import battery
from deadweight import deadweight
from stage1 import length, n_bb
from make_hull import make_hull
from freeboard import freeboard
import power
from power import form
import economics
import compliance

LINE = "=" * 118


def say(text):
    if I.SHOW_ROUNDS:
        print(text)


# ==== STAGES 1-3 =====================================================================================================
def close_share(s_H, ballast=0.0):
    """Stage 1, then the rounds DWT -> HULL -> STAGE 2 -> STAGE 3 until NOT MOVED, for one share, with `ballast` t of
    water ballast in the deadweight. Returns (ship, hull, status)."""
    I.s_H = s_H
    I.N_BAT, I.N_BB = I.N_BAT_START, None
    s1 = stage1.run(verbose=I.SHOW_ROUNDS)
    n_B, B, D = s1["n_B"], s1["B"], s1["D"]
    n_R, n_T, n_TD = s1["n_R"], s1["n_T"], s1["n_TD"]
    C_B_hull, T_hull = I.C_B_assumed, s1["T0"]
    dims = None                                     # round 1: the first student program's powers
    status = f"MAX_ROUNDS ({I.MAX_ROUNDS}) reached without NOT MOVED"
    try:
        for rnd in range(1, I.MAX_ROUNDS + 1):
            say(f"ROUND {rnd}: hull made at C_B {C_B_hull:.4f}, T {T_hull:.3f} m, LCB {I.LCB:+.1f} %"
                + (f", ballast {ballast:.0f} t in the deadweight" if ballast else ""))
            # ---- DEADWEIGHT: the batteries and the MGO at the powers of the round before
            dw = deadweight(dims, verbose=I.SHOW_ROUNDS)
            I.N_BAT = dw["N_BAT"]
            I.N_BB = n_bb(I.N_BAT)
            # ---- HULL + STAGE 2: count; two bays more while the ship cannot carry N_TEU in its hold and on at most
            # N_TD_MAX deck tiers (Baseline B: the hold may take less than N_H, the deck takes the rest); a battery bay
            # more while the stern cannot take the set
            for attempt in range(12):
                L = length(n_B)
                hull = make_hull(C_B_hull, I.LCB, L, B, T_hull, D, warn=False)
                hold, _ = stage2.count(hull, n_B, n_R, n_T, 0)
                for n_TD in range(1, I.N_TD_MAX + 1):         # the fewest deck tiers that carry the rest
                    deck = stage2.count(hull, n_B, n_R, 0, n_TD)[1]
                    if hold + deck >= I.N_TEU:
                        break
                slots = stage2.battery_slots(hull, I.N_BB, n_B, n_R, n_T)
                say(f"STAGE 2  {n_B} bays, L {L:.1f} m: hold {hold} (target {s1['N_H']}), deck {deck} (target "
                    f"{s1['N_D']}), total {hold + deck}; battery slots {slots} for {I.N_BAT} ({I.N_BB} bays)")
                if slots < I.N_BAT:
                    I.N_BB += 1
                    say("         the stern cannot take the set: one battery bay more, the ship is made again")
                    continue
                if hold + deck >= I.N_TEU:                     # the ship carries N_TEU (the hold first)
                    break
                n_B += 2
                say(f"         the cargo is short: two bays more ({n_B}), the hull is made again at the new length")
            I.DWT = dw["DWT"] + ballast
            plant = dict(slots=slots, gen_kw=dw["el"]["n_dg"] * dw["el"]["gen_kw"], bt_kw=dw["el"]["bt_kw"])
            # ---- STAGE 3: close by draught
            s3 = stage3.close(n_B, L, B, D, verbose=I.SHOW_ROUNDS, form=form(hull), plant=plant)
            dims = (s3["P_op"], s3["P_tr"], s3["P_inst"], L, s3["T"])
            dw_new = deadweight(dims)
            # ---- CHECK: is the hull the hull of the closed ship, and the battery the battery of its power?
            if (abs(s3["C_B"] - C_B_hull) > I.TOL_CB or abs(s3["T"] - T_hull) > I.TOL_T
                    or abs(dw_new["DWT"] + ballast - I.DWT) > I.TOL_DWT or dw_new["N_BAT"] != I.N_BAT):
                say(f"MOVED: C_B {C_B_hull:.4f} -> {s3['C_B']:.4f}, T {T_hull:.3f} -> {s3['T']:.3f} m, "
                    f"deadweight {I.DWT:.0f} -> {dw_new['DWT'] + ballast:.0f} t, batteries {I.N_BAT} -> "
                    f"{dw_new['N_BAT']}. The next round makes the hull at the closed values.")
                C_B_hull, T_hull = s3["C_B"], s3["T"]
            else:
                status = "NOT MOVED" if s3["converged"] else "Stage 3 NOT CONVERGED"
                break
    except ValueError as e:                         # make_hull cannot make this hull
        status = f"DROPPED: {e}"
    if status != "NOT MOVED":
        return None, None, status
    dw = deadweight(dims)
    hull = make_hull(s3["C_B"], I.LCB, L, B, s3["T"], D, warn=False)   # the hull of the closed ship
    ship = dict(s_H=s_H, n_B=n_B, n_R=n_R, n_T=n_T, n_TD=n_TD, N_H=s1["N_H"], N_D=s1["N_D"], hold=hold, deck=deck,
                L=L, B=B, D=D, rounds=rnd, ballast=ballast, DWT=dw["DWT"] + ballast,
                out=[k for k, (v, lo, hi) in s1["ratios"].items() if not lo <= v <= hi],
                **{k: s3[k] for k in ("T", "C_B", "Delta", "LWT", "P", "steel", "deckhouse", "outfit", "machinery",
                                      "battery", "cranes", "tank", "reserve", "P_adm", "prop", "P_op", "P_tr",
                                      "P_inst")},
                **{k: dw[k] for k in ("cargo", "batteries", "N_BAT", "mgo", "gas_oil", "stores")})
    ship.update(el=dw["el"], LCB=I.LCB, V_OP=I.V_OP, n_bb=I.N_BB, batt_slots=slots, stores_items=dw["items"],
                L_aft=stage1.L_AP(L) + stage1.L_ER(L), L_fwd=stage1.L_FP(L),
                x_batt=stage1.batt_x(n_B, L), x_crane1=stage1.crane_xs(n_B, L)[0], x_crane2=stage1.crane_xs(n_B, L)[-1],
                x_cranes=stage1.crane_xs(n_B, L), reach=stage2.reach(hull, n_B, n_R, stage1.crane_xs(n_B, L)),
                n_TB=n_T + I.BATT_DECK_TIERS,
                mach_fwd=I.K_GEN * plant["gen_kw"] + I.K_BT * plant["bt_kw"],
                tank_z=0.0, tank_bays=0, tank_m3=0.0, teu_lost=0)
    return ship, hull, status


# ==== STAGE 4 ========================================================================================================
def design(x, verbose=False):
    """Closes the candidate x: Stages 1-3, then Stage 4, the ballast loop and the freeboard.
    x: s_H (required), add_row, add_tier, V_OP, h_CO, LCB (optional: the values of inputs.py when left out).
    Returns dict(x, ship0, hull0, ship, s4, first, status, why, fb, fall, hull), or None if Stages 1-3 cannot close."""
    saved = {k: getattr(I, k) for k in ("add_row", "add_tier", "LCB", "V_OP", "h_CO", "N_BAT", "N_BB",
                                        "BATT_AFT_BAYS", "N_MR_DECK_BAYS")}
    for k in ("add_row", "add_tier", "LCB", "V_OP", "h_CO"):
        setattr(I, k, x.get(k, saved[k]))
    I.BATT_AFT_BAYS = x.get("batt_aft", saved["BATT_AFT_BAYS"])          # cargo bays aft of the battery stack
    I.N_MR_DECK_BAYS = x.get("mr_bays", saved["N_MR_DECK_BAYS"])         # deck bays over the machinery space
    try:
        r = _design(x["s_H"], verbose)
    finally:
        for k, v in saved.items():
            setattr(I, k, v)
    if r is not None:
        r["x"] = dict(x)
    return r


def _design(s_H, verbose=False):
    ship0, hull0, st = close_share(s_H)
    if ship0 is None:
        if verbose:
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
    else:
        status, why = "REJECTED", "hull"
        for k in range(1, I.MAX_BALLAST_ROUNDS + 1):
            w = s4["ballast"]
            if verbose:
                print(f"STAGE 4 -> STAGE 3  round {k}: {w:.0f} t of ballast in the deadweight, close the ship again")
            shipk, hullk, st = close_share(s_H, w)
            if shipk is None:
                break
            ship, hull = shipk, hullk
            s4 = stage4.check(ship, hull, verbose)
            if not s4["fits"]:
                why = "tanks"
                break
            if abs(s4["ballast"] - w) < I.TOL_BALLAST:
                status, why = "BALLASTED", ""
                break
    fb = None
    if status != "REJECTED":
        fb = freeboard(ship["L"], ship["B"], ship["D"], ship["T"], ship["C_B"])
        if verbose:
            print(f"FREEBOARD  T {ship['T']:.2f} m, deepest allowed {fb['T_max']:.2f} m; bow height {fb['bow']:.0f} / "
                  f"{fb['F_b']:.0f} mm: " + ("OK" if fb["ok"] else "NOT ENOUGH"))
        if not fb["ok"]:
            status, why = "REJECTED", "freeboard"
            fb["T_fail"], fb["ballast_fail"] = ship["T"], ship["ballast"]
    fall = None
    if status in ("REJECTED", "KEEP_DRAUGHT"):
        if status == "REJECTED":
            ship, hull, s4 = ship0, hull0, first
        fall = stage4.keep_draught(ship0, hull0, first)
        fall["rows_more"] = stage4.rows_for(ship0, first["dB_share"])
    return dict(ship0=ship0, hull0=hull0, ship=ship, s4=s4, first=first, status=status, why=why, fb=fb, fall=fall,
                hull=hull)


def shares():
    """The N_SHARES shares in the hold, evenly spaced from S_H_MIN to S_H_MAX."""
    return [round(I.S_H_MIN + (I.S_H_MAX - I.S_H_MIN) * k / (I.N_SHARES - 1), 3) for k in range(I.N_SHARES)]


# ==== EVALUATE ========================================================================================================
class use:
    """with use(r): ...   the inputs module set as the closed candidate r was made (its x, its battery and battery
    bays), so that the files that read inputs.py after design(x) (economics, review, report, the specializations)
    see the same ship; put back on leaving. use(r, keep=True) leaves them set (a specialization's session)."""
    KEYS = ("add_row", "add_tier", "LCB", "V_OP", "h_CO", "N_BAT", "N_BB", "BATT_AFT_BAYS", "N_MR_DECK_BAYS")

    def __init__(self, r, keep=False):
        self.r, self.keep = r, keep

    def __enter__(self):
        self.saved = {k: getattr(I, k) for k in self.KEYS}
        x, s = self.r.get("x", {}), self.r["ship"]
        for k in ("add_row", "add_tier", "LCB", "V_OP", "h_CO"):
            setattr(I, k, x.get(k, getattr(I, k)))
        I.BATT_AFT_BAYS = x.get("batt_aft", I.BATT_AFT_BAYS)
        I.N_MR_DECK_BAYS = x.get("mr_bays", I.N_MR_DECK_BAYS)
        I.V_OP, I.N_BAT, I.N_BB = s["V_OP"], s["N_BAT"], s["n_bb"]
        I.h_DB = I.h_db(s["B"])
        return self.r

    def __exit__(self, *exc):
        if not self.keep:
            for k, v in self.saved.items():
                setattr(I, k, v)
        return False


def evaluate(r):
    """Judges the closed candidate r = design(x) at its own V_OP: economics and compliance. Returns dict(econ, comp)."""
    with use(r):
        econ = economics.run(r["ship"], compliance.summer_draught(r))
        comp = compliance.run(r, econ)
    return dict(econ=econ, comp=comp)


def accepted(r):
    return r is not None and r["status"] in ("STABLE", "BALLASTED", "KEEP_DRAUGHT")


if __name__ == "__main__":
    SHARES = shares()
    res, seen = [], {}
    print(f"OPERATING SPEED {I.V_OP:.2f} kn (Rev. 1); the week needs {I.V_WEEK:.2f} kn with the port hours of "
          f"inputs.py ({sum(I.T_PORT):.1f} h in port, {I.ROUND_NM:.0f} nm a week)")
    for add_row, add_tier in I.COMBOS:
        print(LINE)
        print(f"VERSION add_row {add_row}, add_tier {add_tier}: {I.N_ROWS + add_row} rows x "
              f"{I.N_TIERS + add_tier} tiers in the hold, {len(SHARES)} shares")
        for s_H in SHARES:
            x = dict(s_H=s_H, add_row=add_row, add_tier=add_tier)
            r = design(x, verbose=I.SHOW_ROUNDS)
            q = dict(s_H=s_H, ar=add_row, at=add_tier, r=r, same="")
            if r is None:
                print(f"  s_H {s_H:.3f}: dropped (Stages 1-3 do not close)")
                res.append(q)
                continue
            s, f = r["ship0"], r["first"]
            q["gm0"] = min(f["dep0"]["GM"], f["arr0"]["GM"])
            key = (s["n_B"], s["n_R"], s["n_T"], s["n_TD"], s["N_BAT"], round(r["ship"]["T"], 2))
            q["same"] = seen.get(key, "")
            seen.setdefault(key, f"{add_row}{add_tier}/{s_H:.3f}")
            t = r["ship"]
            print(f"  s_H {s_H:.3f}: {s['n_B']} bays, {s['n_R']} x {s['n_T']} + {s['n_TD']} on deck, "
                  f"L {s['L']:.1f}, B {s['B']:.2f}, D {s['D']:.2f}, T {s['T']:.2f} m, {s['P']:.0f} kW, "
                  f"{s['N_BAT']} batteries; GM {q['gm0']:.2f} m -> {r['status']}"
                  + (f" ({r['why']})" if r["why"] else "")
                  + (f", ballast {t['ballast']:.0f} t, T {t['T']:.2f} m" if r["status"] == "BALLASTED" else "")
                  + (f"   [same ship as {q['same']}]" if q["same"] else ""))
            res.append(q)

    print(LINE)
    print("STAGES 1-3: THE CANDIDATES COMPARED (Baseline B, design objective: the least battery)")
    print("  r t  s_H   bays rows tiers deck  hold  deck      L      B      D      T    C_B   displ."
          "   light    DWT   power  batt  rnd")
    for q in res:
        head = f"  {q['ar']} {q['at']}  {q['s_H']:.3f}"
        if q["r"] is None:
            print(head + "  dropped (Stages 1-3 do not close)")
            continue
        s = q["r"]["ship0"]
        print(head + f" {s['n_B']:4d} {s['n_R']:4d} {s['n_T']:5d} {s['n_TD']:4d} {s['hold']:5d} {s['deck']:5d} "
              f"{s['L']:6.1f} {s['B']:6.2f} {s['D']:6.2f} {s['T']:6.2f} {s['C_B']:6.3f} {s['Delta']:8.0f} "
              f"{s['LWT']:7.0f} {s['DWT']:6.0f} {s['P']:7.0f} {s['N_BAT']:5d} {s['rounds']:4d}")

    print(LINE)
    print(f"STAGE 4: STABILITY, CRANE LIFT AND FREEBOARD (GM_MIN {I.GM_MIN:.2f} m, heel while lifting "
          f"<= {I.HEEL_MAX:.0f} deg)")
    print("  r t  s_H   rows tiers    B      D  GM0[m]  ballast      T  T_max  GM[m]  heel[deg]  status")
    ok = []
    for q in res:
        r = q["r"]
        if r is None:
            continue
        s, s4 = r["ship"], r["s4"]
        gm = min(s4["dep"]["GM"], s4["arr"]["GM"]) if r["status"] != "REJECTED" else q["gm0"]
        tmax = f"{r['fb']['T_max']:6.2f}" if r["fb"] and r["status"] != "REJECTED" else "     -"
        print(f"  {q['ar']} {q['at']}  {q['s_H']:.3f} {s['n_R']:4d} {s['n_T']:2d}+{s['n_TD']:<2d} "
              f"{s['B']:6.2f} {s['D']:6.2f} {q['gm0']:7.2f} {s['ballast']:8.0f} {s['T']:6.2f} {tmax} {gm:6.2f} "
              f"{s4['heel_max']:9.1f}  {r['status']}" + (f" ({r['why']})" if r["why"] else "")
              + (f"  = {q['same']}" if q["same"] else ""))
        if accepted(r):
            ok.append(q)

    print(LINE)
    n_drop = sum(1 for q in res if q["r"] is None)
    n_rej = sum(1 for q in res if q["r"] and q["r"]["status"] == "REJECTED")
    print(f"CANDIDATES {len(res)}: dropped in Stages 1-3 {n_drop}; rejected in Stage 4 {n_rej}; accepted {len(ok)}")
    if ok:
        for q in ok:
            q["ev"] = evaluate(q["r"])
        print(LINE)
        wk = ok[0]["ev"]["econ"]["wk"]
        print(f"ECONOMICS AND COMPLIANCE OF THE ACCEPTED SHIPS at V_OP {I.V_OP:.2f} kn (week {wk['Tv']:.1f} h of "
              f"{wk['week']:.0f}: " + ("KEPT" if wk["keeps"] else "NOT KEPT") + ")")
        print("  r t  s_H   batt  MWh_set   GT  price[M]  batteries[M/yr]  costs[M/yr]  RFR  kWh/TEU-nm  T_s[m]  "
              "status")
        for q in ok:
            s, e, c = q["r"]["ship"], q["ev"]["econ"], q["ev"]["comp"]
            print(f"  {q['ar']} {q['at']}  {q['s_H']:.3f} {s['N_BAT']:5d} {s['el']['E_need']:8.1f} "
                  f"{e['ton']['GT']:5.0f} {e['bc']['price'] / 1e6:9.2f} {e['voy']['bat_year'] / 1e6:16.2f} "
                  f"{e['annual'] / 1e6:12.2f} {e['fin']['RFR']:4.0f} {c['epm']['kWh_TEU_nm']:11.3f} "
                  f"{c['summer']['T']:7.2f}  {q['r']['status']}" + (f"  = {q['same']}" if q["same"] else ""))
        b = min(ok, key=lambda q: (q["r"]["ship"]["N_BAT"], q["r"]["ship"]["P"]))
        print(LINE)
        print(f"THE LEAST BATTERY, ACCEPTED: version {b['ar']}{b['at']}, s_H = {b['s_H']:.3f}, "
              f"{b['r']['ship']['N_BAT']} battery containers")
        power.report(b["r"]["ship"], b["r"]["hull"])
        battery.report(b["r"]["ship"]["el"])
        stage4.report(b["r"]["ship"], b["r"]["hull"], b["r"]["s4"])
        economics.report(b["r"]["ship"], b["ev"]["econ"])
        compliance.report(b["ev"]["comp"])
    else:
        print("No candidate is accepted: change the beam (rows) or the tiers (Stage 1).")
