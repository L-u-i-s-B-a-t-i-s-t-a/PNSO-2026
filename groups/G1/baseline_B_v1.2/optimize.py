"""optimize.py : the choice of Baseline B (STU-D6.1): the least battery that completes both loops in one week

    python optimize.py        the sweep, the constraints, the choice, the trade-offs, the sensitivity (a few minutes)
    from optimize import sweep, choose
    rows = sweep()            # every candidate of the grid, closed and judged: a list of dictionaries
    best = choose(rows)       # the Baseline B candidate

The method: a full sweep of the discrete grid, a feasibility filter, a ranking (as Baseline A).
    GRID         x = {s_H, add_row, add_tier, h_CO, V_OP, batt_aft, mr_bays}: OPT_SHARES x COMBOS x H_CO_RANGE
                 x V_OP_RANGE x BATT_AFT_RANGE (cargo bays aft of the battery stack) x MR_BAYS_RANGE (deck bays over
                 the machinery space): 192 candidates with the ranges of inputs.py
    CLOSE        main.design(x), then main.evaluate(r): the ship, its economics and its compliance
    CONSTRAINTS  each with its margin (feasible when every margin >= 0):
                   stability and freeboard   Stage 4 accepts it (STABLE, BALLASTED); margin (GM - GM_MIN) / GM_MIN
                   capacity                  hold + deck >= N_TEU (the brief)
                   the week                  both loops and the transit, with the port hours and BUFFER, in 168 h
                   crane lift                heel <= HEEL_MAX, or the anti-heeling water <= ANTI_HEEL_T
                   walkway                   h_CO + t_cover - WING_GIRDER >= WALK_H: headroom on the side deck
                   crane reach               every deck and battery stack within the jib of a crane (stage2.reach)
                 information only: the Holtrop-Mennen range (HM_RANGE)
    CHOICE       the least battery containers (the scope, D6: "minimum battery capacity that completes both loops in
                 one week"), ties to the least RFR
    TRADE-OFFS   the least battery at each V_OP (feasible or not: what the week costs); Pareto battery against RFR
    SENSITIVITY  +/- TORNADO on each of TORNADO_INPUTS, the chosen x closed again: batteries, RFR
Nothing here changes a stage: it only calls design(x) and evaluate(r) and reads what they return.
"""
import time
import inputs as I
from main import design, evaluate, accepted
import stage4


# ==== THE SWEEP ======================================================================================================
def grid():
    return [dict(s_H=s, add_row=ar, add_tier=at, h_CO=h, V_OP=v, batt_aft=b, mr_bays=n)
            for v in I.V_OP_RANGE for h in I.H_CO_RANGE for ar, at in I.COMBOS for s in I.OPT_SHARES
            for b in I.BATT_AFT_RANGE for n in I.MR_BAYS_RANGE]


def judge(r, ev):
    """The constraints of one closed candidate, each as a margin (>= 0 is met). Returns (margins, failed)."""
    ship, s4 = r["ship"], r["s4"]
    if r["status"] in ("STABLE", "BALLASTED"):
        m = {"stability": (min(s4["dep"]["GM"], s4["arr"]["GM"]) - I.GM_MIN) / I.GM_MIN}
    else:
        m = {"stability": -1.0}
    if ev is None:
        return m, ["stability"]
    wk, p = ev["econ"]["wk"], ship["prop"]
    m["capacity"] = (ship["hold"] + ship["deck"]) / I.N_TEU - 1
    m["week"] = (wk["week"] - wk["Tv"] - I.BUFFER) / wk["week"]
    jib = min(c[2] for c in I.CRANE_LIST)
    m["crane reach"] = (jib - I.REACH_MARGIN - ship["reach"]) / jib                 # every stack within a crane's jib
    hco = r["x"].get("h_CO", I.h_CO)
    m["walkway"] = (hco + I.t_cover - I.WING_GIRDER - I.WALK_H) / I.WALK_H        # headroom under the outer columns
    m["crane lift"] = min((I.ANTI_HEEL_T - x["anti"]) / I.ANTI_HEEL_T if x["heel"] > I.HEEL_MAX
                          else (I.HEEL_MAX - x["heel"]) / I.HEEL_MAX for x in s4["lifts"]) \
        if s4["lift_ok"] else -1.0
    hm = {"Fn": p["Fn"], "C_P": p["CP"], "L/B": ship["L"] / ship["B"], "B/T": ship["B"] / ship["T"]}
    info = {k: min(v - lo, hi - v) / (hi - lo) for k, v in hm.items() for lo, hi in [I.HM_RANGE[k]]}
    return dict(m, HM_info=min(info.values())), [k for k, v in m.items() if v < 0]


