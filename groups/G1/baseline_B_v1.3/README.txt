BASELINE B PROGRAM (B1.3), AZORES FEEDER: HOW TO READ IT, BUILD IT, RUN IT AND CHECK IT
Ship and Ocean Systems Design 2026 · T. Santos, L. Batista · Baseline B (group 1)

This is the Baseline A program (Stages1to4 v5.1) made for Baseline B: the same files, the same loop, the same
design(x) and the same D6 / report / frozen-baseline route, with the ship of Baseline B. Design basis: 0.2 Ship Design
Project, p. 5, and your scope sheet, Rev. 1 (26-11-2026): 130 TEU at 10 t, battery-electric with swappable 20 ft
battery containers (2.8 MWh, 25 t each), open-top battery cells, two azimuth thrusters at the transom, sized at 12 kn,
operating at 7 kn (Rev. 1), gensets for the mainland trip at 7 kn, two island loops and the Ponta Delgada - Praia da
Vitoria transit every week, the batteries sized for one loop plus the transit.

The project is one folder with nineteen files, this README, a CHANGELOG, baseline_B.json and a folder of checks. Python
finds the files of a project because they are in the SAME folder: "import stage1" in main.py opens stage1.py next to
it. main.py needs only numpy; report.py also needs matplotlib for the figures, and report_doc.py python-docx for the
draft report: pip install numpy matplotlib python-docx.

    baseline_B/
        main.py            the control file: it assembles the stages. This is the file you RUN (about 40 s)
        inputs.py          every input, by stage, with its source or ASSUMED: the file you CHANGE for your ship
        stage1.py          Stage 1: rows and tiers CHOSEN; the bays; L = aft block + cargo bays + battery block +
                           forward block; B from the rows, D from the tiers; where the bays, batteries and cranes stand
        stage2.py          Stage 2: the containers and the battery slots in the real hull; the crane reach
        stage3.py          Stage 3: close the ship by draught; the light ship of the electric ship
        stage4.py          Stage 4: GM, water ballast, the heel while a crane lifts; GZ; LCG and trim
        battery.py         the electric load; the battery set for one loop + transit; the gensets and the MGO
        deadweight.py      cargo + battery containers + MGO + stores
        power.py           Holtrop-Mennen on the hull, twin-screw factors for the two azimuth thrusters
        freeboard.py       the freeboard of the closed ship (ICLL, type B)
        make_hull.py       the hull from the KCS parent (as Baseline A)
        KCS_offsets.csv    the parent hull, read by make_hull.py
        economics.py       the week, tonnage, building cost, electricity, battery sets, RFR and NPV
        compliance.py      why EEDI, CII, ETS and FuelEU do not apply; energy per TEU-nm; ECA; draught at each call
        optimize.py        D6: the least battery that completes both loops in one week (192 candidates)
        review.py          hydrostatics, GZ to 10 deg, tanks, weights and trim, the electric load
        report.py          D6, then Baseline B written out: results/ and baseline_B.json (about 9 min)
        report_doc.py      the draft report of Baseline B, in Word, from results/ (the order of your scope sheet)
        baseline.py        the read-only door to baseline_B.json; variant() for a study
        baseline_B.json    Baseline B, frozen (written by report.py; in the zip)
        CHANGELOG.txt      what changed in each release, and whether the results moved
        checks/
            check_baseline.py    runs main.py and compares it with the reference run
            reference_B1.3.txt   what main.py prints with the defaults, as published

WHAT CHANGED: see CHANGELOG.txt.


