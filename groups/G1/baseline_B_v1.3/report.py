"""report.py : Baseline B written once: results/ and the frozen baseline_B.json

T. Santos, L. Batista · Ship and Ocean Systems Design 2026 · Baseline B program

    python report.py          D6 (optimize.py, about 10 min), then Baseline B closed again and written out

WHAT IT WRITES
    results/D1_design_basis.csv     every input of inputs.py, its value, its tag (Given or chosen, Assumed, Rule,
                                    To be checked) and the comment that gives its source
    results/D3_ship_model.csv       dimensions, form coefficients, tonnage, capacities, the battery and the gensets
    results/D3_weights.csv          each weight item with its weight, KG and LCG, at departure and at arrival
    results/D3_power.csv            resistance, propulsive factors, the power chain, speeds; the electric load
    results/D3_speed_power.csv      the speed-power curve, 4 to 14 kn (SP02.1)
    results/D4_voyage.csv           per call and per leg: hours, TEU on board, energy; the week and the year
    results/D4_finance.csv          building cost by group, the battery sets, RFR, NPV curve
    results/D6_candidates.csv       every candidate of the grid with its margins and objectives
    results/D6_by_speed.csv         the least battery at each operating speed;  D6_tornado.csv  the sensitivity
    results/D7_compliance.csv       one row per rule: value, limit, margin, pass
    results/D8_hydrostatics.csv     the hull against the design values (review.py);  D8_capacity.csv the container
                                    slots tier by tier;  D8_offsets.csv the hull offsets (make_hull.export_offsets)
    results/D10_datasheet.csv       one value per line
    results/fig_*.png               battery against speed, Pareto, tornado, GZ, electric load, trim, speed-power
    results/Baseline_B_draft_report.docx   the draft report in Word, by report_doc.py from the files above
    baseline_B.json                 everything computed, frozen, with its SHA-256: baseline.py reads it
Nothing here changes a number: it runs optimize.py, main.design, main.evaluate and review.run and writes what they give.
"""
import csv
import datetime
import hashlib
import json
import os
import re
import sys
import inputs as I
import main
import optimize
import power
import review
import stage4
from make_hull import export_offsets

VERSION = "B1.3"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")
JSON_FILE = os.path.join(HERE, "baseline_B.json")


# ==== HELPERS =========================================================================================================
def plain(v):
    """A value JSON can hold: numpy numbers to float or bool, tuples to lists, dictionaries kept, anything else
    (functions, arrays of the hull) left out as None."""
    if isinstance(v, dict):
        return {str(k): plain(w) for k, w in v.items() if not callable(w)}
    if isinstance(v, (list, tuple)):
        return [plain(w) for w in v]
    if isinstance(v, (bool, int, float, str)) or v is None:
        return v
    if hasattr(v, "item") and getattr(v, "ndim", 1) == 0:          # numpy scalar
        return v.item()
    return None


def write(name, header, rows):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow([round(v, 6) if isinstance(v, float) else v for v in (plain(x) for x in r)])