def row(x, r, ev):
    out = dict(x=x, status="NOT CLOSED" if r is None else r["status"])
    if r is None:
        out.update(margins={}, failed=["closing"], feasible=False)
        return out
    margins, failed = judge(r, ev)
    out.update(margins=margins, failed=failed, feasible=not failed, ship=r["ship"], N_BAT=r["ship"]["N_BAT"],
               MWh=r["ship"]["el"]["E_need"])
    if ev is not None:
        e = ev["econ"]
        out.update(P=r["ship"]["P"], P_op=r["ship"]["P_op"], RFR=e["fin"]["RFR"], RFR_ship=e["fin"]["RFR_ship"],
                   price=e["bc"]["price"], GT=e["ton"]["GT"], TEU=r["ship"]["hold"] + r["ship"]["deck"],
                   Tv=e["wk"]["Tv"], kwh=ev["comp"]["epm"]["kWh_TEU_nm"], r=r, ev=ev,
                   trim=stage4.trim(r["ship"], r["hull"], r["s4"]["dep"])["trim"])
    return out


def sweep(verbose=True):
    rows, t0 = [], time.time()
    xs = grid()
    for k, x in enumerate(xs, start=1):
        r = design(x)
        ev = evaluate(r) if accepted(r) else None
        rows.append(row(x, r, ev))
        if verbose and k % 50 == 0:
            print(f"  {k} of {len(xs)} candidates closed ({time.time() - t0:.0f} s)")
    return rows


# ==== THE CHOICE ====================================================================================================
def choose(rows):
    """The least battery containers among the feasible, ties to the least RFR."""
    feasible = [q for q in rows if q["feasible"]]
    if not feasible:
        return None
    return min(feasible, key=lambda q: (q["N_BAT"], q["RFR"]))


def pareto(rows, f, g):
    front = [q for q in rows if not any(f(o) <= f(q) and g(o) <= g(q) and (f(o) < f(q) or g(o) < g(q)) for o in rows)]
    seen, out = set(), []
    for q in sorted(front, key=f):
        key = (round(f(q), 6), round(g(q), 6))
        if key not in seen:
            seen.add(key)
            out.append(q)
    return out


def by_speed(rows):
    """For each V_OP: the least battery among the ships that pass every constraint but the week, and whether the
    week is kept at that speed."""
    out = []
    for v in I.V_OP_RANGE:
        ok = [q for q in rows if q["x"]["V_OP"] == v and q.get("RFR") is not None
              and all(k == "week" for k in q["failed"])]
        q = min(ok, key=lambda q: (q["N_BAT"], q["RFR"])) if ok else None
        out.append((v, q))
    return out


# ==== THE SENSITIVITY ===============================================================================================
def tornado(x):
    """Each input of TORNADO_INPUTS at -TORNADO and +TORNADO, the chosen x closed and judged again. Returns
    [(input, base value, (N_BAT, RFR, week margin) at -, at +)]."""
    def run():
        I.operating_speed()
        r = design(x)
        if not accepted(r):
            return None
        ev = evaluate(r)
        wk = ev["econ"]["wk"]
        return r["ship"]["N_BAT"], ev["econ"]["fin"]["RFR"], (wk["week"] - wk["Tv"] - I.BUFFER) / wk["week"]
    out = []
    for name in I.TORNADO_INPUTS:
        base = getattr(I, name)
        ends = []
        step = I.TORNADO_STEP.get(name, I.TORNADO)
        for s in (-1, 1):
            setattr(I, name, base * (1 + s * step))
            if name == "ROUTE_FACTOR":
                I.DIST = [I.nm(a, b) for a, b in I.LEGS]
                I.LOOP_NM, I.TRANSIT_NM, I.ROUND_NM = [sum(I.DIST[0:4]), sum(I.DIST[5:9])], I.DIST[4], sum(I.DIST)
            try:
                ends.append(run())
            finally:
                setattr(I, name, base)
                if name == "ROUTE_FACTOR":
                    I.DIST = [I.nm(a, b) for a, b in I.LEGS]
                    I.LOOP_NM, I.TRANSIT_NM, I.ROUND_NM = [sum(I.DIST[0:4]), sum(I.DIST[5:9])], I.DIST[4], sum(I.DIST)
        out.append((name, base, ends[0], ends[1]))
    I.operating_speed()
    return out


# ==== THE REPORT ====================================================================================================
def name(x):
    return (f"{x['add_row']}{x['add_tier']} {x['s_H']:.2f} h{x['h_CO']:.1f} {x['V_OP']:.2f}kn "
            f"a{x.get('batt_aft')} m{x.get('mr_bays')}")