THE ARRANGEMENT THE PROGRAM BUILDS (from aft to forward)
  Azimuth thruster room at the transom (L_AP_m) and machinery space (L_ER): motors, converters, switchboards.
      N_MR_DECK_BAYS = 2 deck bays of cargo stand over them, on raised covers, from AFT_CLEAR forward of the AP: the
      aft one partly over the thruster room (MR_DECK_OVER_AP). The thrusters are lifted out through hatches under that
      bay, with its containers off. The forward end of the machinery space is the foundation of the AFT CRANE, on the
      centreline (a gap of L_CRANE_m).
  Cargo bays aft of the batteries (BATT_AFT_BAYS): holds of two bays, with deck tiers above.
  The BATTERY STACK amidships: an open-top hold closed by an extra bulkhead (BATT_BH), the battery containers stacked
      in cell guides from the tank top, the hold's rows and tiers + BATT_DECK_TIERS above the deck; no hatch covers.
      Just forward of it, the foundation of the FORWARD CRANE (a gap of L_CRANE_m).
  Cargo bays forward of the batteries.
  Forward block (L_FP): auxiliary machinery space (gensets, bow thruster) and the fore peak, under the forward house.
  The two cranes (CRANE_LIST: 30 t, 21 m jib, 48 t each, ASSUMED) between them reach every deck stack and the battery
  stack; at the hubs the forward crane swaps the batteries while cargo is worked.
  Side decks: the outer deck columns stand over the side deck on a girder (WING_GIRDER); the coaming h_CO must leave
  WALK_H (2.0 m) of headroom for the walkway under them.


HOW TO READ IT
  You do not have to read every line. Read in layers, and keep a printout of main.py beside you: the stage files print
  blocks of it, and the names in the printout are the names in the code.

  1. RUN FIRST. python main.py (about 40 s), and save what it prints.

  2. THE CORE, in this order. Read the docstring at the top of each file first (what goes in, what comes out, which
     equations), then the function named here.
     inputs.py      the comments     every number, where it comes from, and its tag: ASSUMED, [RULE], check maker
     stage1.py      run()            N_H = s_H x N_TEU in the hold; rows n_R and tiers n_T CHOSEN (N_ROWS, N_TIERS +
                                     add_row, add_tier); the bays n_B >= N_H / (n_R n_T k_U), even, k_U = K_U;
                                     L = L_AP + L_ER + n_B x bay + battery block + L_FP; B from the rows, D from the
                                     tiers and h_CO
                    bay_x(), batt_x(), crane_xs(), mr_deck_x()   where each bay, the batteries and the cranes stand
     stage2.py      count()          the containers that fit the real hull: rows by the narrowest section of each hold,
                                     the deck columns (hold rows + DECK_EXTRA_ROWS), lost in symmetric pairs
                    battery_slots()  the slots of the battery stack;  reach(): the farthest stack from its nearest crane
     battery.py     energy()         the energy of each loop + transit at V_OP; N_BAT = loop x BAT_RESERVE /
                                     (E_BAT x DoD x AGEING); the gensets for the mainland trip and its MGO
     deadweight.py  deadweight()     DWT = cargo + battery containers + MGO + stores
     power.py       service()        Holtrop-Mennen R_T; P_E = R_T V; twin-screw w, t, eta_R (Holtrop 1984);
                                     P_B = P_E / (eta_D eta_SG); P = P_B (1 + sea margin)
     stage3.py      close()          the loop: displacement 1.030 C_B L B T; power; light ship (steel, forward house,
                                     outfit, the electric plant, the fixed battery system, the cranes); weight = light
                                     ship + DWT; again until T moves less than 1 cm
     stage4.py      check()          GM = KM - KG - free surface >= GM_MIN at departure and arrival; if short, water
                                     ballast (as Baseline A); the heel while a crane holds each load of LIFTS over the
                                     quay, and the anti-heeling water it needs
     main.py        close_share()    the rounds DWT (batteries, MGO) -> hull -> Stage 2 -> Stage 3 until NOT MOVED; the
                                     battery bays set the battery block, so the ship is made again at its new length
                    design(x)        then Stage 4, the ballast loop and the freeboard, for one candidate x

  3. THE JUDGES AND THE CHOICE: read them when your deliverable needs them.
     economics.py   week(), run()    the week (port hours with the swap, hours at sea at V_OP: kept or not);
                                     tonnage; building cost (nine groups); electricity; battery sets; RFR and NPV
     compliance.py  run()            why EEDI, CII, ETS and FuelEU do not apply; energy per TEU-nm; ECA; draughts
     freeboard.py   freeboard()      the ICLL type B summer freeboard against D - T
     optimize.py    sweep(), choose()   192 candidates, the constraints and their margins (stability, capacity, the
                                     week, crane lift, walkway, crane reach), the least battery; the battery the week
                                     costs at each speed; Pareto; the sensitivity (tornado)
     review.py                       the checks of Baseline B: hydrostatics, GZ, tanks, weights and trim, electric load

  4. THE TOOLS: you can use them without reading them.
     make_hull.py   the hull from the KCS parent: the Lackenby shift for C_B and LCB, then stretched to L, B, T
     report.py, report_doc.py, baseline.py   results/, baseline_B.json and the draft report; Baseline B for a study
     checks/check_baseline.py        does your copy give the reference run?

  WHILE READING
     - Every file runs alone (python stage3.py, ...): run it, then read it beside its printout.
     - I.NAME is an input of inputs.py ("import inputs as I"): to change an input, change it there.
     - The names follow the lectures and Baseline A: L, B, D, T, C_B, n_R, n_T, n_B, s_H, P, DWT, Delta, V_OP; new
       here: N_BAT (battery containers), n_bb (battery bays), batt_aft, mr_bays.
     - A function returns a dictionary; its docstring lists the keys.
     - STU-D3.3, STU-SP02.6 in a comment are the items of your scope sheet.
     - The long print lines only format what was computed above them: skip them on a first reading.


