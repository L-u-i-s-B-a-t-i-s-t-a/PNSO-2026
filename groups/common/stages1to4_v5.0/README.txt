HOLD-CAPACITY PROJECT, STAGES 1 TO 4 (v5.0): HOW IT IS MADE, HOW TO BUILD IT, HOW TO CHECK IT
Ship and Ocean Systems Design 2026 · T. Santos, L. Batista · project skeleton, Baseline A

The project is one folder with twenty-one files, this README, a CHANGELOG and a folder of checks. Python finds the files of a project because they are in the SAME folder:
"import stage1" in main.py opens stage1.py next to it. main.py needs only numpy; report.py also needs matplotlib for
the figures, and report_doc.py python-docx for the draft report: pip install numpy matplotlib python-docx.

    hold_capacity/
        main.py            the control file: it assembles the stages. This is the file you RUN
        inputs.py          every input, by stage: the file you CHANGE for your ship
        stage1.py          Stage 1: main dimensions from the number of containers
        stage2.py          Stage 2: count the containers in the real hull                         (v4.8)
        stage3.py          Stage 3: close the ship by draught, Holtrop-Mennen power               (v4.8)
        stage4.py          Stage 4: stability, GM, water ballast; GZ; LCG and trim         (v4.13)
        freeboard.py       the freeboard of the closed ship (ICLL, type B)                         (v4.1)
        economics.py       tonnage, voyage, building cost, carbon, RFR and NPV of a ship       (v4.6, v4.7)
        compliance.py      EEDI, CII, emission control area, draught at every port             (NEW, v4.7)
        optimize.py        D6: the sweep, the constraints, the choice of Baseline A          (NEW, v4.11)
        review.py          D2, D3, D5, D7, D8: the reviews of the closed Baseline A    (NEW, v4.12, v4.13)
        references.py      the container-ship fits of Appendix A.3, against Baseline A        (NEW, v4.12)
        report.py          D6, then Baseline A written out: results/ and baseline_A.json      (NEW, v4.15)
        baseline.py        the read-only door to baseline_A.json; variant() for a study       (NEW, v4.15)
        report_doc.py      the draft report of Baseline A, in Word, from results/             (NEW, v4.16)
        deadweight.py      the deadweight: cargo + fuel + stores items; tank volumes          (v4.14)
        electric.py        the electric load at sea, manoeuvring, in port; gensets; PTO      (NEW, v4.14)
        power.py           Holtrop-Mennen on the hull, the propeller, the service power         (NEW, v4.8)
        lng_tank.py        the LNG fuel tank on deck: volume, mass, deck bays taken              (NEW, v4.8)
        make_hull.py       the hull from the KCS parent (the Week 3 file); + C_VP, LCF, BM_L  (v4.12)
        KCS_offsets.csv    the parent hull, read by make_hull.py
        CHANGELOG.txt      what changed in each release, and whether the results moved             (NEW, v4.4)
        checks/
            check_baseline.py    runs main.py and compares it with the reference run                (NEW, v4.4)
            reference_v4.15.txt  what main.py prints with the defaults, as published                (v4.15)

WHAT CHANGED: see CHANGELOG.txt. Each release there says why, which files, and whether the results moved. In the
code, every changed line carries a comment ADDED, ADAPTED or MOVED with its update number.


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
  1. Download Stages1to4_v5.0.zip from the Groups section (Tools and resources, Project Skeleton).
  2. Unzip it where you keep your project work. You get the folder hold_capacity with the twenty-one files, the
     README, the CHANGELOG, the folder checks and baseline_A.json, Baseline A frozen (read it with baseline.py).
  3. Run main.py (see "RUN IT" below).


WAY 2: BY HAND, file by file (to see how a project is put together)
  1. Make an empty folder and name it hold_capacity.
       Windows: right click > New > Folder.   macOS: Finder > File > New Folder.   VS Code: File > Open Folder.
  2. Make the twenty-one files in that folder, with exactly these names (lower case, .py at the end):
       main.py, inputs.py, stage1.py, stage2.py, stage3.py, stage4.py, freeboard.py, economics.py, compliance.py,
       optimize.py, review.py, references.py, electric.py, report.py, baseline.py, report_doc.py,
       deadweight.py, power.py, lng_tank.py, make_hull.py, KCS_offsets.csv
       In VS Code: the "New File" button in the Explorer, next to the folder name.
       Careful on Windows: Notepad may save "main.py.txt". Show the file extensions, or use VS Code or Spyder.
  3. Fill each file: open its address below in the browser (it shows as plain text), select all, copy, paste into
       your empty file, save. The addresses all start with
           https://raw.githubusercontent.com/L-u-i-s-B-a-t-i-s-t-a/PNSO-2026/main/groups/common/stages1to4/
       and end with the file name:   main.py   inputs.py   stage1.py   stage2.py   stage3.py   stage4.py
       freeboard.py   economics.py   compliance.py   optimize.py   review.py   references.py   deadweight.py
       power.py   lng_tank.py   electric.py   report.py   baseline.py   report_doc.py
       make_hull.py and KCS_offsets.csv are long: SAVE them from the same addresses (right click > Save as, keep
       the name), do not copy and paste them.
  4. Check: the folder holds the twenty-one files and nothing else is needed. Then run main.py.
  5. Optional, to check your copy: make a folder checks inside hold_capacity and save into it, from the same
       addresses with checks/ before the name, check_baseline.py and reference_v4.15.txt (see CHECK YOUR COPY).

  Build it in the order of the imports, and test as you go (every stage file also runs alone):
       inputs.py                      (nothing to run: only numbers)
       stage1.py      -> python stage1.py          Stage 1 alone
       make_hull.py + KCS_offsets.csv -> python make_hull.py   the self-test of the hull
       power.py       -> python power.py           Holtrop-Mennen: the self-test, then the Stage 1 ship
       stage2.py      -> python stage2.py          Stage 2 alone, on the Stage 1 ship
       electric.py    -> python electric.py        the electric load of a ship of the voyage model's power
       deadweight.py  -> python deadweight.py      the deadweight at the starting power
       lng_tank.py    -> python lng_tank.py        the LNG tank of that deadweight
       stage3.py      -> python stage3.py          Stage 3 alone
       freeboard.py   -> python freeboard.py       the freeboard of a test ship
       stage4.py      -> python stage4.py          Stages 1-3 and Stage 4 for the share s_H of inputs.py
       economics.py   -> python economics.py       the same ship, closed, then its economics
       compliance.py  -> python compliance.py      the same ship, closed, then its compliance
       main.py        -> python main.py            everything, in rounds
       optimize.py    -> python optimize.py        D6: 640 candidates, the choice of Baseline A (about 15 min)
       references.py  -> python references.py      the Appendix A.3 fits at three deadweights
       review.py      -> python review.py          Baseline A: hull, references, GZ, tanks, weights, trim, electric
       report.py      -> python report.py          D6 and every result file of Baseline A (about 16 min; needs
                                                   matplotlib for the figures: pip install matplotlib)
       report_doc.py  -> python report_doc.py      the draft report in Word from results/ (seconds; needs
                                                   python-docx: pip install python-docx)
       baseline.py    -> python baseline.py        checks baseline_A.json and prints its datasheet