def report(rows, best, speeds, torn):
    M = 1e6
    print("D6. THE CHOICE OF BASELINE B: the least battery that completes both loops in one week")
    print(f"GRID {len(rows)} candidates: shares {I.OPT_SHARES} x {len(I.COMBOS)} versions x coaming "
          f"{I.H_CO_RANGE} m x V_OP {I.V_OP_RANGE} kn x bays aft of the batteries {I.BATT_AFT_RANGE} x deck bays "
          f"over the machinery space {I.MR_BAYS_RANGE}; service speed {I.V:.1f} kn")
    names = ["closing", "stability", "capacity", "week", "crane lift", "walkway", "crane reach"]
    print("FAILED, by constraint (a candidate can fail several): " + ", ".join(
        f"{k} {sum(1 for q in rows if k in q['failed'])}" for k in names))
    feas = [q for q in rows if q["feasible"]]
    print(f"FEASIBLE {len(feas)} of {len(rows)}")
    print("  x (r t s_H h_CO V_OP)      batt   MWh     L      B      D      T   P[kW] P_op  week[h]  price M   RFR"
          "  kWh/TEU-nm  trim m")
    for q in sorted(feas, key=lambda q: (q["N_BAT"], q["RFR"]))[:15]:
        s = q["ship"]
        print(f"  {name(q['x']):26s} {q['N_BAT']:4d} {q['MWh']:5.1f} {s['L']:6.1f} {s['B']:6.2f} {s['D']:6.2f} "
              f"{s['T']:6.2f} {q['P']:6.0f} {q['P_op']:5.0f} {q['Tv']:7.1f} {q['price'] / M:8.2f} {q['RFR']:5.0f} "
              f"{q['kwh']:10.3f}  {q['trim']:+6.2f}")
    if len(feas) > 15:
        print(f"  ... {len(feas) - 15} more, more batteries")
    print("THE BATTERY THE WEEK COSTS: the least battery at each operating speed (every constraint met but the week)")
    print("  V_OP   batt   MWh   week h  kept   RFR   x")
    for v, q in speeds:
        print(f"  {v:4.1f}  " + (f"{q['N_BAT']:5d} {q['MWh']:5.1f} {q['Tv'] + I.BUFFER:8.1f}  "
                                 f"{'yes' if 'week' not in q['failed'] else 'NO ':4s} {q['RFR']:5.0f}   {name(q['x'])}"
                                 if q else " none"))
    if best is None:
        print("NO FEASIBLE CANDIDATE: relax a constraint or widen the grid.")
        return
    s = best["ship"]
    print(f"BASELINE B: x = {best['x']}: {best['N_BAT']} battery containers ({best['MWh']:.1f} MWh usable, "
          f"{best['N_BAT'] * I.E_BAT:.1f} MWh nominal), L {s['L']:.1f} m, B {s['B']:.2f} m, D {s['D']:.2f} m, "
          f"T {s['T']:.2f} m, RFR {best['RFR']:.0f} EUR/TEU, price {best['price'] / M:.2f} M EUR; binding margins: "
          + ", ".join(f"{k} {v:+.1%}" for k, v in sorted(
              ((k, v) for k, v in best["margins"].items() if k != "HM_info"), key=lambda kv: kv[1])[:3])
          + f"; Holtrop-Mennen range {best['margins']['HM_info']:+.1%} (information)")
    front = pareto(feas, lambda q: q["N_BAT"], lambda q: q["RFR"])
    print(f"PARETO, batteries against RFR: {len(front)} ships: " + "; ".join(
        f"{name(q['x'])} ({q['N_BAT']}, {q['RFR']:.0f})" for q in front[:8]))
    b = (best["N_BAT"], best["RFR"])
    print(f"SENSITIVITY of Baseline B, each input -/+{I.TORNADO:.0%} (the ship closed again): batteries {b[0]}, "
          f"RFR {b[1]:.0f}")
    print("  input              base      batt -  batt +    RFR -    RFR +   week -   week +")
    for nm_, base, lo, hi in sorted(torn, key=lambda t: -max(abs((t[2] or (b[0], b[1], 0))[1] - b[1]),
                                                           abs((t[3] or (b[0], b[1], 0))[1] - b[1]))):
        def cell(v, k, fmt):
            return fmt.format(v[k]) if v else "rejected"
        print(f"  {nm_:15s} {base:10.4g}   {cell(lo, 0, '{:5d}'):>6s}  {cell(hi, 0, '{:5d}'):>6s}  "
              f"{cell(lo, 1, '{:7.0f}'):>7s}  {cell(hi, 1, '{:7.0f}'):>7s}  {cell(lo, 2, '{:+6.1%}'):>7s}  "
              f"{cell(hi, 2, '{:+6.1%}'):>7s}")


if __name__ == "__main__":
    t0 = time.time()
    rows = sweep()
    best = choose(rows)
    torn = tornado(best["x"]) if best else []
    report(rows, best, by_speed(rows), torn)
    print(f"({time.time() - t0:.0f} s)")