def checksum(content):
    """SHA-256 of the content written canonically (keys sorted, no spaces): baseline.py computes the same."""
    return hashlib.sha256(json.dumps(content, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


# ==== D1: THE INPUTS =================================================================================================
def design_basis():
    """Every top-level assignment of inputs.py, its value now, a tag from its comment and the comment itself."""
    rows, path = [], os.path.join(HERE, "inputs.py")
    lines = open(path, encoding="utf-8").read().splitlines()
    for k, line in enumerate(lines):
        m = re.match(r"^([A-Za-z_][A-Za-z_0-9]*(?:\s*,\s*[A-Za-z_][A-Za-z_0-9]*)*)\s*=[^=]", line)
        if not m:
            continue
        comment = line.split("#", 1)[1].strip() if "#" in line else ""
        for nxt in lines[k + 1:]:                       # the comment goes on in the indented lines
            if not re.match(r"^\s+#", nxt):             # under it, so that no tag there is missed
                break
            comment += " " + nxt.split("#", 1)[1].strip()
        up = comment.upper()
        tag = ("To be checked" if any(k in up for k in ("PLACEHOLDER", "TO CONFIRM", "TO CHECK", "CHECK MAKER"))
               else "Assumed" if "ASSUMED" in up else "Rule" if "[RULE]" in up else "Given or chosen")
        for name in (n.strip() for n in m.group(1).split(",")):
            value = ("max(B/20 (SOLAS II-1/9), H_DB_MIN), set by Stage 1" if name == "h_DB"
                     else repr(plain(getattr(I, name, None))))
            rows.append((name, value, tag, comment))
    return rows


# ==== THE RESULTS ====================================================================================================
def ship_model(r, ev, rv):
    s, h, t, el = r["ship"], r["hull"]["h"], ev["econ"]["ton"], r["ship"]["el"]
    return [("L_BP", s["L"], "m"), ("B", s["B"], "m"), ("D", s["D"], "m"), ("T", s["T"], "m"),
            ("C_B", h["CB"], "-"), ("C_P", h["CP"], "-"), ("C_M", h["CM"], "-"), ("C_WP", h["CWP"], "-"),
            ("C_VP", h["CVP"], "-"), ("LCB", h["LCB"], "% L"), ("displacement", s["Delta"], "t"),
            ("GT", t["GT"], "-"), ("NT", t["NT"], "-"), ("cargo bays", s["n_B"], "-"),
            ("rows in the hold", s["n_R"], "-"), ("tiers in the hold", s["n_T"], "-"),
            ("tiers on deck", s["n_TD"], "-"), ("TEU in the hold", s["hold"], "TEU"), ("TEU on deck", s["deck"], "TEU"),
            ("TEU capacity", s["hold"] + s["deck"], "TEU"), ("hatch coaming h_CO", I.h_CO, "m"),
            ("aft block (aft peak + machinery space)", s["L_aft"], "m"),
            ("forward block (auxiliary machinery + fore peak)", s["L_fwd"], "m"),
            ("battery bays", s["n_bb"], "-"), ("battery slots", s["batt_slots"], "-"),
            ("battery containers", s["N_BAT"], "-"), ("battery energy, nominal", s["N_BAT"] * I.E_BAT, "MWh"),
            ("battery energy needed, usable", el["E_need"], "MWh"), ("battery mass", s["batteries"], "t"),
            ("gensets", f"{el['n_dg']} x {el['gen_kw']:.0f}", "kWe"), ("MGO on board", s["mgo"], "t")] + [
            (f"tank volume: {k}", v, "m3") for k, v in rv["tanks"].items()]


def weights(r):
    rows = []
    for name, k in (("departure", "dep"), ("arrival", "arr")):
        c = r["s4"][k]
        rows += [(name, n, w, z, x) for n, w, z, x in c["rows"]]
        rows.append((name, "TOTAL", c["Delta"], c["KG"], c["LCG"]))
    return rows


def power_rows(r, ev):
    s, p, el = r["ship"], r["ship"]["prop"], r["ship"]["el"]
    trial, top = power.speeds(s, r["hull"])
    rows = [("service speed V", I.V, "kn"), ("Froude number", p["Fn"], "-"), ("RT", p["RT"], "kN"),
            ("friction x (1+k1)", p["RF_k1"], "kN"), ("wave", p["RW"], "kN"), ("appendages", p["RAPP"], "kN"),
            ("PE", p["PE"], "kW"), ("w (twin screw)", p["w"], "-"), ("t (twin screw)", p["t"], "-"),
            ("eta_H", p["etaH"], "-"), ("eta_R", p["etaR"], "-"), ("eta_0", I.ETA0, "-"), ("eta_D", p["etaD"], "-"),
            ("azimuth units", I.N_AZ, "-"), ("propeller D", p["Dp"], "m"), ("AE/A0", p["AE"], "-"),
            ("PB calm, both units", p["PB"], "kW"), ("service power (sea margin)", s["P"], "kW"),
            ("installed motor power", s["P_inst"], "kW"), ("Admiralty power, check", s["P_adm"], "kW"),
            ("trial speed", trial, "kn"), ("top speed", top, "kn"), ("operating speed V_OP", s["V_OP"], "kn"),
            ("power at V_OP", s["P_op"], "kW"), ("transit speed V_TR (gensets)", I.V_TR, "kn"),
            ("power at V_TR", s["P_tr"], "kW"), ("DC bus at sea, V_OP", el["sea_kw"], "kW"),
            ("genset needed, one runs both motors at V_TR", el["P_gen_need"], "kWe"),
            ("genset rating", el["gen_kw"], "kWe")]
    rows += [(f"electric load: {c}", el["load"][c], "kW") for c in ("sea", "manoeuvring", "port")]
    for c in el["charges"]:
        rows += [(f"battery set, loop {c['loop']} + transit: {k}", v, "MWh") for k, v in c["parts"].items()]
        rows.append((f"battery set, loop {c['loop']} + transit: total", c["MWh"], "MWh"))
    rows += [(f"consumer: {n}", kw, "kW installed") for n, kw, _ in el["rows"]]
    return rows


def voyage(r, ev):
    e = ev["econ"]
    voy, wk, s = e["voy"], e["wk"], r["ship"]
    sea_kw = s["el"]["sea_kw"] / I.ETA_BAT
    rows = []
    for k, (a, b) in enumerate(I.LEGS):
        if k != 4:
            i = I.PORTS.index(a) if k < 4 else I.PORTS.index(a)
            rows.append(("call", a, wk["t_port"][i], "", "", I.PD_CALL[i] + I.TP_CALL[i], ""))
        h = I.SEA_MARGIN * I.DIST[k] / s["V_OP"]
        rows.append(("leg", f"{a} - {b}", h, wk["on_board"][k], sea_kw * h / 1000, 0.0, I.DIST[k]))
    rows.append(("week", "total", voy["Tv"], "", s["el"]["week_MWh"], voy["C_RT"], I.ROUND_NM))
    rows.append(("year", f"{voy['Z']:.1f} weeks", voy["Tv"] * voy["Z"], voy["teu_year"], voy["kwh_year"] / 1000,
                 e["annual"], I.ROUND_NM * voy["Z"]))
    return rows


def finance(ev):
    e = ev["econ"]
    bc, fin, voy = e["bc"], e["fin"], e["voy"]
    rows = [("building cost", n, eq, lab, eq + lab) for n, eq, lab in bc["groups"]]
    rows += [("external item", n, s * rt * (1 - lb), s * rt * lb, s * rt) for n, s, rt, lb in bc["external"]]
    rows += [("price", "without the battery sets", "", "", bc["price"])]
    rows += [("battery sets", f"{I.N_SETS} sets", voy["set_eur"], "", voy["bat_year"])]
    rows += [("result", k, fin[k], "", "") for k in ("RFR", "RFR_ship", "capital_year", "loan", "equity")]
    rows += [("NPV curve", c["k"], c["freight"], c["NPV"], c["IRR"] if c["IRR"] is not None else "")
             for c in fin["curve"]]
    return rows


def compliance_rows(r, ev):
    c, s4, fb = ev["comp"], r["s4"], r["fb"]
    rows = [(x["rule"], "see compliance.py", "", "", "", "does not apply" if not x["applies"] else "APPLIES")
            for x in c["rules"]]
    rows.append(("energy per TEU-nm", "STU-D7.1 (information)", c["epm"]["kWh_TEU_nm"], "", "", ""))
    eca = c["eca"]
    rows += [("ECA NOx Tier III (gensets, mainland trip)", "MEPC.407(84)", "SCR", "Tier III", "", eca["tier3"]),
             ("ECA sulphur 0.10 %", "MEPC.407(84)", I.MGO_S, 0.10, 0.10 - I.MGO_S, eca["sox_ok"])]
    for pt in c["ports"]:
        rows.append((f"port draught {pt['port']}", "port limit: to be found (STU-D1.1)", max(pt["arr"], pt["dep"]),
                     pt["limit"] or "", "", "" if pt["ok"] is None else pt["ok"]))
    for name, k in (("departure", "dep"), ("arrival", "arr")):
        rows.append((f"GM {name}", "GM_MIN (Papanikolaou 2.18.7)", s4[k]["GM"], I.GM_MIN, s4[k]["GM"] - I.GM_MIN,
                     s4[k]["GM"] >= I.GM_MIN))
    for x in s4["lifts"]:
        rows.append((f"crane lift: {x['crane']}, {x['cond']}", "HEEL_MAX or ANTI_HEEL_T (ASSUMED)", x["heel"],
                     I.HEEL_MAX, I.HEEL_MAX - x["heel"], x["ok"]))
    rows.append(("freeboard: draught", "ICLL (freeboard.py)", r["ship"]["T"], fb["T_max"], fb["T_max"] - r["ship"]["T"],
                 fb["ok"]))
    return rows


def capacity(r):
    s4 = r["s4"]
    return ([("hold", k + 1, n, z, x) for k, (n, z, x) in enumerate(s4["hold_t"])]
            + [("deck", k + 1, n, z, x) for k, (n, z, x) in enumerate(s4["deck_t"])]
            + [("battery cells", k + 1, n, z, x) for k, (n, z, x) in enumerate(stage4.battery_tiers(r["ship"], r["hull"]))])


def datasheet(r, ev, best):
    s, e, c = r["ship"], ev["econ"], ev["comp"]
    trial, top = power.speeds(s, r["hull"])
    tr = stage4.trim(s, r["hull"], r["s4"]["dep"])
    return [("design variables x", json.dumps(best["x"]), ""), ("L_BP", s["L"], "m"), ("B", s["B"], "m"),
            ("D", s["D"], "m"), ("T design", s["T"], "m"), ("summer draught", c["summer"]["T"], "m"),
            ("C_B", s["C_B"], "-"), ("LCB", s["LCB"], "% L"), ("displacement", s["Delta"], "t"),
            ("light ship", s["LWT"], "t"), ("deadweight (design)", s["DWT"], "t"),
            ("TEU capacity", s["hold"] + s["deck"], "TEU"), ("GT", e["ton"]["GT"], "-"), ("NT", e["ton"]["NT"], "-"),
            ("installed motor power", s["P_inst"], "kW"), ("service speed", I.V, "kn"), ("trial speed", trial, "kn"),
            ("top speed", top, "kn"), ("operating speed", s["V_OP"], "kn"),
            ("battery containers", s["N_BAT"], "-"), ("battery energy, nominal", s["N_BAT"] * I.E_BAT, "MWh"),
            ("gensets", f"{s['el']['n_dg']} x {s['el']['gen_kw']:.0f}", "kWe"),
            ("electric load sea / manoeuvring / port", " / ".join(f"{s['el']['load'][k]:.0f}" for k in
                                                                 ("sea", "manoeuvring", "port")), "kW"),
            ("GM departure", r["s4"]["dep"]["GM"], "m"), ("trim departure (+ by the stern)", tr["trim"], "m"),
            ("week (sea + port)", e["wk"]["Tv"], "h"), ("price (without the battery sets)", e["bc"]["price"], "EUR"),
            ("battery sets, yearly charge", e["voy"]["bat_year"], "EUR"), ("RFR", e["fin"]["RFR"], "EUR/TEU"),
            ("RFR_ship", e["fin"]["RFR_ship"], "EUR/TEU"),
            ("energy per TEU-nm", c["epm"]["kWh_TEU_nm"], "kWh")]


# ==== THE FIGURES (matplotlib) ==================================================================================
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
C1, C2, C3 = "#257de0", "#f47230", "#00b894"          # categorical slots 1-3 (dataviz reference palette, validated)


def _pyplot():
    """matplotlib, off screen, in the style of every figure of results/."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                         "ytick.color": INK2, "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID,
                         "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False})
    return plt


def figures(rows, best, torn, r, rv, sp, speeds):
    plt = _pyplot()
    feas = [q for q in rows if q["feasible"]]
    front = optimize.pareto(feas, lambda q: q["N_BAT"], lambda q: q["RFR"])
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.scatter([q["N_BAT"] for q in feas], [q["RFR"] for q in feas], s=14, color="#b9b9b9", label="feasible candidates")
    ax.plot([q["N_BAT"] for q in front], [q["RFR"] for q in front], "-o", color=C1, lw=1.5, ms=5, label="Pareto front")
    ax.scatter([best["N_BAT"]], [best["RFR"]], s=60, color=C2, zorder=5, edgecolor="white", linewidth=1.5,
               label="Baseline B")
    ax.annotate("Baseline B", (best["N_BAT"], best["RFR"]), xytext=(8, 8), textcoords="offset points", color=INK)
    ax.set_xlabel("battery containers on board")
    ax.set_ylabel("RFR [EUR per TEU carried]")
    ax.set_title("D6: battery against required freight rate", color=INK, loc="left")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_D6_pareto.png"), dpi=150)
    plt.close(fig)

    pts = [(v, q) for v, q in speeds if q]
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    ok = [(v, q["N_BAT"]) for v, q in pts if "week" not in q["failed"]]
    no = [(v, q["N_BAT"]) for v, q in pts if "week" in q["failed"]]
    ax.plot([v for v, _ in pts], [q["N_BAT"] for _, q in pts], color=C1, lw=1.5)
    if ok:
        ax.scatter(*zip(*ok), s=40, color=C1, zorder=5, edgecolor="white", linewidth=1.5, label="the week is kept")
    if no:
        ax.scatter(*zip(*no), s=40, color="white", zorder=5, edgecolor=C1, linewidth=1.5, label="the week is NOT kept")
    ax.scatter([best["x"]["V_OP"]], [best["N_BAT"]], s=80, color=C2, zorder=6, edgecolor="white", linewidth=1.5,
               label="Baseline B")
    ax.set_xlabel("operating speed V_OP [kn]")
    ax.set_ylabel("battery containers (least, every other constraint met)")
    ax.set_title("D6: the battery the week costs", color=INK, loc="left")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_D6_battery_speed.png"), dpi=150)
    plt.close(fig)

    ok = [t for t in torn if t[2] and t[3]]
    ok.sort(key=lambda t: max(abs(t[2][1] - best["RFR"]), abs(t[3][1] - best["RFR"])))
    fig, ax = plt.subplots(figsize=(6.4, 0.32 * len(ok) + 1.2))
    for k, (nm, _, lo, hi) in enumerate(ok):
        ax.barh(k, lo[1] - best["RFR"], left=best["RFR"], color=C1, height=0.6,
                label="input lower" if k == 0 else None)
        ax.barh(k, hi[1] - best["RFR"], left=best["RFR"], color=C2, height=0.6,
                label="input higher" if k == 0 else None)
    ax.set_yticks(range(len(ok)), [t[0] for t in ok])
    ax.axvline(best["RFR"], color=INK2, lw=0.8)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("RFR [EUR per TEU carried]")
    ax.set_title(f"D6: RFR with each input -/+{I.TORNADO:.0%} (Baseline B {best['RFR']:.0f})", color=INK, loc="left")
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_D6_tornado.png"), dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    for (name, g), col in zip(rv["gz"].items(), (C1, C2)):
        a, v = zip(*g["gz"])
        ax.plot(a, v, color=col, lw=2, label=name)
    ax.set_xlabel("heel [deg]")
    ax.set_ylabel("GZ [m]")
    ax.set_title("D7.2: GZ to 10 deg, wall-sided", color=INK, loc="left")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_D7_gz.png"), dpi=150)
    plt.close(fig)

    el = r["ship"]["el"]
    fig, axs = plt.subplots(1, 3, figsize=(9.6, 3.8), sharey=True)
    names = [n for n, _, _ in el["rows"]]
    for ax, cond in zip(axs, ("sea", "manoeuvring", "port")):
        ax.barh(range(len(names)), [kw * lf[cond] for _, kw, lf in el["rows"]], color=C1, height=0.6)
        ax.set_title(f"{cond}: {el['load'][cond]:,.0f} kW", color=INK, loc="left")
        ax.grid(axis="y", visible=False)
        ax.set_xlabel("kW")
    axs[0].set_yticks(range(len(names)), names)
    axs[0].invert_yaxis()
    fig.suptitle("D3.3: electric load by consumer group", color=INK, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_D3_electric.png"), dpi=150)
    plt.close(fig)

    tr = rv["weights"]["trim"]
    fig, ax = plt.subplots(figsize=(5.6, 3.2))
    ax.bar(range(len(tr)), [t["trim"] for t in tr.values()], color=C1, width=0.6)
    ax.set_xticks(range(len(tr)), [n.replace(" ", "\n", 1) for n in tr])
    ax.axhline(0, color=INK2, lw=0.8)
    ax.grid(axis="x", visible=False)
    ax.set_ylabel("trim [m], + by the stern")
    ax.set_title("D3.2: trim of each loading condition", color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_D3_trim.png"), dpi=150)
    plt.close(fig)
    speed_power_figure(r, sp)


def speed_power_figure(r, sp):
    """the speed-power curve, the MCR and the service rating, the four speeds marked."""
    plt = _pyplot()
    s = r["ship"]
    MCR = s["P_inst"]
    trial, top = power.speeds(s, r["hull"])
    V = [c["V"] for c in sp]
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.plot(V, [c["PB"] for c in sp], color=C1, lw=2, label="$P_B$, calm water (trial)")
    ax.plot(V, [c["P"] for c in sp], color=C2, lw=2, label=f"$P_B$ + {I.SEA_POWER:.0%} sea margin (service)")
    for P, txt in ((MCR, f"installed {MCR:,.0f} kW"), (s["P"], f"{I.ENGINE_LOAD:.0%} of it {s['P']:,.0f} kW")):
        ax.axhline(P, color=INK2, lw=0.8, ls="--")
        ax.annotate(txt, (V[0], P), xytext=(2, 3), textcoords="offset points", color=INK2)
    left, right = ((-8, 6), "right"), ((8, -14), "left")          # label above-left, or below-right of its point
    marks = ((s["V_OP"], s["P_op"], C2, f"operating {s['V_OP']:.1f} kn", left), (I.V_TR, s["P_tr"], C3,
             f"transit {I.V_TR:.0f} kn", right), (I.V, s["P"], C2, f"service {I.V:.1f} kn", left),
             (trial, s["P"], C1, f"trial {trial:.2f} kn", right), (top, MCR, C1, f"top {top:.2f} kn", right))
    for v, P, col, txt, (off, ha) in marks:
        ax.scatter([v], [P], s=40, color=col, zorder=5, edgecolor="white", linewidth=1.5)
        ax.annotate(txt, (v, P), xytext=off, textcoords="offset points", ha=ha, color=INK)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f"{y:,.0f}"))
    ax.set_xlabel("speed [kn]")
    ax.set_ylabel("brake power [kW]")
    ax.set_title(f"D3.3: speed and power at the design draught, T {s['T']:.2f} m", color=INK, loc="left")
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, 0.93))
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_D3_speed_power.png"), dpi=150)
    plt.close(fig)


# ==== RUN ============================================================================================================
def main_run():
    os.makedirs(OUT, exist_ok=True)
    basis = design_basis()
    snapshot = {k: plain(v) for k, v in vars(I).items() if not k.startswith("_") and plain(v) is not None}
    rows = optimize.sweep()
    best = optimize.choose(rows)
    if best is None:                                    # no ship passes every constraint: say which ones fail
        from collections import Counter
        c = Counter(k for q in rows for k in q["failed"])
        sys.exit("D6: no candidate passes every constraint. Failed, over the candidates: "
                 + ", ".join(f"{k} {n}" for k, n in c.most_common())
                 + ". Change the inputs or the ranges and run again.")
    speeds = optimize.by_speed(rows)
    torn = optimize.tornado(best["x"])
    optimize.report(rows, best, speeds, torn)
    r = main.design(best["x"])
    ev = main.evaluate(r)
    ctx = main.use(r)                                   # the inputs as the chosen ship was made, while it is written
    ctx.__enter__()
    rv = review.run(r, ev)

    write("D1_design_basis.csv", ["input", "value", "tag", "comment and source"], basis)
    write("D3_ship_model.csv", ["quantity", "value", "unit"], ship_model(r, ev, rv))
    write("D3_weights.csv", ["condition", "item", "W [t]", "KG [m]", "LCG [m from AP]"], weights(r))
    write("D3_power.csv", ["quantity", "value", "unit"], power_rows(r, ev))
    sp = power.curve(r["ship"], r["hull"])
    write("D3_speed_power.csv", ["V [kn]", "Fn", "PE [kW]", "PB calm [kW]", "PB with sea margin [kW]"],
          [(c["V"], c["Fn"], c["PE"], c["PB"], c["P"]) for c in sp])
    write("D4_voyage.csv", ["kind", "where", "hours", "TEU on board", "energy from the batteries [MWh]",
                            "dues or cost [EUR]", "nm"], voyage(r, ev))
    write("D4_finance.csv", ["kind", "item", "a", "b", "c"], finance(ev))
    names = ["stability", "capacity", "week", "crane lift", "walkway", "crane reach", "HM_info"]
    write("D6_candidates.csv", ["s_H", "add_row", "add_tier", "h_CO", "V_OP", "batt_aft", "mr_bays", "status",
                                "feasible", "failed",
                                "N_BAT",
                                "MWh", "RFR", "RFR_ship", "price", "TEU", "week_h", "trim"]
          + [f"margin {k}" for k in names],
          [(q["x"]["s_H"], q["x"]["add_row"], q["x"]["add_tier"], q["x"]["h_CO"], q["x"]["V_OP"],
            q["x"].get("batt_aft"), q["x"].get("mr_bays"),
            q["status"],
            q["feasible"], " ".join(q["failed"]), q.get("N_BAT"), q.get("MWh"), q.get("RFR"), q.get("RFR_ship"),
            q.get("price"), q.get("TEU"), q.get("Tv"), q.get("trim")) + tuple(q["margins"].get(k) for k in names)
           for q in rows])
    write("D6_by_speed.csv", ["V_OP", "N_BAT", "MWh", "week kept", "RFR", "x"],
          [(v, q["N_BAT"], q["MWh"], "week" not in q["failed"], q["RFR"], optimize.name(q["x"])) if q else (v,)
           for v, q in speeds])
    none = (None, None, None)
    write("D6_tornado.csv", ["input", "base", "N_BAT -", "N_BAT +", "RFR -", "RFR +", "week margin -", "week margin +"],
          [(n, b, (lo or none)[0], (hi or none)[0], (lo or none)[1], (hi or none)[1], (lo or none)[2], (hi or none)[2])
           for n, b, lo, hi in torn])
    write("D7_compliance.csv", ["rule", "source", "value", "limit", "margin", "pass"], compliance_rows(r, ev))
    hr, more = rv["hull"]
    write("D8_hydrostatics.csv", ["quantity", "design", "from", "hull"], list(hr) + [(k, "", "hull", v) for k, v in
                                                                                   more.items()])
    write("D8_capacity.csv", ["where", "tier", "slots", "z [m]", "x [m from AP]"], capacity(r))
    export_offsets(r["hull"], os.path.join(OUT, "D8_offsets.csv"))
    write("D10_datasheet.csv", ["quantity", "value", "unit"], datasheet(r, ev, best))
    figures(rows, best, torn, r, rv, sp, speeds)
    ctx.__exit__(None, None, None)

    feas = [q for q in rows if q["feasible"]]
    content = dict(version=VERSION, date=datetime.date.today().isoformat(), python=sys.version.split()[0],
                   x=best["x"], inputs=snapshot,
                   ship=plain({k: v for k, v in r["ship"].items() if k != "prop"}), prop=plain(r["ship"]["prop"]),
                   stage4=plain({k: r["s4"][k] for k in ("dep", "arr", "bal_dep", "bal_arr", "ballast", "n_tanks",
                                                         "hold_t", "deck_t", "lifts")}),
                   freeboard=plain(r["fb"]), status=r["status"], economics=plain(ev["econ"]),
                   compliance=plain(ev["comp"]), reviews=plain(rv), speed_power=plain(sp),
                   d6=dict(candidates=len(rows), feasible=len(feas),
                           by_speed=[(v, q["x"] if q else None, q["N_BAT"] if q else None) for v, q in speeds]),
                   datasheet=plain(datasheet(r, ev, best)))
    content = plain(content)
    with open(JSON_FILE, "w") as f:
        json.dump(dict(sha256=checksum(content), content=content), f, indent=1, sort_keys=True)
    print(f"WRITTEN  {len(os.listdir(OUT))} files in results/ and baseline_B.json "
          f"(SHA-256 {checksum(content)[:16]}...)")
    try:                                                # the draft report, from what was written
        import report_doc
    except ImportError:
        print("NOT WRITTEN  the draft report needs python-docx: pip install python-docx, then python report_doc.py")
    else:
        print(f"WRITTEN  results/{os.path.basename(report_doc.write())}, the draft report (Word)")


if __name__ == "__main__":
    main_run()
