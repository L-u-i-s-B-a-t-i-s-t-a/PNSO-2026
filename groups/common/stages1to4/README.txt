HOLD-CAPACITY PROJECT, STAGES 1 TO 4: WHAT CHANGED, AND HOW TO MAKE THE PROJECT BY HAND
Ship and Ocean Systems Design 2026 · T. Santos, L. Batista · project skeleton, Baseline A

The project is one folder with ten files (and this README). Python finds the files of a project because they are in the SAME folder:
"import stage1" in main.py opens stage1.py next to it. No installation, no packages of your own; only numpy.

    hold_capacity/
        main.py            the control file: it assembles the stages. This is the file you RUN
        inputs.py          every input, by stage: the file you CHANGE for your ship
        stage1.py          Stage 1: main dimensions from the number of containers
        stage2.py          Stage 2: count the containers in the real hull
        stage3.py          Stage 3: close the ship by draught
        stage4.py          Stage 4: stability, GM at departure and arrival, water ballast          (NEW)
        freeboard.py       the freeboard of the closed ship (ICLL, type B)                         (NEW)
        deadweight.py      the deadweight: cargo + fuel + stores
        make_hull.py       the hull from the KCS parent (the Week 3 file)
        KCS_offsets.csv    the parent hull, read by make_hull.py



UPDATE 3, 4 DECEMBER 2026: THE HOLD LENGTH, BUILT FROM ITS PARTS (no change in the results)
  Until now the bay was a fixed input, bay = 6.55 m, and a hold (two 20 ft bays) was 13.10 m. The cell guides were
  in it only implicitly: two boxes of 6.058 m, a clearance g_LB = 0.115 m at each end and g_LF = 0.180 m between
  them make 12.53 m, and the 0.57 m left over was the room for the transverse bulkhead, without a name.
  Now the hold is built from its parts, and the bulkhead has its own input:
      hold_len = 2 l_c + 2 g_LB + g_LF + t_BH        bay = hold_len / 2
  t_BH = 0.574 m gives back exactly the 6.55 m bay, so every result of the earlier releases is unchanged (checked:
  the output of main.py is the same, character for character). A real box or corrugated bulkhead takes 0.8 to
  1.2 m: with t_BH = 1.0 a hold is 13.53 m, and the ship about 0.4 m longer per hold.
  Changed, each marked "ADDED (update 3)", "ADAPTED (update 3)" or "MOVED (update 3)":
    inputs.py    Stage 1. D: g_LB, g_LF, l_c moved here from Stage 3. B; t_BH, hold_len added; bay computed
  The stage files are not touched: they read I.bay as before. Stage 3 still uses g_LB, g_LF and l_c for the
  hatch-coaming steel, eq. (6). Lashing bridges on deck are not modelled (a 1 300 TEU feeder usually has none).


UPDATE 2, 4 DECEMBER 2026: THE BALLAST CONDITIONS (a correction for completeness)
  Stage 4 checked GM in two loading conditions only, both at FULL LOAD: departure and arrival. A stability booklet
  also has the BALLAST conditions, so they are added, for completeness:
    BALLAST DEPARTURE   no containers, all the ballast tank pairs full, all the fuel and stores
    BALLAST ARRIVAL     the same, with the ARRIVAL share of fuel and stores (one slack gas-oil tank each side)
  They are INFORMATION ONLY: they never reject a ship. Only the two full-load conditions decide STABLE, BALLASTED
  or REJECTED, as before, so every result of the release of 4 December is unchanged. The ship in ballast is much
  lighter than loaded, so its draught and KM come from the hull itself (make_hull.hydrostatics), not from the
  small-change formula of the loaded conditions. GM is checked against GM0_IS = 0.15 m, the IS Code minimum.
  Changed, each marked "ADDED (update 2)":
    inputs.py    one line: GM0_IS = 0.15
    stage4.py    section 3b, at_draught() and in_ballast(); check() stores s4["bal_dep"], s4["bal_arr"];
                 report() prints the two ballast conditions
    main.py      Table 2 has two more columns: GMb (the lower GM of the two ballast conditions) and Tb (the
                 draught in ballast, departure)
  For Baseline A, GM in ballast is 3.4 to 7.8 m (a light, stiff ship) and the draught 5.6 to 6.6 m.
  Stages 1 to 3 are still not touched.