FINDINGS TO READ BEFORE USING THE NUMBERS (B1.3)
  1. The week is not kept at 7 kn. With the route of inputs.py (great circle x 1.10: loop 1 442 nm, loop 2 441 nm,
     transit 97 nm, 980 nm a week) and the port hours (two cranes at every call, the swap at the hubs beside the cargo
     work), a cycle at 7 kn takes 184 h. D6 therefore takes V_OP = 8.0 kn, the least speed of its grid that keeps the
     week. The route, the cargo per call and the crane rates are ASSUMED: your group measures them (STU-D1.1).
  2. One loop + transit is a large battery: 26 containers (72.8 MWh nominal, 51.4 MWh usable, 650 t) at 8.0 kn; 24 at
     7 kn.
  3. The binding constraints of Baseline B are the walkway (h_CO = 2.0 m exactly), the week (+1.2 %) and the crane
     reach (+3.9 %). Over the 192 candidates: walkway 107 fail, crane reach 92, stability 57, the week 34.
  4. The crane jib is ASSUMED at 21 m: the farthest stack of Baseline B is 20.2 m from its crane. Check it with the
     crane maker, with the crane masses.
  5. The ship is short and wide for Holtrop-Mennen (L/B 4.9, B/T 4.4): reported as information, not a constraint. A
     PSV-type parent hull would change the counts of the forebody.
  6. Trim: 1.8 m by the stern at departure (the two deck bays aft add to it). Reported, not a constraint (as
     Baseline A); a design task.
  7. The aft deck bay stands partly over the thruster room (MR_DECK_OVER_AP): to lift a thruster out, that bay is
     emptied and its covers opened. Check the thruster maker's removal envelope and where the stern mooring goes.
     MR_DECK_OVER_AP = False keeps that deck free: the ship is then 3.5 m longer.

