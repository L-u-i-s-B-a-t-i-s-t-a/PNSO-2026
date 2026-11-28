"""main.py : the hold-capacity project, assembled. Run this file:   python main.py

T. Santos, L. Batista · Ship and Ocean Systems Design 2026 · project skeleton for all groups (Baseline A defaults)

PROJECT TREE (all files in ONE folder)
    hold_capacity/
        main.py            <- this file: the control loop that assembles the stages (run it)
        inputs.py          <- EVERY input, by stage: the only file you change for your ship
        stage1.py          STAGE 1  main dimensions from the number of containers     run(), length(n_B)
        stage2.py          STAGE 2  count the containers in the real hull              count(hull, n_B, n_R, n_T, n_TD)
        stage3.py          STAGE 3  close the ship by draught                          close(n_B, L, B, D)
        deadweight.py      DWT      cargo + fuel + stores (Baseline A gives no DWT)    deadweight(P)
        make_hull.py       HULL     a KCS-like hull at C_B, LCB, L, B, T, D            make_hull(...), hull_y(...)
        KCS_offsets.csv    the parent hull read by make_hull.py
        README.txt         how to make this folder by hand, and how to run it

    Who imports whom:   main -> inputs, stage1, stage2, stage3, deadweight, make_hull
                        stage2 -> inputs, stage1 (the allowances), make_hull (hull_y);  stage3, deadweight -> inputs
    stage1.py, stage2.py, stage3.py and make_hull.py keep the formulas and the mechanics of the Week 3 programs.
    Every stage file also runs alone (python stage1.py, ...), for testing one stage.

THE CONTROL LOOP (the handout "From capacity to displacement"), for 10 shares in the hold
    FOR EVERY SHARE s_H, 10 of them from 0.30 to 0.50 (S_H_MIN, S_H_MAX, N_SHARES in inputs.py)
        STAGE 1 at that share
        ROUND 1, 2, ...
            HULL     make the hull at C_B_hull, T_hull (round 1: the assumed C_B and the draught T0 of the statistics)
            STAGE 2  count. If the hold holds fewer than N_H containers: two bays more, L grows, make the hull and count again
            DWT      the deadweight from the brief: cargo + fuel + stores, the fuel at the power of the round before
            STAGE 3  close by draught at that number of bays and that deadweight
            CHECK    MOVED (closed C_B or T differ from the hull's, or the deadweight at the new power moved)
                     -> next round at the closed values;  NOT MOVED -> this share is done
    THE TABLE   one line per share, and the share with the least power (the design objective of Baseline A)
    One line per share is printed; SHOW_ROUNDS = True in inputs.py prints every round of every share.

CHECK (the defaults, Baseline A): every share closes in 3 rounds (NOT MOVED). The least power is at s_H = 0.300:
18 bays, 8 rows x 5 tiers, L 154.6, B 24.56, D 14.23, T 8.18 m, C_B 0.612, 19,580 t, 11,414 kW at 18.5 kn.
s_H = 0.433 to 0.456 give the 20-bay ship of 10 rows (21,428 t, 12,121 kW); 0.478 and 0.500 give 6 tiers (D 17.14 m).
READ THE WARNINGS: no share closes without one (C_B below 0.64, the range of the KCS parent; B/T or L/B, L/D out of the
statistics of Stage 1). The program closes, but the design is not good yet: that is your work (rows and tiers, the
ends of the ship, a forward superstructure, the LNG tanks, your reference ships).

HOW TO USE IT AS THE SKELETON OF YOUR PROJECT
    1. Run it as it is (about 10 s) and check that you get the CHECK numbers above.
    2. Put YOUR brief and YOUR reference-ship values in inputs.py (Baseline B: the ends of the ship, the deadweight,
       the plant are different: change the stage files where your ship differs, and say what you changed).
    3. Grow the project file by file: a new task is a new .py file (for example stability.py, propulsion.py,
       cost.py) with its inputs added to inputs.py and one call added to main.py.

Disclaimer: this example is a generalization that illustrates the process. The stage files are those of Week 3: they
do not address a ship with the superstructure positioned forward (Baseline A has it), nor the space for LNG equipment
and tanks. Both change the arrangement (bridge and sight line, length, hold and deck space), so the equations of the
stage files might have to be adapted: that is part of your project.
"""
import inputs as I
import stage1
import stage2
import stage3
from deadweight import deadweight
from stage1 import length
from make_hull import make_hull

LINE = "=" * 118
def say(text):                                      # the round-by-round lines: printed only if SHOW_ROUNDS is True
    if I.SHOW_ROUNDS:
        print(text)

SHARES = [round(I.S_H_MIN + (I.S_H_MAX - I.S_H_MIN) * k / (I.N_SHARES - 1), 3) for k in range(I.N_SHARES)]
results = []                                        # one line of the table per share