WHAT CHANGED FROM THE PREVIOUS RELEASE (Stages 1 to 3, with main.py and make_hull.py, 28 Nov)
  In short: the files of Stages 1 to 3 are not touched. Stage 4 is added as two new files; inputs.py gets new blocks
  at its end; main.py is adapted to run Stage 4 and to try four versions of every ship. In inputs.py and main.py every
  adaptation is marked with a comment that starts with ADDED or ADAPTED.

  UNCHANGED, byte for byte: stage1.py, stage2.py, stage3.py, deadweight.py, make_hull.py, KCS_offsets.csv.

  NEW FILES
    stage4.py     The stability check of one closed ship (the stability presentation, Part 3). In seven numbered
                  sections: 1 KM from the hull (the approximate formulas only as a check); 2 KG, weight by weight;
                  3 GM of one loading condition, at departure (all fuel and stores) and at arrival (10 % left, one
                  slack tank); 4 the ballast tanks (below); 5 the check: fill the tanks until GM >= GM_MIN;
                  6 the ways out when ballast is not enough; 7 the printed report.
    freeboard.py  The freeboard estimate of the Week 4 program Freeboard_Basic.py, made into a function, so that
                  main.py can check the draught of every ship against the load line.

  ADAPTED FILES
    inputs.py     The 75 lines of the previous release are unchanged. Three blocks are added at the end:
                  STAGE 4. STABILITY: the minimum GM, the heights of the weight groups, the centre of gravity of a
                     container, the arrival condition, the slack tank, the ballast tanks, the ballast mode;
                  MAIN. THE CANDIDATES: COMBOS, the four (add_row, add_tier) versions that main.py tries;
                  STAGE 4. FREEBOARD: the inputs of the freeboard estimate.
                  The line "add_row, add_tier = 1, 1" of Stage 1 stays: python stage1.py alone still uses it, but
                  main.py now replaces it by each version of COMBOS in turn.
    main.py       1. The loop of Stages 1 to 3 (hull, count, deadweight, close by draught, until NOT MOVED) is the same
                     code, moved into a function, close_share(s_H, ballast). The only change inside it: the ballast
                     found by Stage 4 is added to the deadweight (it is 0 the first time).
                  2. After Stages 1 to 3, Stage 4 checks the ship. If it needs ballast, the ballast is deadweight:
                     DWT = cargo + fuel + stores + ballast, and the ship is closed AGAIN with Stages 2 and 3. It comes
                     out deeper and heavier, with a new C_B, power, light ship, hull and tanks; Stage 4 checks it again,
                     until the ballast changes by less than TOL_BALLAST (20 t). This is the loop that corrects the
                     displacement for the ballast.
                  3. The freeboard is checked at the draught the ship ends with.
                  4. Every ship ends as STABLE (no ballast needed), BALLASTED (the ballast settled and the freeboard
                     is enough) or REJECTED: "tanks" (all the tanks full are not enough), "freeboard" (too deep with
                     the ballast) or "hull" (Stages 2 and 3 cannot close it). A rejected ship is reported without
                     ballast, with two ways out: leave containers ashore and keep the draught, or add rows (Stage 1).
                  5. Four versions of every ship: the previous release ran 10 shares in the hold with one more row
                     and one more tier (add_row = add_tier = 1). Now each share is tried with no extra row or tier,
                     an extra tier, an extra row, and both: 4 x 10 = 40 candidates. Candidates that give the same ship
                     are marked.
                  6. The tables: Stages 1-3 as before (now 40 lines; version 1 1 gives exactly the old table), then
                     Stage 4, then the count of candidates rejected and accepted and the least power among the
                     accepted ships.
    README.txt    This file.


