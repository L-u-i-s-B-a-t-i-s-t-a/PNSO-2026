HOLD-CAPACITY PROJECT, WITH STAGE 4 (STABILITY): HOW TO MAKE THE PROJECT BY HAND
Ship and Ocean Systems Design 2026 · T. Santos, L. Batista · project skeleton, Baseline A

The project is one folder with ten files. Python finds the files of a project because they are in the SAME folder:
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

    WHAT IS NEW AGAINST THE STAGES 1-3 SKELETON
        stage1.py, stage2.py, stage3.py, deadweight.py, make_hull.py, KCS_offsets.csv: unchanged.
        inputs.py: the same, with two blocks added at the end (STAGE 4. STABILITY and STAGE 4. FREEBOARD).
        main.py: the same Stages 1-3 loop (now the function close_share), then Stage 4: the ballast goes into the
                 deadweight and the ship is closed again until the ballast settles; then the freeboard; two tables.
        stage4.py, freeboard.py: new. CHANGES.txt lists every change.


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
  main.py runs the whole design for 10 shares of containers in the hold (0.30 to 0.50), checks the stability of every
  ship, and prints two tables (Stages 1-3, then Stage 4); it takes about 20 s.
  SHOW_ROUNDS = True in inputs.py prints every round, the Stage 4 report and the ballast rounds. Compare what you get with the CHECK lines at the top of main.py. Same numbers: the project is built right.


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