# ==== THE SHARES: the whole design (Stage 1 and the rounds) once for every share in the hold =========================
for s_H in SHARES:
    I.s_H = s_H                                     # Stage 1 reads I.s_H
    print(LINE)
    print(f"SHARE IN THE HOLD s_H = {s_H:.3f}")

    # ==== STAGE 1 ====================================================================================================
    s1 = stage1.run(verbose=I.SHOW_ROUNDS)
    n_B, B, D = s1["n_B"], s1["B"], s1["D"]
    n_R, n_T, n_TD = s1["n_R"], s1["n_T"], s1["n_TD"]
    out = [k for k, (v, lo, hi) in s1["ratios"].items() if not lo <= v <= hi]

    # ==== ROUNDS =====================================================================================================
    C_B_hull, T_hull = I.C_B_assumed, s1["T0"]      # round 1: the assumed C_B and the first draught
    P_dwt = I.P_START                               # round 1: the fuel of the deadweight at an assumed power
    status = f"MAX_ROUNDS ({I.MAX_ROUNDS}) reached without NOT MOVED"
    try:
        for rnd in range(1, I.MAX_ROUNDS + 1):
            say(f"ROUND {rnd}: hull made at C_B {C_B_hull:.4f}, T {T_hull:.3f} m, LCB {I.LCB:+.1f} %")

            # ---- HULL + STAGE 2: count; two bays more while the hold is short
            for attempt in range(10):
                L = length(n_B)
                hull = make_hull(C_B_hull, I.LCB, L, B, T_hull, D, warn=False)
                hold, deck = stage2.count(hull, n_B, n_R, n_T, n_TD)
                say(f"STAGE 2  {n_B} bays, L {L:.1f} m: hold {hold} (target {s1['N_H']}), real k_U "
                    f"{hold / (n_B * n_R * n_T):.2f} (Stage 1 used {s1['k_U']:.2f}), deck {deck} (target {s1['N_D']})")
                for w_ in hull["warnings"]:
                    say("         hull warning: " + w_)
                if hold >= s1["N_H"]:
                    break
                n_B += 2
                say(f"         the hold is short: two bays more ({n_B}), the hull is made again at the new length")

            # ---- DEADWEIGHT: from the brief, the fuel at the power of the round before
            dw = deadweight(P_dwt, verbose=I.SHOW_ROUNDS)
            I.DWT = dw["DWT"]                       # Stage 3 reads I.DWT

            # ---- STAGE 3: close by draught
            s3 = stage3.close(n_B, L, B, D, verbose=I.SHOW_ROUNDS)
            dwt_new = deadweight(s3["P"])["DWT"]    # the deadweight at the power Stage 3 found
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
    except ValueError as e:                         # make_hull cannot make this hull: the share is dropped
        status = f"DROPPED: {e}"

    # ---- the result of this share
    if status != "NOT MOVED":
        print(f"  {status}: do not use this share.")
        results.append(dict(s_H=s_H, ok=False, status=status))
        continue
    print(f"  {rnd} rounds, NOT MOVED: {n_B} bays, {n_R} rows x {n_T} tiers + {n_TD} on deck; L {L:.1f}, B {B:.2f}, "
          f"D {D:.2f}, T {s3['T']:.2f} m, C_B {s3['C_B']:.3f}; {s3['Delta']:.0f} t, {s3['P']:.0f} kW")
    warn = len(hull["warnings"])
    if out or warn:
        print(f"  check: Stage 1 ratios out of range {out if out else 'none'}; hull warnings {warn}"
              + ("".join("\n         " + w_ for w_ in hull["warnings"]) if warn else ""))
    results.append(dict(s_H=s_H, ok=True, n_B=n_B, n_R=n_R, n_T=n_T, n_TD=n_TD, hold=hold, deck=deck, L=L, B=B, D=D,
                        T=s3["T"], C_B=s3["C_B"], Delta=s3["Delta"], LWT=s3["LWT"], DWT=I.DWT, P=s3["P"],
                        rounds=rnd, warn=warn + len(out)))

# ==== THE TABLE: one line per share ===================================================================================
print(LINE)
print("THE SHARES COMPARED (design objective of Baseline A: minimum propulsion power)")
print("  s_H   bays rows tiers deck  hold  deck      L      B      D      T    C_B   displ.   light    DWT   power  rnd warn")
for r in results:
    if not r["ok"]:
        print(f"  {r['s_H']:.3f}  {r['status']}")
        continue
    print(f"  {r['s_H']:.3f} {r['n_B']:4d} {r['n_R']:4d} {r['n_T']:5d} {r['n_TD']:4d} {r['hold']:5d} {r['deck']:5d} "
          f"{r['L']:6.1f} {r['B']:6.2f} {r['D']:6.2f} {r['T']:6.2f} {r['C_B']:6.3f} {r['Delta']:8.0f} {r['LWT']:7.0f} "
          f"{r['DWT']:6.0f} {r['P']:7.0f} {r['rounds']:4d} {r['warn']:4d}")
ok = [r for r in results if r["ok"]]
clean = [r for r in ok if r["warn"] == 0]
if ok:
    best = min(ok, key=lambda r: r["P"])
    print(f"LEAST POWER: s_H = {best['s_H']:.3f}, {best['P']:.0f} kW, L {best['L']:.1f} m, B {best['B']:.2f} m, "
          f"{best['Delta']:.0f} t" + ("" if best["warn"] == 0 else f"  ({best['warn']} warnings: read them above)"))
if clean:
    best = min(clean, key=lambda r: r["P"])
    print(f"LEAST POWER WITH NO WARNING: s_H = {best['s_H']:.3f}, {best['P']:.0f} kW")
else:
    print("No share closes without a warning: the design space of these inputs is not good yet (see the header).")
