"""main.py : the hold-capacity project, assembled. Run this file:   python main.py

T. Santos, L. Batista · Ship and Ocean Systems Design 2026 · project skeleton for all groups (Baseline A defaults)

PROJECT TREE (all files in ONE folder)
    hold_capacity/
        main.py            <- this file: the control loop that assembles the stages (run it)
        inputs.py          <- EVERY input, by stage: the only file you change for your ship
        stage1.py          STAGE 1  main dimensions from the number of containers     run(), length(n_B)
        stage2.py          STAGE 2  count the containers in the real hull              count(hull, n_B, n_R, n_T, n_TD)
        stage3.py          STAGE 3  close the ship by draught                          close(n_B, L, B, D)
        make_hull.py       HULL     a KCS-like hull at C_B, LCB, L, B, T, D            make_hull(...), hull_y(...)
        KCS_offsets.csv    the parent hull read by make_hull.py
        build_project.py   makes this tree on your computer (see below)

    Who imports whom:   main -> inputs, stage1, stage2, stage3, make_hull
                        stage2 -> inputs, stage1 (the allowances), make_hull (hull_y);  stage3 -> inputs
    Every stage file also runs alone (python stage1.py, ...), for testing one stage.

THE CONTROL LOOP (the handout "From capacity to displacement")
    STAGE 1 once
    ROUND 1, 2, ...
        HULL     make the hull at C_B_hull, T_hull (round 1: the assumed C_B and the draught T0 of the statistics)
        STAGE 2  count. If the hold holds fewer than N_H containers: two bays more, L grows, make the hull and count again
        STAGE 3  close by draught at that number of bays
        CHECK    MOVED (closed C_B or T differ from the hull's) -> next round at the closed values;  NOT MOVED -> done

CHECK (the defaults): Stage 1: 14 bays, L 128.4, B 22.05, D 11.33 m, T0 7.87 m.  Round 1: 258 of 268 in the hold ->
16 bays, L 141.5 m; closes at T 6.68 m, C_B 0.631, 6,336 kW, light ship 4,661 t, 13,554 t: MOVED.  Round 2: 278 in the
hold, same closure: NOT MOVED.

HOW TO USE IT AS THE SKELETON OF YOUR PROJECT
    1. Run it as it is and check that you get the CHECK numbers above.
    2. Put YOUR brief and YOUR reference-ship values in inputs.py (Baseline B: the ends of the ship, the deadweight,
       the plant are different: change the stage files where your ship differs, and say what you changed).
    3. Grow the project file by file: a new task is a new .py file (for example stability.py, propulsion.py,
       cost.py) with its inputs added to inputs.py and one call added to main.py.

Disclaimer: this example is a generalization that illustrates the process. It does not address a ship with the
superstructure positioned forward, nor the space for LNG equipment and tanks. Both change the arrangement (bridge and
sight line, length, hold and deck space), so the equations might have to be adapted.
"""
import inputs as I
import stage1
import stage2
import stage3
from stage1 import length
from make_hull import make_hull

LINE = "=" * 110

# ==== STAGE 1 ==========================================================================================================
print(LINE)
s1 = stage1.run()
n_B, B, D = s1["n_B"], s1["B"], s1["D"]
n_R, n_T, n_TD = s1["n_R"], s1["n_T"], s1["n_TD"]

# ==== ROUNDS ===========================================================================================================
C_B_hull, T_hull = I.C_B_assumed, s1["T0"]         # round 1: the assumed C_B and the first draught
for rnd in range(1, I.MAX_ROUNDS + 1):
    print(LINE)
    print(f"ROUND {rnd}: hull made at C_B {C_B_hull:.4f}, T {T_hull:.3f} m, LCB {I.LCB:+.1f} %")

    # ---- HULL + STAGE 2: count; two bays more while the hold is short
    for attempt in range(10):
        L = length(n_B)
        hull = make_hull(C_B_hull, I.LCB, L, B, T_hull, D, warn=False)
        hold, deck = stage2.count(hull, n_B, n_R, n_T, n_TD)
        print(f"STAGE 2  {n_B} bays, L {L:.1f} m: hold {hold} (target {s1['N_H']}), real k_U {hold / (n_B * n_R * n_T):.2f}"
              f" (Stage 1 used {s1['k_U']:.2f}), deck {deck} (target {s1['N_D']}), total {hold + deck} for {I.N_TEU}")
        for w_ in hull["warnings"]:
            print("         hull warning:", w_)
        if hold >= s1["N_H"]:
            break
        n_B += 2
        print(f"         the hold is short: two bays more ({n_B}), the hull is made again at the new length")
    if deck < s1["N_D"]:
        print(f"         the deck is short by {s1['N_D'] - deck}: the hold can take them, or add a deck tier")

    # ---- STAGE 3: close by draught
    s3 = stage3.close(n_B, L, B, D)

    # ---- CHECK: is the hull the hull of the closed ship?
    if abs(s3["C_B"] - C_B_hull) > I.TOL_CB or abs(s3["T"] - T_hull) > I.TOL_T:
        print(f"MOVED: C_B {C_B_hull:.4f} -> {s3['C_B']:.4f}, T {T_hull:.3f} -> {s3['T']:.3f} m. "
              f"The next round makes the hull at the closed values.")
        C_B_hull, T_hull = s3["C_B"], s3["T"]
    else:
        print("NOT MOVED: the hull of Stage 2 is the hull of the closed ship. Done.")
        break
else:
    print(f"MAX_ROUNDS ({I.MAX_ROUNDS}) reached without NOT MOVED: do not use these numbers.")

# ==== THE DESIGN =======================================================================================================
h = hull["h"]
print(LINE)
print(f"DESIGN: {I.N_TEU} TEU ({hold} hold + {deck} deck counted), {n_B} bays, {n_R} rows, {n_T} tiers, {n_TD} deck tiers")
print(f"        L {L:.1f} m, B {B:.3f} m, D {D:.3f} m, T {s3['T']:.3f} m, C_B {s3['C_B']:.4f}, displacement {s3['Delta']:.0f} t,"
      f" light ship {s3['LWT']:.0f} t, power {s3['P']:.0f} kW at {I.V} kn")
print(f"        hull: V {h['V']:,.0f} m3, C_P {h['CP']:.4f}, C_M {h['CM']:.4f}, C_WP {h['CWP']:.4f},"
      f" KB {h['KB']:.2f} m, KM {h['KM']:.2f} m")