THE BASELINE (baseline_B.json, D6 of B1.3)
  x = {s_H 0.25, add_row 1, add_tier 1, h_CO 2.0 m, V_OP 8.0 kn, batt_aft 4, mr_bays 2}: 6 cargo bays (4 aft of the
  batteries), 5 rows x 3 tiers in the hold + 2 tiers on deck, 2 deck bays over the machinery space and thruster
  room: 162 slots (54 hold, 108 deck); battery stack of 2 bays, 46 slots; cranes at 15.2 m and 58.6 m from the AP.
  L 86.7, B 17.61, D 7.80, T 3.96 m, C_B 0.612, 3,809 t (light ship 1,821 t, deadweight 1,988 t); GM 1.95 m at
  departure; 2 motors, 1,273 kW installed, trial 12.33 kn, top 12.72 kn; 26 battery containers; gensets 2 x 500 kWe;
  week 160.0 h; GT 3,072; price 17.5 M EUR without the battery sets, battery sets 11.4 M EUR a year; RFR 1,065 EUR
  per TEU carried; 0.96 kWh per TEU-nm.


WAY 1: THE ZIP (simplest)
  1. Download Baseline_B_v1.3.zip from your group page.
  2. Unzip it where you keep your project work. You get the folder baseline_B with the nineteen files, the README, the
     CHANGELOG, the folder checks and baseline_B.json, Baseline B frozen (read it with baseline.py).
  3. Run main.py (see "RUN IT" below).


WAY 2: BY HAND, file by file (to see how a project is put together)
  1. Make an empty folder and name it baseline_B.
       Windows: right click > New > Folder.   macOS: Finder > File > New Folder.   VS Code: File > Open Folder.
  2. Make the nineteen files in that folder, with exactly these names (lower case, .py at the end):
       main.py, inputs.py, stage1.py, stage2.py, stage3.py, stage4.py, battery.py, deadweight.py, power.py,
       freeboard.py, economics.py, compliance.py, optimize.py, review.py, report.py, report_doc.py, baseline.py,
       make_hull.py, KCS_offsets.csv
       Careful on Windows: Notepad may save "main.py.txt". Show the file extensions, or use VS Code or Spyder.
  3. Fill each file: open its address below in the browser (it shows as plain text), select all, copy, paste into
       your empty file, save. The addresses all start with
           https://raw.githubusercontent.com/L-u-i-s-B-a-t-i-s-t-a/PNSO-2026/main/groups/G1/baseline_B_v1.3/
       and end with the file name. make_hull.py and KCS_offsets.csv are long: SAVE them from the same addresses
       (right click > Save as, keep the name), do not copy and paste them. Save baseline_B.json the same way.
  4. Optional, to check your copy: make a folder checks inside baseline_B and save into it, from the same addresses
       with checks/ before the name, check_baseline.py and reference_B1.3.txt (see CHECK YOUR COPY).

  Build it in the order of the imports, and test as you go (every stage file also runs alone):
       inputs.py                      (nothing to run: only numbers)
       stage1.py      -> python stage1.py          Stage 1 alone
       make_hull.py + KCS_offsets.csv -> python make_hull.py   the self-test of the hull
       power.py       -> python power.py           Holtrop-Mennen: the self-test, then the Stage 1 ship
       stage2.py      -> python stage2.py          Stage 2 alone, on the Stage 1 ship
       battery.py     -> python battery.py         the energy and the battery of a test ship
       deadweight.py  -> python deadweight.py      the deadweight at the starting power
       stage3.py      -> python stage3.py          Stage 3 alone
       freeboard.py   -> python freeboard.py       the freeboard of a test ship
       stage4.py      -> python stage4.py          Stages 1-3 and Stage 4
       economics.py   -> python economics.py       the same ship, closed, then its economics
       compliance.py  -> python compliance.py      the same ship, closed, then its compliance
       main.py        -> python main.py            everything, in rounds
       optimize.py    -> python optimize.py        D6: 192 candidates, the choice of Baseline B (about 7 min)
       review.py      -> python review.py          Baseline B: hull, GZ, tanks, weights, trim, electric
       report.py      -> python report.py          D6 and every result file of Baseline B (about 9 min; needs
                                                   matplotlib for the figures)
       report_doc.py  -> python report_doc.py      the draft report in Word from results/ (seconds; needs
                                                   python-docx: pip install python-docx)
       baseline.py    -> python baseline.py        checks baseline_B.json and prints its datasheet