HOW THE BALLAST TANKS ARE MADE (stage4.py, make_tanks)
  The tanks are not drawn by hand: they are made from the hull of make_hull.py, around every hold. A hold is two bays
  long (one 40 ft container). Beside and under each hold there are three PAIRS of tanks, one on each side:
      DB     the double bottom, under the hold: from the keel to the tank top, h_DB = 0.8 m high,
             as wide as the hull is at that height (the hull's half-breadth)
      LOW    the lower wing tank, in the double hull beside the hold: from the tank top up to half the way to the deck,
             w_DH = 2.1 m wide (less where the hull is narrower, near the ends)
      HIGH   the upper wing tank: from half the way up to the deck D, w_DH wide
  For each tank: the breadth is the mean of the hull's half-breadth (or of w_DH) at 5 stations along the hold and at
  3 heights in the tank; the mass of water is
      2 sides x length x breadth x height x TANK_NET (0.97: frames and girders take 3 %) x 1.025 t/m3
  and its centre of gravity is at the mid-height of the tank.
  The FILLING ORDER is fixed: all the DB pairs first (lowest, they lower G the most for each tonne), then all the LOW
  pairs, then the HIGH pairs; at each level, from the middle hold outwards, so that the trim hardly changes. The tanks
  are always FULL, so they add no free surface. Stage 4 fills the pairs one at a time, in that order, and stops at the
  first number of pairs that gives GM >= GM_MIN at departure AND at arrival. That is the ballast.
  The double bottom is narrow at the ends of the ship and only 0.8 m high: for the 9-row Baseline A ship all ten DB
  pairs hold only about 1,300 t, so the wing tanks are needed. When the ship is closed again with the ballast, it has
  a new hull, so the tanks are made again from it.


WAY 1: THE ZIP (simplest)
  1. Download Stages1to4.zip from the Groups section (Tools and resources, Project Skeleton).
  2. Unzip it where you keep your project work. You get the folder hold_capacity with the ten files.
  3. Run main.py (see "RUN IT" below).


WAY 2: BY HAND, file by file (to see how a project is put together)
  1. Make an empty folder and name it hold_capacity.
       Windows: right click > New > Folder.   macOS: Finder > File > New Folder.   VS Code: File > Open Folder.
  2. Make the ten files in that folder, with exactly these names (lower case, .py at the end):
       main.py, inputs.py, stage1.py, stage2.py, stage3.py, stage4.py, freeboard.py, deadweight.py, make_hull.py,
       KCS_offsets.csv
       In VS Code: the "New File" button in the Explorer, next to the folder name.
       Careful on Windows: Notepad may save "main.py.txt". Show the file extensions, or use VS Code or Spyder.
  3. Fill each file: open its address below in the browser (it shows as plain text), select all, copy, paste into
       your empty file, save. The addresses all start with
           https://raw.githubusercontent.com/L-u-i-s-B-a-t-i-s-t-a/PNSO-2026/main/groups/common/stages1to4/
       and end with the file name:   main.py   inputs.py   stage1.py   stage2.py   stage3.py   stage4.py
       freeboard.py   deadweight.py
       make_hull.py and KCS_offsets.csv are long: SAVE them from the same addresses (right click > Save as, keep
       the name), do not copy and paste them.
  4. Check: the folder holds the ten files and nothing else is needed. Then run main.py.

  Build it in the order of the imports, and test as you go (every stage file also runs alone):
       inputs.py                      (nothing to run: only numbers)
       stage1.py      -> python stage1.py          Stage 1 alone
       make_hull.py + KCS_offsets.csv -> python make_hull.py   the self-test of the hull
       stage2.py      -> python stage2.py          Stage 2 alone, on the Stage 1 ship
       deadweight.py  -> python deadweight.py      the deadweight at the starting power
       stage3.py      -> python stage3.py          Stage 3 alone
       freeboard.py   -> python freeboard.py       the freeboard of a test ship
       stage4.py      -> python stage4.py          Stages 1-3 and Stage 4 for the share s_H of inputs.py
       main.py        -> python main.py            everything, in rounds


RUN IT
  VS Code:   File > Open Folder > hold_capacity; open main.py; the Run button (top right).
  Spyder:    open main.py; Run > Configuration per file > "Execute in the file's folder" (default); Run (F5).
  Terminal:  cd hold_capacity      then      python main.py
  Google Colab: upload the ten files (the folder icon on the left, then the upload button), then run a cell with
             !python main.py
  numpy missing? In a terminal: pip install numpy (in Colab it is already there).
  main.py runs the whole design for 40 candidates (4 versions x 10 shares of containers in the hold, 0.30 to 0.50),
  checks the stability and the freeboard of every ship, and prints the tables; it takes about 30 s.
  SHOW_ROUNDS = True in inputs.py prints every round, the Stage 4 report and the ballast rounds.
  Compare what you get with the CHECK lines at the top of main.py. Same numbers: the project is built right.


IF IT DOES NOT RUN
  ModuleNotFoundError: No module named 'stage1'   main.py is not run from inside the folder, or a file name is wrong
                                                  (Stage1.py, stage1.py.txt, stage 1.py are not stage1.py).
  FileNotFoundError ... KCS_offsets.csv           the csv is missing from the folder (make_hull.py then tries to
                                                  download it once from the course site).
  IndentationError / SyntaxError                  a paste lost its spaces or a line: copy the whole file again.


GROW IT INTO YOUR PROJECT
  Put your brief and your reference-ship values in inputs.py. A new task is a new file in the same folder (for example
  stability.py, propulsion.py, cost.py): its inputs go into inputs.py, and main.py gets one "import" and one call.
  Keep the stage files as they are unless your ship needs a change, and then say what you changed and why.