RUN IT
  VS Code:   File > Open Folder > hold_capacity; open main.py; the Run button (top right).
  Spyder:    open main.py; Run > Configuration per file > "Execute in the file's folder" (default); Run (F5).
  Terminal:  cd hold_capacity      then      python main.py
  Google Colab: upload the twenty-one files (the folder icon on the left, then the upload button), then run a cell with
             !python main.py
  numpy missing? In a terminal: pip install numpy (in Colab it is already there).
  main.py runs the whole design for 40 candidates (4 versions x 10 shares of containers in the hold, 0.30 to 0.50),
  checks the stability and the freeboard of every ship, works out the economics of the accepted ones (tonnage,
  building cost, yearly costs, carbon, required freight rate) and their compliance (EEDI, CII, ECA, port draughts),
  and prints the tables; it takes about a minute.
  SHOW_ROUNDS = True in inputs.py prints every round, the Stage 4 report and the ballast rounds.
  Compare what you get with the CHECK lines at the top of main.py. Same numbers: the project is built right.


CHECK YOUR COPY (checks/check_baseline.py)
  python checks/check_baseline.py     (from the folder hold_capacity)
  In Colab, with every file uploaded side by side:  !python check_baseline.py   (it finds main.py beside it)
  It runs main.py and compares what it prints with checks/reference_v4.15.txt, the run of Baseline A as published.
    PASS                  identical, character for character: your copy is complete and unchanged
    PASS by number        only rounding: numbers moved by one unit of their last printed digit (another machine)
    FAIL                  the results differ: it lists the numbers that moved, with the relative difference
  Once you put your own ship in inputs.py the check FAILS, as it should: it compares with Baseline A. Run it before
  you change anything, to know your copy is right; then use it to see what your changes did.


RESULTS AND THE FROZEN BASELINE (report.py, baseline.py; v4.15; the draft report, v4.16; speed-power, v4.17)
  python report.py      runs D6 (640 candidates), closes the chosen Baseline A and writes, in the folder results/,
                        one CSV per deliverable (D1_design_basis, D3_ship_model, D3_weights, D3_power,
                        D3_speed_power, D4_voyage, D4_finance, D5_validation, D6_candidates, D6_pareto, D6_tornado,
                        D7_compliance, D8_hydrostatics, D8_capacity, D8_offsets, D10_datasheet) and six figures
                        (fig_*.png, the speed-power curve among them); then
                        baseline_A.json: everything computed, with its SHA-256. Quote these files in your report.
                        Last, results/Baseline_A_draft_report.docx (report_doc.py): the draft of your report, in
                        the order of the scope sheet, D1 to D10, one heading per STU item: the method in one line
                        with its references, the tables and figures of the run, short sentences with the results,
                        and gaps [in brackets, on a tinted band] for what your group writes: the discussion, and
                        what the program does not give. Edit it in Word; replace each gap and remove its band.
  python report_doc.py  writes the draft report again from results/ and baseline_A.json, in a few seconds (after a
                        change of report_doc.py, or if python-docx was missing when report.py ran).
  python baseline.py    checks that baseline_A.json is the file report.py wrote and prints its datasheet.
  In a specialization:  from baseline import load, variant
                        A = load()                                 the Baseline numbers, read only
                        variant({"N_REEFERS": 300}, "SP03")        Baseline A closed again with an input changed:
                                                                   Baseline, variant and difference, variant_SP03.json
  Never edit baseline_A.json: load() refuses a file whose SHA-256 has changed.


IF IT DOES NOT RUN
  ModuleNotFoundError: No module named 'stage1'   main.py is not run from inside the folder, or a file name is wrong
                                                  (Stage1.py, stage1.py.txt, stage 1.py are not stage1.py).
  FileNotFoundError ... KCS_offsets.csv           the csv is missing from the folder (make_hull.py then tries to
                                                  download it once from the course site).
  IndentationError / SyntaxError                  a paste lost its spaces or a line: copy the whole file again.


GROW IT INTO YOUR PROJECT
  Put your brief and your reference-ship values in inputs.py. A new task is a new file in the same folder (for example
  propulsion.py): its inputs go into inputs.py, and main.py gets one "import" and one call.
  Keep the stage files as they are unless your ship needs a change, and then say what you changed and why.