RUN IT
  VS Code:   File > Open Folder > baseline_B; open main.py; the Run button (top right).
  Spyder:    open main.py; Run > Configuration per file > "Execute in the file's folder" (default); Run (F5).
  Terminal:  cd baseline_B      then      python main.py
  Google Colab: upload the nineteen files (the folder icon on the left, then the upload button), then run a cell with
             !python main.py
  main.py runs the whole design for 20 candidates (4 versions x 5 shares of TEU in the hold, 0.25 to 0.45) at
  V_OP = 7 kn (Rev. 1), checks the stability and the freeboard of every ship, works out the economics of the accepted
  ones and their compliance, says whether the week is kept, and prints the tables. SHOW_ROUNDS = True in inputs.py
  prints every round.


CHECK YOUR COPY (checks/check_baseline.py)
  python checks/check_baseline.py     (from the folder baseline_B)
  It runs main.py and compares what it prints with checks/reference_B1.3.txt, the run as published.
    PASS                  identical, character for character: your copy is complete and unchanged
    PASS by number        only rounding: numbers moved by one unit of their last printed digit (another machine)
    FAIL                  the results differ: it lists the numbers that moved, with the relative difference
  Once you change inputs.py the check FAILS, as it should. Run it before you change anything; then use it to see what
  your changes did.


RESULTS, THE DRAFT REPORT AND THE FROZEN BASELINE (report.py, report_doc.py, baseline.py)
  python report.py      runs D6 (192 candidates), closes the chosen Baseline B and writes, in the folder results/,
                        one CSV per deliverable (D1_design_basis, D3_ship_model, D3_weights, D3_power, D3_speed_power,
                        D4_voyage, D4_finance, D6_candidates, D6_by_speed, D6_tornado, D7_compliance, D8_hydrostatics,
                        D8_capacity, D8_offsets, D10_datasheet) and seven figures (fig_*.png); then baseline_B.json:
                        everything computed, with its SHA-256. Quote these files in your report.
                        Last, results/Baseline_B_draft_report.docx (report_doc.py): the draft of your report, in
                        the order of your scope sheet, D1 to D10, one heading per STU item: the method in one line
                        with its references, the tables and figures of the run, short sentences with the results,
                        and gaps [in brackets, on a tinted band] for what your group writes: the discussion, and
                        what the program does not give (reference ships, port limits, validation, battery safety,
                        the flowchart, the drawings). Edit it in Word; replace each gap and remove its band.
  python report_doc.py  writes the draft report again from results/ and baseline_B.json, in a few seconds (after a
                        change of report_doc.py, or if python-docx was missing when report.py ran).
  python baseline.py    checks that baseline_B.json is the file report.py wrote and prints its datasheet.
  In a specialization:  from baseline import load, variant
                        B = load()                                 the Baseline numbers, read only
                        variant({"ETA0": 0.65}, "SP02")            Baseline B closed again with an input changed
  Never edit baseline_B.json: load() refuses a file whose SHA-256 has changed.


IF IT DOES NOT RUN
  ModuleNotFoundError: No module named 'stage1'   main.py is not run from inside the folder, or a file name is wrong.
  FileNotFoundError ... KCS_offsets.csv           the csv is missing from the folder.
  IndentationError / SyntaxError                  a paste lost its spaces or a line: copy the whole file again.
  D6: no candidate passes every constraint        after a change of inputs.py: it lists which constraints fail;
                                                  change the inputs or the ranges (end of inputs.py) and run again.


GROW IT INTO YOUR PROJECT
  Every number marked ASSUMED in inputs.py is a lecturer's assumption: replace it by your own source, run again, and
  say which values you changed. A new task is a new file in the same folder: its inputs go into inputs.py, and main.py
  gets one "import" and one call. Keep the stage files as they are unless your ship needs a change, and then say what
  you changed and why.
