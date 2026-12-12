// groups.js: the Ship Design Project data shared by the Groups section (index.html) and the group pages (group.html).
// To publish a file: put it in the folder shown and set released: true. Nothing else changes.

// PROJECT_REFS: links, documents and information for all groups (Groups tab, "Links and information from the instructor").
// file: a site path (groups/common/...) or a web link (https://...); leave it out for an information-only item.
// released: true to show the link; general: true also lists it in the Bibliography.
var PROJECT_REFS = [
  { d: "2026-11-12", t: "Planning (advised)", note: "Not a deliverable, but agree an approach and a fair split of tasks in your group; you may discuss it with the instructor." },
  { d: "2026-11-12", t: "0.3 Report Template", file: "groups/common/0.3_Report_Template.pdf", note: "the template of your project report", released: false }
];

// SP_RESOURCES: tools and resources for all groups, shown in the Groups section (Tools and resources) only; hidden: true keeps an entry off the site; stamp: "..." writes a stamp across its items, which stay clickable.
var SP_RESOURCES = [
  { id: "skeleton", t: "Project Skeleton (Baseline A)",
    x: "A ready-to-run start for your design program, set to the Baseline A brief. Run main.py first, then make it your ship. Items 2 to 4: version 5.1, the whole Baseline A program, with Baseline A frozen in baseline_A.json (see the README).",
    items: [
      { k: "1 · Download", t: "Project folder · hold_capacity (zip)", file: "groups/common/hold_capacity.zip?v=20261128-2020", note: "unzip and run python main.py", released: true },
      { k: "or · By hand", t: "README · build and run it by hand", file: "groups/common/hold_capacity/README.txt?v=20261128-2020", note: "file by file", released: true },
      { k: "2 · Download", t: "Project folder v5.1 · Stages1to4_v5.1.zip", file: "groups/common/Stages1to4_v5.1.zip?v=20261205-v51", note: "unzip and run python main.py", released: true },
      { k: "3 · Read", t: "README v5.1 · how to read, build, run and check it", file: "groups/common/stages1to4_v5.1/README.txt?v=20261205-v51", note: "read it first", released: true },
      { k: "4 · Read", t: "CHANGELOG · what changed since v4.3", file: "groups/common/stages1to4_v5.1/CHANGELOG.txt?v=20261205-v51", note: "release notes", released: true }
    ] },
  { id: "lackenby", t: "Lackenby Shift and Stretch",
    x: "Reshaping a parent hull to a new CP and LCB, then scaling it. Prepares Demo 8 and D8.",
    items: [
      { k: "1 · Watch", t: "Animation · Lackenby shift and stretch", file: "resources/hull_form/Lackenby_Animation.html", note: "3 min", released: true },
      { k: "2 · Calculate", t: "Workbook · by hand (Excel)", file: "resources/hull_form/Lackenby_Hand_Calculation.xlsx", note: "every number", released: true }
    ] },
  { id: "hull", stamp: "Under development", t: "Hull Form from a Parent (Demo 8)",
    x: "Optional: your hull from the KCS parent, for D8. Read first, then run the notebook.",
    items: [
      { k: "1 · Read", t: "Reading · Hull Form Variation from a Parent", file: "resources/hull_form/Reading_Hull_Form_Variation_from_a_Parent.pdf", note: "two worked examples", released: true },
      { k: "2 · Guide", t: "User Guide · Demo 8 Hull Generator", file: "resources/hull_form/User_Guide_Demo8_Hull_Generator.pdf", note: "how to use the notebook", released: true },
      { k: "3 · Run", t: "Demo 8 · Hull Form Variation from a Parent (notebook)", file: "https://colab.research.google.com/github/L-u-i-s-B-a-t-i-s-t-a/PNSO-2026/blob/main/notebooks/Demo8_Hull_Form_Variation_Lackenby.ipynb", note: "opens in Google Colab", released: true }
    ] },
  { id: "propulsion", t: "Propulsion: Logarithms and the Power Law",
    x: "The slope n of a log-log plot and the resistance power law. Extended reading.",
    items: [
      { k: "1 · Watch", t: "Video · Logarithms and the slope n", file: "week3/Logs_and_Slope_narrated.mp4", note: "7 min", released: true },
      { k: "2 · Watch", t: "Animation · Propulsion, Steps 1 to 3", file: "week3/Propulsion_Steps_1-3_Animation.html", note: "step by step", released: false },
      { k: "3 · Watch", t: "Video · Propulsion, Steps 1 to 3", file: "week3/Propulsion_Steps_1-3_narrated.mp4", note: "6 min", released: false },
      { k: "4 · Play", t: "Narrated animation · Propulsion, Steps 1 to 3", file: "week3/Propulsion_Steps_1-3_Narrated.html", note: "interactive, 6 min", released: true }
    ] },
  { id: "gasfuel", t: "LNG Gas Fuel System: a worked example",
    x: "One-page schematic of the gas fuel system of an LNG-fuelled ship (WinGD 6X62DF-2.1, two type C tanks on open deck). A worked example, not Baseline A. Useful for SP10, SP12 and the machinery of D7.",
    items: [
      { k: "Read", t: "Schematic · bunkering, TCS, fuel preparation, GVU, vent mast, N2 purge, ventilation, crankcase vent", file: "resources/gas_fuel_system/Gas_Fuel_System_Schematic_6X62DF.html", note: "web page, with a line key and system notes", released: true }
    ] },
  { id: "python", t: "Python for AI: a beginner course (optional)",
    x: "Optional, from zero, at your own pace.",
    items: [
      { k: "Course", t: "Python for AI Beginner Course (Datalumina)", file: "https://python.datalumina.com/", note: "course site", released: true },
      { k: "Video", t: "Python for AI, Full Beginner Course (Dave Ebbelaar, YouTube)", file: "https://www.youtube.com/watch?v=ygXn5nV5qFc", note: "over 5 hours, with chapters", released: true }
    ] }
];

// GROUPS: members (student numbers), Baseline, specializations, the three instructor inputs and the instructor's notes.
// notes: newest first, { d: "YYYY-MM-DD", t: "title", x: "text", file: "groups/G1/....pdf" (optional), general: true (also add the file to PROJECT_REFS) }
var GROUPS = {
  "G1": {
    "ids": [
      "106238",
      "107304",
      "106645"
    ],
    "baseline": "B",
    "sps": [
      "SP01 Longitudinal Strength",
      "SP02 Propulsion Matching"
    ],
    "inputs": [
      {
        "t": "0.5 Project Scope Sheet",
        "x": "your deliverables, studies and drawings, and specializations",
        "file": "groups/G1/0.5_Project_Scope_Sheet_G1.pdf?v=20261126-2105",
        "released": true,
        "fresh": true
      },
      {
        "t": "0.4 Datasheet Template",
        "x": "the one-page A4 datasheet of your ship, part of D10",
        "file": "groups/G1/0.4_Datasheet_Template_G1.pdf",
        "released": false
      },
      {
        "t": "Hold capacity program for the Azores Feeder, Stages 1, 2 and 3 in one file",
        "x": "the Baseline B version of the hold-capacity program: main dimensions, container count in the real hull, closing by draught, with two separate sizings for you to work out (electric: the battery; fuel: gensets and MGO for the transit to the mainland). Needs make_hull.py and the KCS offsets (Tools and resources, Hull Form from a Parent). Read the CHECK and TRY lines at the top",
        "file": "groups/G1/Hold_Capacity_B_Stages_1_2_3.py",
        "released": true
      },
      {
        "t": "Azores Feeder, high-level arrangement: profile and top view",
        "x": "an example of a first arrangement for 130 TEU, drawn on the 86 m ship of the program above. The hull holds 42 TEU below deck and 88 stand on deck. Two cranes (about 45 t each, assumed) reach every container, the battery containers stand aft and the gensets are forward. It is a starting point built on assumed values, not a solution: the stability does not close as drawn, and the program shows why",
        "file": "groups/G1/Baseline_B_Arrangement_Profile_and_Top_View.png?v=20261122-1930",
        "released": true
      },
      {
        "t": "Animation of the hold-capacity program, from the inputs to the displacement equation",
        "x": "a step-by-step walk through the program above, with the real lines of code beside the numbers of the default run: the two sizings, Stage 1, the count in the hull, the draught loop until the weight equals the displacement, the GM check and the rounds. It has a narrated voice (press Play); open it in a browser. The values are those of the program with its assumed inputs",
        "file": "groups/G1/Baseline_B_Program_Animation.html?v=20261122-2120",
        "released": true
      },
      {
        "t": "Stage 3 draught loop of the program above, narrated (10 min)",
        "x": "the same level of detail as the Baseline A video: one pass in detail, a loop that does not converge, a loop that converges (two passes, with the batteries settled), a bad start, and MOVED with the roll back to the hull, all over the real lines of Stage 3 with the loop indices i (passes) and j (repeats). At the end, what is different from Baseline A because this ship is more a one-off than a type: the computed deadweight, the electric plant and the two sizings, the cranes, the calibrated C_N, the battery condition in the stop test, the GM check and the light condition. Press Play; open it in a browser",
        "file": "groups/G1/Baseline_B_Stage3_Draught_Loop_Animation.html?v=20261123-0120",
        "released": true
      },
      {
        "t": "First approach with figures: concept spreadsheet of a 154 TEU electric feeder (Excel)",
        "x": "a first approach in numbers, not a solution: the containers bay by bay with the battery bay and the crane, the length built up bay by bay, the main dimensions and the weight balance, the Holtrop–Mennen power at 7 to 15 kn, and the round voyage PV – Flores – Faial – Velas – PV at 7 kn with the energy at sea and in port against the battery on board. Blue cells are inputs; the Notes sheet lists what to check before you use any figure",
        "file": "groups/G1/Baseline_B_First_Approach_Feeder_TS_2511.xlsx",
        "released": true,
        "fresh": true
      },
      {
        "t": "Baseline B program, version B1.3 · Baseline_B_v1.3.zip",
        "x": "the whole Baseline B program, built on the Baseline A program (Stages1to4 v5.1): the same files, loop and design(x), with your ship: the battery stack amidships, two centreline cranes, two deck bays aft over the machinery space and the thruster room, the azimuth thrusters at the transom. Stages 1 to 4, the week, costs and rules, the D6 choice of the least battery that completes both loops in one week, Baseline B frozen in baseline_B.json, and report_doc.py, which writes the draft of your report in Word, in the order of your scope sheet. Unzip and run python main.py; read the README first",
        "file": "groups/G1/Baseline_B_v1.3.zip?v=20261208-b13",
        "released": true,
        "fresh": true
      },
      {
        "t": "README B1.3 · how to read, build, run and check the Baseline B program",
        "x": "the files, the arrangement the program builds, the order to read the code, the findings to read before using the numbers, Baseline B, and the by-hand route file by file (every file is also in groups/G1/baseline_B_v1.3/)",
        "file": "groups/G1/baseline_B_v1.3/README.txt?v=20261208-b13",
        "released": true,
        "fresh": true
      },
      {
        "t": "CHANGELOG B1.3 · what is different from Baseline A, and from B1.1",
        "x": "release notes: file by file, what changed from the Baseline A program, and the results",
        "file": "groups/G1/baseline_B_v1.3/CHANGELOG.txt?v=20261208-b13",
        "released": true,
        "fresh": true
      },
      {
        "t": "Baseline B B1.3, simplified general arrangement",
        "x": "profile, main deck and a section through the battery stack of Baseline B, drawn by the program: the two deck bays aft, the cranes with their reach, the battery stack with the containers loaded, the freeboard",
        "file": "groups/G1/Baseline_B_B1.3_simplified_GA.png?v=20261208-b13",
        "released": true,
        "fresh": true
      },
      {
        "t": "Baseline B B1.3, draft report (Word)",
        "x": "the draft report that report_doc.py writes from the B1.3 run, in the order of your scope sheet, D1 to D10: the methods, the tables and figures of Baseline B, and gaps on tinted bands for what your group writes. The same file results/Baseline_B_draft_report.docx that python report.py gives you",
        "file": "groups/G1/Baseline_B_B1.3_draft_report.docx?v=20261208-b13",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP01 Video: the logic, the concepts, and how to use the program (10.5 min, narrated)",
        "x": "where SP01 sits in the project and what it changes; the concepts (the ship as a floating beam, hogging and sagging, shear and moment, wave loads, section modulus and stress, permissible stress, local and hull-girder strength, the allowable envelopes); then the program step by step: the first run, the results item by item, your own section in my_section.xlsx, my_inputs.py, the report and what to deliver",
        "file": "groups/common/sp01/SP01_How_To_narrated.mp4",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP01 Longitudinal Strength, program v1.3 (zip)",
        "x": "SP01 on Baseline B by the BV rules NR467 (July 2026) and NR615. Any Python 3.10 to 3.14 (Anaconda too). Unzip into a new folder; then double-click baseline_B/RUN_SP01_Windows.bat (Mac: open baseline_B/run_sp01.py with IDLE and press F5). The first time it prepares itself (a few minutes, internet needed), then your draft report D9_SP01 opens. Design your own midship section in specializations/my_section.xlsx and run again: every member you give is checked. v1.3 (9 Dec): runs with any Python 3.10-3.14 and its own package versions (Anaconda's numpy error fixed); the results are unchanged. Read the README first",
        "file": "groups/G1/Baseline_B_SP01_v1.3.zip?v=20261209-sp01",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP01 program, README (how to run it)",
        "x": "the five steps: Python 3.12, double-click, your results, your section in my_section.xlsx, your spacings and steels in my_inputs.py",
        "file": "groups/G1/Baseline_B_SP01_v1.3_README.txt?v=20261209-sp01",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP02 Student guide (Baseline B): your role, the checks and the steps",
        "x": "read it first: your role in the project, the program and my_design.py, the method, every check with its criterion, and the steps to the delivery",
        "file": "groups/common/sp02B/SP02_B_Guide.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP02 Video (Baseline B): the logic, the concepts, and how to use the program (6.5 min, narrated)",
        "x": "your role; where SP02 sits; the concepts (resistance and margins, the B-series propeller, the electric chain, the motor diagram, the genset for the 7 kn transit, the battery); then the program and your design in my_design.py, step by step",
        "file": "groups/common/sp02B/SP02_B_How_To_narrated.mp4?v=20261209-sp02b",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP02 Propulsion Matching, Baseline B, program v1.0 (zip)",
        "x": "SP02 on Baseline B: Holtrop-Mennen, Wageningen B-series for the two azimuth units, the electric motors on their diagram, the genset for the 7 kn transit, the battery, the shafts; checks your design from my_design.py and writes your draft report D9_SP02. Any Python 3.10 to 3.14 (Anaconda too). Unzip into a NEW folder (it carries its own Baseline B program), then double-click baseline_B/RUN_SP02_Windows.bat (Mac: open run_sp02.py with IDLE and press F5). Read the README first",
        "file": "groups/G1/Baseline_B_SP02_v1.0.zip?v=20261209-sp02b",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP02 program, README (how to run it)",
        "x": "quick start, how to run it, your results, your design in my_design.py, your inputs",
        "file": "groups/G1/Baseline_B_SP02_v1.0_README.txt?v=20261209-sp02b",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Student guide (Baseline B): your role, the checks and the steps",
        "x": "read it first: your role in the project, your two tools (the loading computer and the program's results), what you will find on Baseline B, every check with its criterion, and the steps to the delivery",
        "file": "groups/common/sp07B/SP07_B_Guide.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Video (Baseline B): the logic, the concepts, and how to use the loading computer (4.9 min, narrated)",
        "x": "your role; the method; the concepts (KG, GM and free surface, the righting curve, the IS Code criteria, Baseline B's conditions, the hull girder in still water, the tanks and the ballast water); then the loading computer step by step: why the fore peak, heavier boxes on deck, the ballast departure",
        "file": "groups/common/sp07B/SP07_B_How_To_narrated.mp4?v=20261209-sp07B",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Loading Computer, Baseline B: conditions, ballast, GZ and the IS Code (web page)",
        "x": "nothing to install: set the containers, the battery containers, the stores and every ballast tank of the six conditions; the page floats the ship with trim, draws the GZ curve, checks every IS Code 2008 criterion, the draughts and the still-water strength, and exports each condition as a CSV file for your report. Same equations and data as the SP07 program. New: the button Load my ship floats your own ship",
        "file": "groups/common/sp07B/SP07_Loading_Computer_Baseline_B.html?v=20261211-plug",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Ship Plug: put your own ship in the Loading Computer (guide)",
        "x": "four steps, about five minutes: copy one folder into your program, double-click one file, and press Load my ship on the Loading Computer. The page then floats the ship your own program closes. Limit: a hull drawn freely in SP05 cannot be loaded yet",
        "file": "groups/common/sp07B/SP07_Ship_Plug_Guide_B.html?v=20261211-report",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Ship Plug, Baseline B (zip)",
        "x": "the folder to copy into your program folder: a launcher that closes your ship with your own inputs.py and writes my_ship.json for the Loading Computer. New in v1.1: a second launcher writes your SP07 report (tables, figures, D9_SP07_draft.docx and a one-page verdict) for the same ship. Needs Python 3.10 to 3.14 (it makes its own environment); nothing else to install",
        "file": "groups/common/sp07B/SP07_Ship_Plug_B_v1.1.zip?v=20261211-report",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 results of the program on Baseline B (zip)",
        "x": "the SP07 program run by us on Baseline B: the tables of STU-SP07.1 to .7 (consumables, tanks, conditions, ballast plan, strength, IS criteria, ballast water), the figures, the assumed inputs and your draft report D9_SP07_draft.docx. Nothing to install",
        "file": "groups/common/sp07B/SP07_Baseline_B_results.zip?v=20261209-sp07B",
        "released": true,
        "fresh": true
      }
    ],
    "notes": [
      {
        "d": "2026-11-26",
        "t": "Project Scope Sheet, Rev. 1",
        "x": "Your scope sheet has a new revision, Rev. 1 of 26-11-2026: A. operating speed 7 knots; B. azimuth propellers; C. open-top configuration for the electrical containers. Where the deliverables of the sheet say otherwise, Rev. 1 applies. A first approach with figures is also on this page: a concept spreadsheet of a 154 TEU electric feeder at 7 knots (Input 7).",
        "file": "groups/G1/0.5_Project_Scope_Sheet_G1.pdf?v=20261126-2105"
      }
    ]
  },
  "G2": {
    "ids": [
      "120960",
      "120562",
      "120565"
    ],
    "baseline": "A",
    "sps": [
      "SP10 Emissions",
      "SP12 Alternative Fuel"
    ],
    "inputs": [
      {
        "t": "0.5 Project Scope Sheet",
        "x": "your deliverables, studies and drawings, and specializations",
        "file": "groups/G2/0.5_Project_Scope_Sheet_G2.pdf?v=20261113-0915",
        "released": true
      },
      {
        "t": "0.4 Datasheet Template",
        "x": "the one-page A4 datasheet of your ship, part of D10",
        "file": "groups/G2/0.4_Datasheet_Template_G2.pdf",
        "released": false
      },
      {
        "t": "SP10 EEDI of Baseline A: the rule, the numbers, and what makes it pass",
        "x": "how the program computes the EEDI (MEPC.364(79)): capacity at the summer load draught, V_ref at the capacity condition; Baseline A v5.4 numbers (attained 18.49 against 19.38 required, 4.6 % margin, corrected 9 Dec), what keeps it under, what a different assigned draught does, and a calculator and a recipe to put your own design in",
        "file": "groups/common/sp10/EEDI_Baseline_A_note.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP10 Student guide: the rules from global to the container ship, the draught question, the eight steps",
        "x": "read it first: from MARPOL Annex VI to the container ship, the formula term by term, deadweight and the summer load line, what you find on Baseline A, the eight steps to run the Explorer, what to deliver",
        "file": "groups/common/sp10/SP10_Guide.html?v=20261210-sp10",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP10 Video: the EEDI, deadweight and the summer load line, the phases, and the Explorer (14.3 min, narrated)",
        "x": "three ideas before the EEDI, where it sits among the IMO and EU rules, the formula term by term, four slides on deadweight and the load line (three waterlines, what is inside the deadweight, which draught, what the assigned draught does), V_ref, the phases, the hand calculation, the sensitivity and the eight steps",
        "file": "groups/common/sp10/SP10_How_To_narrated.mp4?v=20261210-sp10b",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP10 EEDI Explorer: the rule term by term, the required line by phase, the sensitivity (web page)",
        "x": "nothing to install: give it your MCR, DWT, shaft generator, V_ref and fuel numbers; it gives the attained and required EEDI with every term, the required lines of Phases 0 to 3, the sensitivity of each input, and exports your numbers as a CSV file",
        "file": "groups/common/sp10/SP10_EEDI_Explorer_Baseline_A.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP10 results of the program on Baseline A (zip)",
        "x": "the SP10 program run by us on Baseline A: fuel and emissions per mode, FuelEU, the EEDI and CII, the ECA, the options, the assumed inputs and your draft report D9_SP10_draft.docx",
        "file": "groups/common/sp10/SP10_Baseline_A_results.zip?v=20261210-sp10",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP12 Student guide: your role, the IGF checks, the eight steps and the deliverables",
        "x": "read it first: what SP12 decides (how much LNG, which tank, at what pressure), your tools, what you find on Baseline A, the checks with their criteria, the eight steps to run the Explorer, what to deliver",
        "file": "groups/common/sp12/SP12_Guide.html?v=20261209-sp12",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP12 Video: the logic, the concepts, and how to use the LNG Explorer (8.1 min, narrated)",
        "x": "three things to know about LNG storage, the eight steps, your role; the loading limit of IGF 6.8.1, the holding time of 6.9.1.1, the four tank types, the IGF checks and the hazardous zones; then the Explorer step by step",
        "file": "groups/common/sp12/SP12_How_To_narrated.mp4?v=20261209-sp12b",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP12 LNG Storage Explorer: loading limit, tank size, holding time, four tanks, IGF checks (web page)",
        "x": "nothing to install: give your LNG tank its numbers (fuel on board, boil-off, pressures, type and place); the page gives the loading limit, the volume and TEU lost, the holding time, the four tank types compared, the IGF checks each with its number, and a deck plan with the hazardous zones",
        "file": "groups/common/sp12/SP12_LNG_Explorer_Baseline_A.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP12 results of the program on Baseline A (zip)",
        "x": "the SP12 program run by us on Baseline A: the tables of STU-SP12.1 to .3, the properties of liquid methane, the zones table, the figures, the assumed inputs and your draft report D9_SP12_draft.docx",
        "file": "groups/common/sp12/SP12_Baseline_A_results.zip?v=20261209-sp12",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP12 Reference: gas fuel system schematic of an LNG-fuelled ship (web page)",
        "x": "a worked example, not Baseline A: a WinGD 6X62DF-2.1 with two type C LNG tanks on open deck. Bunkering, the tank connection spaces, the fuel preparation room with its methanol-water heating loop, the GVU and gas rail, the LNG vent mast, nitrogen purging, ventilation and the crankcase vent, with a line key and a note on each system",
        "file": "resources/gas_fuel_system/Gas_Fuel_System_Schematic_6X62DF.html",
        "released": true,
        "fresh": true
      }
    ],
    "notes": []
  },
  "G3": {
    "ids": [
      "116025",
      "116366",
      "116084"
    ],
    "baseline": "A",
    "sps": [
      "SP01 Longitudinal Strength",
      "SP07 Stability"
    ],
    "inputs": [
      {
        "t": "0.5 Project Scope Sheet",
        "x": "your deliverables, studies and drawings, and specializations",
        "file": "groups/G3/0.5_Project_Scope_Sheet_G3.pdf?v=20261113-0915",
        "released": true
      },
      {
        "t": "0.4 Datasheet Template",
        "x": "the one-page A4 datasheet of your ship, part of D10",
        "file": "groups/G3/0.4_Datasheet_Template_G3.pdf",
        "released": false
      },
      {
        "t": "SP01 Video: the logic, the concepts, and how to use the program (10.5 min, narrated)",
        "x": "where SP01 sits in the project and what it changes; the concepts (the ship as a floating beam, hogging and sagging, shear and moment, wave loads, section modulus and stress, permissible stress, local and hull-girder strength, the allowable envelopes); then the program step by step: the first run, the results item by item, your own section in my_section.xlsx, my_inputs.py, the report and what to deliver",
        "file": "groups/common/sp01/SP01_How_To_narrated.mp4",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP01 Longitudinal Strength, program v1.2 (zip)",
        "x": "SP01 on Baseline A by the BV rules NR467 (July 2026) and NR615. Any Python 3.10 to 3.14 (Anaconda too). First set the double bottom h_DB = B/20 in inputs.py (our email of 8 Dec). Unzip and copy the folder specializations into your program folder hold_capacity, beside main.py (over the old one: keep your my_section.xlsx and my_inputs.py); then double-click RUN_SP01_Windows.bat (Mac: open run_sp01.py with IDLE and press F5). v1.2 (9 Dec): my_section.xlsx shows and keeps the program's as-built thicknesses (hull-girder addition included), and plates up to 60 mm; the results without your entries are unchanged. Read the README first",
        "file": "groups/G3/Baseline_A_SP01_v1.2.zip?v=20261209-sp01v12",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP01 patch v1.1 to v1.2 (optional, zip)",
        "x": "instead of the complete v1.2: five files to copy into hold_capacity/specializations/_compiled, replacing those of the same name; read README_PATCH.txt inside",
        "file": "groups/G3/Baseline_A_SP01_patch_v1.1_to_v1.2.zip?v=20261209-sp01v12",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP01 program, README (how to run it)",
        "x": "the seven steps: Python, the double bottom, where to put the folder, how to run it, your results, your section in my_section.xlsx, your spacings and steels in my_inputs.py",
        "file": "groups/G3/Baseline_A_SP01_v1.2_README.txt?v=20261209-sp01v12",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Student guide: your role, the checks and the steps",
        "x": "read it first: your role in the project, your two tools (the loading computer and the program's results), what you will find on Baseline A, every check with its criterion, and the steps to the delivery",
        "file": "groups/common/sp07/SP07_Guide.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Video: the logic, the concepts, and how to use the loading computer (8.7 min, narrated)",
        "x": "your role; where SP07 sits; the concepts (KG, GM and free surface, the righting curve, the IS Code criteria, the weather criterion, the ballast dilemma, the hull girder in still water, the tanks and the ballast water); then the loading computer step by step, with two remedies tried on the design departure",
        "file": "groups/common/sp07/SP07_How_To_narrated.mp4?v=20261209-sp07b",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Loading Computer: conditions, ballast, GZ and the IS Code (web page)",
        "x": "design here, nothing to install: set the containers, the consumables and every ballast tank of the six conditions; the page floats the ship with trim, draws the GZ curve, checks every IS Code 2008 criterion, the draughts and the still-water strength, and exports each condition as a CSV file for your report. Same equations and data as the SP07 program. New: the button Load my ship floats your own ship",
        "file": "groups/common/sp07/SP07_Loading_Computer_Baseline_A.html?v=20261211-plug",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Ship Plug: put your own ship in the Loading Computer (guide)",
        "x": "four steps, about five minutes: copy one folder into your program, double-click one file, and press Load my ship on the Loading Computer. The page then floats the ship your own program closes. Limit: a hull drawn freely in SP05 cannot be loaded yet",
        "file": "groups/common/sp07/SP07_Ship_Plug_Guide_A.html?v=20261211-report",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Ship Plug, Baseline A (zip)",
        "x": "the folder to copy into your program folder: a launcher that closes your ship with your own inputs.py and writes my_ship.json for the Loading Computer. New in v1.1: a second launcher writes your SP07 report (tables, figures, D9_SP07_draft.docx and a one-page verdict) for the same ship. Needs Python 3.10 to 3.14 (it makes its own environment); nothing else to install",
        "file": "groups/common/sp07/SP07_Ship_Plug_A_v1.1.zip?v=20261211-report",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 results of the program on Baseline A (zip)",
        "x": "the SP07 program run by us on Baseline A: the tables of STU-SP07.1 to .7 (consumables, tanks, conditions, ballast plan, strength, IS criteria, ballast water), the figures, the assumed inputs and your draft report D9_SP07_draft.docx. Nothing to install",
        "file": "groups/common/sp07/SP07_Baseline_A_results.zip?v=20261209-sp07b",
        "released": true,
        "fresh": true
      }
    ],
    "notes": []
  },
  "G4": {
    "ids": [
      "96720",
      "105343",
      "121344"
    ],
    "baseline": "A",
    "sps": [
      "SP05 Parametric Hull",
      "SP11 Neural Network Surrogate Model"
    ],
    "inputs": [
      {
        "t": "0.5 Project Scope Sheet",
        "x": "your deliverables, studies and drawings, and specializations",
        "file": "groups/G4/0.5_Project_Scope_Sheet_G4.pdf?v=20261113-1025",
        "released": true
      },
      {
        "t": "0.4 Datasheet Template",
        "x": "the one-page A4 datasheet of your ship, part of D10",
        "file": "groups/G4/0.4_Datasheet_Template_G4.pdf",
        "released": false
      },
      {
        "t": "SP05 Student guide: your role, the method, the range and the steps",
        "x": "read it first: what SP05 is for, your two tools (the Hull Explorer and the program's results), the method (Lackenby shift of the KCS), the validity range including the LCB, what you will find on Baseline A, and the steps to the delivery",
        "file": "groups/common/sp05/SP05_Guide.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP05 Video: the logic, the method and how to use the Hull Explorer (5.1 min, narrated)",
        "x": "the method (Lackenby shift of the KCS to your C_B and LCB, then the stretch to L, B, T, D), its validity range, the Holtrop-Mennen power against the KCS model test, and the Hull Explorer step by step",
        "file": "groups/common/sp05/SP05_How_To_narrated.mp4?v=20261209-sp05",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP05 Hull Explorer: your own hull, its hydrostatics, power, containers and lines (web page)",
        "x": "nothing to install: give your hull C_B, LCB, L, B, T and D; the page builds it from the KCS and gives the hydrostatics, the Holtrop-Mennen power and an indicative MCR, the containers counted bay by bay (k_U), a flag on every value outside the method's range, the lines and a 3D view against Baseline A, and the offsets as a CSV file for DWG-SP05.1. Same equations as the SP05 program",
        "file": "groups/common/sp05/SP05_Hull_Explorer_Baseline_A.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP05 results of the program on Baseline A (zip)",
        "x": "the SP05 program run by us on Baseline A and on the optimum at LCB -2 %: the tables of STU-SP05.1 to .6, the figures, the assumed inputs and your draft report D9_SP05. Nothing to install",
        "file": "groups/common/sp05/SP05_Baseline_A_results.zip?v=20261209-sp05",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP11 Student guide: your role, the link with your SP05 hull, the steps and the deliverables",
        "x": "read it first: what a surrogate model is for, four ideas in plain words, the eight steps to run it, how your SP05 hull feeds the network and the network feeds D6, your tools, the Excel and Python versions, the questions for your report",
        "file": "groups/common/sp11/SP11_Guide.html?v=20261209-sp11c",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP11 Video: the idea, the link with SP05 and D6, and how to use the Explorer (12.5 min, narrated)",
        "x": "what a surrogate is and why, examples of models, why test rows are hidden, what a neuron does, how it differs from a regression and where the idea comes from, how your SP05 hull feeds the network and the network feeds D6 (optimization), the network, where to trust it, the Explorer step by step, Excel and Python, and a last remark on the same idea in other technologies",
        "file": "groups/common/sp11/SP11_How_To_narrated.mp4?v=20261209-sp11c",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP11 Surrogate Explorer: train a neural network on your own model's results (web page)",
        "x": "nothing to install: a Holtrop-Mennen example dataset or your own CSV; trains a one-hidden-layer network, compares it with a linear and a quadratic regression inside and outside the range, tries 1 to 12 neurons, predicts your design with an out-of-range warning, and exports the dataset, the weights, an Excel workbook for Solver and a Python script",
        "file": "groups/common/sp11/SP11_Surrogate_Explorer_Baseline_A.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP11 results of the program on Baseline A (zip)",
        "x": "the SP11 program run by us on Baseline A: the dataset, the errors of network and regressions, the Baseline A check point, the Excel workbook with trained weights, the parity figure and your draft report D9_SP11_draft.docx. Nothing to install",
        "file": "groups/common/sp11/SP11_Baseline_A_results.zip?v=20261209-sp11",
        "released": true,
        "fresh": true
      }
    ],
    "notes": []
  },
  "G5": {
    "ids": [
      "117328",
      "116303",
      "107276"
    ],
    "baseline": "A",
    "sps": [
      "SP01 Longitudinal Strength",
      "SP07 Stability"
    ],
    "inputs": [
      {
        "t": "0.5 Project Scope Sheet",
        "x": "your deliverables, studies and drawings, and specializations",
        "file": "groups/G5/0.5_Project_Scope_Sheet_G5.pdf?v=20261113-0915",
        "released": true
      },
      {
        "t": "0.4 Datasheet Template",
        "x": "the one-page A4 datasheet of your ship, part of D10",
        "file": "groups/G5/0.4_Datasheet_Template_G5.pdf",
        "released": false
      },
      {
        "t": "SP01 Video: the logic, the concepts, and how to use the program (10.5 min, narrated)",
        "x": "where SP01 sits in the project and what it changes; the concepts (the ship as a floating beam, hogging and sagging, shear and moment, wave loads, section modulus and stress, permissible stress, local and hull-girder strength, the allowable envelopes); then the program step by step: the first run, the results item by item, your own section in my_section.xlsx, my_inputs.py, the report and what to deliver",
        "file": "groups/common/sp01/SP01_How_To_narrated.mp4",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP01 Longitudinal Strength, program v1.2 (zip)",
        "x": "SP01 on Baseline A by the BV rules NR467 (July 2026) and NR615. Any Python 3.10 to 3.14 (Anaconda too). First set the double bottom h_DB = B/20 in inputs.py (our email of 8 Dec). Unzip and copy the folder specializations into your program folder hold_capacity, beside main.py (over the old one: keep your my_section.xlsx and my_inputs.py); then double-click RUN_SP01_Windows.bat (Mac: open run_sp01.py with IDLE and press F5). v1.2 (9 Dec): my_section.xlsx shows and keeps the program's as-built thicknesses (hull-girder addition included), and plates up to 60 mm; the results without your entries are unchanged. Read the README first",
        "file": "groups/G5/Baseline_A_SP01_v1.2.zip?v=20261209-sp01v12",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP01 patch v1.1 to v1.2 (optional, zip)",
        "x": "instead of the complete v1.2: five files to copy into hold_capacity/specializations/_compiled, replacing those of the same name; read README_PATCH.txt inside",
        "file": "groups/G5/Baseline_A_SP01_patch_v1.1_to_v1.2.zip?v=20261209-sp01v12",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP01 program, README (how to run it)",
        "x": "the seven steps: Python, the double bottom, where to put the folder, how to run it, your results, your section in my_section.xlsx, your spacings and steels in my_inputs.py",
        "file": "groups/G5/Baseline_A_SP01_v1.2_README.txt?v=20261209-sp01v12",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Student guide: your role, the checks and the steps",
        "x": "read it first: your role in the project, your two tools (the loading computer and the program's results), what you will find on Baseline A, every check with its criterion, and the steps to the delivery",
        "file": "groups/common/sp07/SP07_Guide.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Video: the logic, the concepts, and how to use the loading computer (8.7 min, narrated)",
        "x": "your role; where SP07 sits; the concepts (KG, GM and free surface, the righting curve, the IS Code criteria, the weather criterion, the ballast dilemma, the hull girder in still water, the tanks and the ballast water); then the loading computer step by step, with two remedies tried on the design departure",
        "file": "groups/common/sp07/SP07_How_To_narrated.mp4?v=20261209-sp07b",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Loading Computer: conditions, ballast, GZ and the IS Code (web page)",
        "x": "design here, nothing to install: set the containers, the consumables and every ballast tank of the six conditions; the page floats the ship with trim, draws the GZ curve, checks every IS Code 2008 criterion, the draughts and the still-water strength, and exports each condition as a CSV file for your report. Same equations and data as the SP07 program. New: the button Load my ship floats your own ship",
        "file": "groups/common/sp07/SP07_Loading_Computer_Baseline_A.html?v=20261211-plug",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Ship Plug: put your own ship in the Loading Computer (guide)",
        "x": "four steps, about five minutes: copy one folder into your program, double-click one file, and press Load my ship on the Loading Computer. The page then floats the ship your own program closes. Limit: a hull drawn freely in SP05 cannot be loaded yet",
        "file": "groups/common/sp07/SP07_Ship_Plug_Guide_A.html?v=20261211-report",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Ship Plug, Baseline A (zip)",
        "x": "the folder to copy into your program folder: a launcher that closes your ship with your own inputs.py and writes my_ship.json for the Loading Computer. New in v1.1: a second launcher writes your SP07 report (tables, figures, D9_SP07_draft.docx and a one-page verdict) for the same ship. Needs Python 3.10 to 3.14 (it makes its own environment); nothing else to install",
        "file": "groups/common/sp07/SP07_Ship_Plug_A_v1.1.zip?v=20261211-report",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 results of the program on Baseline A (zip)",
        "x": "the SP07 program run by us on Baseline A: the tables of STU-SP07.1 to .7 (consumables, tanks, conditions, ballast plan, strength, IS criteria, ballast water), the figures, the assumed inputs and your draft report D9_SP07_draft.docx. Nothing to install",
        "file": "groups/common/sp07/SP07_Baseline_A_results.zip?v=20261209-sp07b",
        "released": true,
        "fresh": true
      }
    ],
    "notes": []
  },
  "G6": {
    "ids": [
      "106053",
      "107234",
      "116330"
    ],
    "baseline": "A",
    "sps": [
      "SP02 Propulsion Matching",
      "SP03 Electrical Load Balance"
    ],
    "inputs": [
      {
        "t": "0.5 Project Scope Sheet",
        "x": "your deliverables, studies and drawings, and specializations",
        "file": "groups/G6/0.5_Project_Scope_Sheet_G6.pdf?v=20261113-0835",
        "released": true
      },
      {
        "t": "0.4 Datasheet Template",
        "x": "the one-page A4 datasheet of your ship, part of D10",
        "file": "groups/G6/0.4_Datasheet_Template_G6.pdf",
        "released": false
      },
      {
        "t": "SP02 Student guide: steps and expectations",
        "x": "read it first: your two tools, the eleven steps from the first run to the delivery, what we expect, and where each STU-SP02 item comes from",
        "file": "groups/common/sp02/SP02_Guide.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP02 Video: the logic, the concepts, and how to use the explorer (15 min, narrated)",
        "x": "your role in the project; where SP02 sits and what it changes; the concepts (wake and thrust deduction, the open-water diagram, diameter, cavitation, the engine layout diagram, the margins, light and heavy propellers, gas mode and PTO); then the whole process, step by step: the first run of the program, every control of the explorer (margins, propeller, engine, gear, your own engine with its load diagram, your own ship), Copy my design, the second run, your report and what to deliver",
        "file": "groups/common/sp02/SP02_How_To_narrated.mp4?v=20261209-c",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP02 Explorer: hull, propeller and engine matched (web page)",
        "x": "design here: move the margins, the propeller and the engine and watch the operating point on the engine's layout diagram, with the checks in diesel and gas mode, the efficiencies, the definitions of every term and 8 guided questions. Add your own engine from a maker's project guide (with its load-diagram points) or your own ship (paste SP02_1_resistance.csv); then Copy my design into my_design.py",
        "file": "groups/common/sp02/SP02_Explorer_Baseline_A.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP02 Propulsion Matching, program v1.0 (zip)",
        "x": "SP02 on Baseline A: Holtrop-Mennen, Wageningen B-series, Klein Woud and Stapersma margins, engine layout diagram, PTO/PTI, shaft and rudder sizing; checks your design from my_design.py and writes your draft report D9_SP02. Any Python 3.10 to 3.14 (Anaconda too). Copy the folder specializations into your program folder hold_capacity (with h_DB = 1.35), then double-click RUN_SP02_Windows.bat (Mac: open run_sp02.py with IDLE and press F5). Read the README first",
        "file": "groups/G6/Baseline_A_SP02_v1.0.zip?v=20261209-sp02",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP02 program, README (how to run it)",
        "x": "quick start, where to put the folder, how to run it, your results, the design loop with the explorer, your inputs",
        "file": "groups/G6/Baseline_A_SP02_v1.0_README.txt?v=20261209-sp02",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP03 Student guide: the method, the checks and the steps",
        "x": "read it first: your role, your two tools (the workbook my_loads.xlsx and the program), the method of Sarrico (2020) with its benchmark, every check with its criterion, and the steps from the first run to the delivery",
        "file": "groups/common/sp03/SP03_Guide.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP03 Video: the logic, the concepts, and how to use the workbook and the program (9 min, narrated)",
        "x": "your role in the project; where SP03 sits; the concepts (operating conditions, load factor and simultaneity per group and condition, the power of each consumer, the genset loading window, one set stopped, the shaft generator shared with SP02, the emergency source, the one-line diagram); then the workbook sheets loads, groups and plant with its live check, an example that fails, the checks and your report",
        "file": "groups/common/sp03/SP03_How_To_narrated.mp4?v=20261209-sp03",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP03 Electrical Load Balance, program v1.0 (zip)",
        "x": "SP03 on Baseline A: the load balance in four conditions (Sarrico 2020: twelve groups, simultaneity per condition), the generator plant with one set stopped (SOLAS II-1/41), the emergency source (SOLAS II-1/43), the PTO load shared with SP02; writes my_loads.xlsx at the first run (then yours) and your draft report D9_SP03. Any Python 3.10 to 3.14. Copy the folder specializations into hold_capacity beside the SP02 files, then double-click RUN_SP03_Windows.bat (Mac: open run_sp03.py with IDLE and press F5). Read the README first",
        "file": "groups/G6/Baseline_A_SP03_v1.0.zip?v=20261209-sp03",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP03 program, README (how to run it)",
        "x": "quick start, where to put the folder, how to run it, the workbook my_loads.xlsx, your results, your inputs",
        "file": "groups/G6/Baseline_A_SP03_v1.0_README.txt?v=20261209-sp03",
        "released": true,
        "fresh": true
      }
    ],
    "notes": []
  },
  "G7": {
    "ids": [
      "116316",
      "106140",
      "76941"
    ],
    "baseline": "A",
    "sps": [
      "SP05 Parametric Hull",
      "SP07 Stability"
    ],
    "inputs": [
      {
        "t": "0.5 Project Scope Sheet",
        "x": "your deliverables, studies and drawings, and specializations",
        "file": "groups/G7/0.5_Project_Scope_Sheet_G7.pdf?v=20261113-0015",
        "released": true
      },
      {
        "t": "0.4 Datasheet Template",
        "x": "the one-page A4 datasheet of your ship, part of D10",
        "file": "groups/G7/0.4_Datasheet_Template_G7.pdf",
        "released": false
      },
      {
        "t": "SP07 Student guide: your role, the checks and the steps",
        "x": "read it first: your role in the project, your two tools (the loading computer and the program's results), what you will find on Baseline A, every check with its criterion, and the steps to the delivery",
        "file": "groups/common/sp07/SP07_Guide.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Video: the logic, the concepts, and how to use the loading computer (8.7 min, narrated)",
        "x": "your role; where SP07 sits; the concepts (KG, GM and free surface, the righting curve, the IS Code criteria, the weather criterion, the ballast dilemma, the hull girder in still water, the tanks and the ballast water); then the loading computer step by step, with two remedies tried on the design departure",
        "file": "groups/common/sp07/SP07_How_To_narrated.mp4?v=20261209-sp07b",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Loading Computer: conditions, ballast, GZ and the IS Code (web page)",
        "x": "design here, nothing to install: set the containers, the consumables and every ballast tank of the six conditions; the page floats the ship with trim, draws the GZ curve, checks every IS Code 2008 criterion, the draughts and the still-water strength, and exports each condition as a CSV file for your report. Same equations and data as the SP07 program. New: the button Load my ship floats your own ship",
        "file": "groups/common/sp07/SP07_Loading_Computer_Baseline_A.html?v=20261211-plug",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Ship Plug: put your own ship in the Loading Computer (guide)",
        "x": "four steps, about five minutes: copy one folder into your program, double-click one file, and press Load my ship on the Loading Computer. The page then floats the ship your own program closes. Limit: a hull drawn freely in SP05 cannot be loaded yet",
        "file": "groups/common/sp07/SP07_Ship_Plug_Guide_A.html?v=20261211-report",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Ship Plug, Baseline A (zip)",
        "x": "the folder to copy into your program folder: a launcher that closes your ship with your own inputs.py and writes my_ship.json for the Loading Computer. New in v1.1: a second launcher writes your SP07 report (tables, figures, D9_SP07_draft.docx and a one-page verdict) for the same ship. Needs Python 3.10 to 3.14 (it makes its own environment); nothing else to install",
        "file": "groups/common/sp07/SP07_Ship_Plug_A_v1.1.zip?v=20261211-report",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 results of the program on Baseline A (zip)",
        "x": "the SP07 program run by us on Baseline A: the tables of STU-SP07.1 to .7 (consumables, tanks, conditions, ballast plan, strength, IS criteria, ballast water), the figures, the assumed inputs and your draft report D9_SP07_draft.docx. Nothing to install",
        "file": "groups/common/sp07/SP07_Baseline_A_results.zip?v=20261209-sp07b",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP05 Student guide: your role, the method, the range and the steps",
        "x": "read it first: what SP05 is for, your two tools (the Hull Explorer and the program's results), the method (Lackenby shift of the KCS), the validity range including the LCB, what you will find on Baseline A, and the steps to the delivery",
        "file": "groups/common/sp05/SP05_Guide.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP05 Video: the logic, the method and how to use the Hull Explorer (5.1 min, narrated)",
        "x": "the method (Lackenby shift of the KCS to your C_B and LCB, then the stretch to L, B, T, D), its validity range, the Holtrop-Mennen power against the KCS model test, and the Hull Explorer step by step",
        "file": "groups/common/sp05/SP05_How_To_narrated.mp4?v=20261209-sp05",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP05 Hull Explorer: your own hull, its hydrostatics, power, containers and lines (web page)",
        "x": "nothing to install: give your hull C_B, LCB, L, B, T and D; the page builds it from the KCS and gives the hydrostatics, the Holtrop-Mennen power and an indicative MCR, the containers counted bay by bay (k_U), a flag on every value outside the method's range, the lines and a 3D view against Baseline A, and the offsets as a CSV file for DWG-SP05.1. Same equations as the SP05 program",
        "file": "groups/common/sp05/SP05_Hull_Explorer_Baseline_A.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP05 results of the program on Baseline A (zip)",
        "x": "the SP05 program run by us on Baseline A and on the optimum at LCB -2 %: the tables of STU-SP05.1 to .6, the figures, the assumed inputs and your draft report D9_SP05. Nothing to install",
        "file": "groups/common/sp05/SP05_Baseline_A_results.zip?v=20261209-sp05",
        "released": true,
        "fresh": true
      }
    ],
    "notes": []
  },
  "G8": {
    "ids": [
      "121529",
      "121534",
      "97439"
    ],
    "baseline": "A",
    "sps": [
      "SP02 Propulsion Matching",
      "SP07 Stability"
    ],
    "inputs": [
      {
        "t": "0.5 Project Scope Sheet",
        "x": "your deliverables, studies and drawings, and specializations",
        "file": "groups/G8/0.5_Project_Scope_Sheet_G8.pdf?v=20261112-2130",
        "released": true
      },
      {
        "t": "0.4 Datasheet Template",
        "x": "the one-page A4 datasheet of your ship, part of D10",
        "file": "groups/G8/0.4_Datasheet_Template_G8.pdf",
        "released": false
      },
      {
        "t": "SP02 Student guide: steps and expectations",
        "x": "read it first: your two tools, the eleven steps from the first run to the delivery, what we expect, and where each STU-SP02 item comes from",
        "file": "groups/common/sp02/SP02_Guide.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP02 Video: the logic, the concepts, and how to use the explorer (15 min, narrated)",
        "x": "your role in the project; where SP02 sits and what it changes; the concepts (wake and thrust deduction, the open-water diagram, diameter, cavitation, the engine layout diagram, the margins, light and heavy propellers, gas mode and PTO); then the whole process, step by step: the first run of the program, every control of the explorer (margins, propeller, engine, gear, your own engine with its load diagram, your own ship), Copy my design, the second run, your report and what to deliver",
        "file": "groups/common/sp02/SP02_How_To_narrated.mp4?v=20261209-c",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP02 Explorer: hull, propeller and engine matched (web page)",
        "x": "design here: move the margins, the propeller and the engine and watch the operating point on the engine's layout diagram, with the checks in diesel and gas mode, the efficiencies, the definitions of every term and 8 guided questions. Add your own engine from a maker's project guide (with its load-diagram points) or your own ship (paste SP02_1_resistance.csv); then Copy my design into my_design.py",
        "file": "groups/common/sp02/SP02_Explorer_Baseline_A.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP02 Propulsion Matching, program v1.0 (zip)",
        "x": "SP02 on Baseline A: Holtrop-Mennen, Wageningen B-series, Klein Woud and Stapersma margins, engine layout diagram, PTO/PTI, shaft and rudder sizing; checks your design from my_design.py and writes your draft report D9_SP02. Any Python 3.10 to 3.14 (Anaconda too). Copy the folder specializations into your program folder hold_capacity (with h_DB = 1.35), then double-click RUN_SP02_Windows.bat (Mac: open run_sp02.py with IDLE and press F5). Read the README first",
        "file": "groups/G8/Baseline_A_SP02_v1.0.zip?v=20261209-sp02",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP02 program, README (how to run it)",
        "x": "quick start, where to put the folder, how to run it, your results, the design loop with the explorer, your inputs",
        "file": "groups/G8/Baseline_A_SP02_v1.0_README.txt?v=20261209-sp02",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Student guide: your role, the checks and the steps",
        "x": "read it first: your role in the project, your two tools (the loading computer and the program's results), what you will find on Baseline A, every check with its criterion, and the steps to the delivery",
        "file": "groups/common/sp07/SP07_Guide.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Video: the logic, the concepts, and how to use the loading computer (8.7 min, narrated)",
        "x": "your role; where SP07 sits; the concepts (KG, GM and free surface, the righting curve, the IS Code criteria, the weather criterion, the ballast dilemma, the hull girder in still water, the tanks and the ballast water); then the loading computer step by step, with two remedies tried on the design departure",
        "file": "groups/common/sp07/SP07_How_To_narrated.mp4?v=20261209-sp07b",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Loading Computer: conditions, ballast, GZ and the IS Code (web page)",
        "x": "design here, nothing to install: set the containers, the consumables and every ballast tank of the six conditions; the page floats the ship with trim, draws the GZ curve, checks every IS Code 2008 criterion, the draughts and the still-water strength, and exports each condition as a CSV file for your report. Same equations and data as the SP07 program. New: the button Load my ship floats your own ship",
        "file": "groups/common/sp07/SP07_Loading_Computer_Baseline_A.html?v=20261211-plug",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Ship Plug: put your own ship in the Loading Computer (guide)",
        "x": "four steps, about five minutes: copy one folder into your program, double-click one file, and press Load my ship on the Loading Computer. The page then floats the ship your own program closes. Limit: a hull drawn freely in SP05 cannot be loaded yet",
        "file": "groups/common/sp07/SP07_Ship_Plug_Guide_A.html?v=20261211-report",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Ship Plug, Baseline A (zip)",
        "x": "the folder to copy into your program folder: a launcher that closes your ship with your own inputs.py and writes my_ship.json for the Loading Computer. New in v1.1: a second launcher writes your SP07 report (tables, figures, D9_SP07_draft.docx and a one-page verdict) for the same ship. Needs Python 3.10 to 3.14 (it makes its own environment); nothing else to install",
        "file": "groups/common/sp07/SP07_Ship_Plug_A_v1.1.zip?v=20261211-report",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 results of the program on Baseline A (zip)",
        "x": "the SP07 program run by us on Baseline A: the tables of STU-SP07.1 to .7 (consumables, tanks, conditions, ballast plan, strength, IS criteria, ballast water), the figures, the assumed inputs and your draft report D9_SP07_draft.docx. Nothing to install",
        "file": "groups/common/sp07/SP07_Baseline_A_results.zip?v=20261209-sp07b",
        "released": true,
        "fresh": true
      }
    ],
    "notes": []
  },
  "G9": {
    "ids": [
      "123325",
      "120695",
      "104164"
    ],
    "baseline": "A",
    "sps": [
      "SP05 Parametric Hull",
      "SP07 Stability"
    ],
    "inputs": [
      {
        "t": "Group 9 edition: one program, one run, one report (zip)",
        "x": "Baseline A with your two specializations in one folder: unzip it, read README_GROUP9.txt, double-click the launcher (or run python run_group9.py). One run closes Baseline A, draws the general arrangement, runs SP05 and SP07 and writes one Word report, Group9_report.docx. The LNG tank lies along the ship above the main deck and the LCB may not go beyond -3 %. Nothing to install by hand: the launcher makes its own environment.",
        "file": "groups/G9/Group9_Baseline_A_Edition_v1.0.zip?v=20261212-g9",
        "released": true,
        "fresh": true
      },
      {
        "t": "Group 9 report, draft written by the program (Word)",
        "x": "what the run gives: D1 to D10 of Baseline A, SP05 and SP07 in one document, with the text of the gaps drafted from the run; the bracketed bands are yours (names, reference ships, drawings, own choices). Read the drafted text, check it and rewrite it in your words.",
        "file": "groups/G9/Group9_report_draft.docx?v=20261212-g9",
        "released": true,
        "fresh": true
      },
      {
        "t": "Group 9 report, draft (PDF, to read)",
        "x": "the same report as a PDF, 54 pages.",
        "file": "groups/G9/Group9_report_draft.pdf?v=20261212-g9",
        "released": true,
        "fresh": true
      },
      {
        "t": "0.5 Project Scope Sheet",
        "x": "your deliverables, studies and drawings, and specializations",
        "file": "groups/G9/0.5_Project_Scope_Sheet_G9.pdf?v=20261204-1340",
        "released": true,
        "fresh": true
      },
      {
        "t": "0.4 Datasheet Template",
        "x": "the one-page A4 datasheet of your ship, part of D10",
        "file": "groups/G9/0.4_Datasheet_Template_G9.pdf",
        "released": false
      },
      {
        "t": "SP07 Student guide: your role, the checks and the steps",
        "x": "read it first: your role in the project, your two tools (the loading computer and the program's results), what you will find on Baseline A, every check with its criterion, and the steps to the delivery",
        "file": "groups/common/sp07/SP07_Guide.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Video: the logic, the concepts, and how to use the loading computer (8.7 min, narrated)",
        "x": "your role; where SP07 sits; the concepts (KG, GM and free surface, the righting curve, the IS Code criteria, the weather criterion, the ballast dilemma, the hull girder in still water, the tanks and the ballast water); then the loading computer step by step, with two remedies tried on the design departure",
        "file": "groups/common/sp07/SP07_How_To_narrated.mp4?v=20261209-sp07b",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Loading Computer: conditions, ballast, GZ and the IS Code (web page)",
        "x": "design here, nothing to install: set the containers, the consumables and every ballast tank of the six conditions; the page floats the ship with trim, draws the GZ curve, checks every IS Code 2008 criterion, the draughts and the still-water strength, and exports each condition as a CSV file for your report. Same equations and data as the SP07 program. New: the button Load my ship floats your own ship",
        "file": "groups/common/sp07/SP07_Loading_Computer_Baseline_A.html?v=20261211-plug",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Ship Plug: put your own ship in the Loading Computer (guide)",
        "x": "four steps, about five minutes: copy one folder into your program, double-click one file, and press Load my ship on the Loading Computer. The page then floats the ship your own program closes. Limit: a hull drawn freely in SP05 cannot be loaded yet",
        "file": "groups/common/sp07/SP07_Ship_Plug_Guide_A.html?v=20261211-report",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 Ship Plug, Baseline A (zip)",
        "x": "the folder to copy into your program folder: a launcher that closes your ship with your own inputs.py and writes my_ship.json for the Loading Computer. New in v1.1: a second launcher writes your SP07 report (tables, figures, D9_SP07_draft.docx and a one-page verdict) for the same ship. Needs Python 3.10 to 3.14 (it makes its own environment); nothing else to install",
        "file": "groups/common/sp07/SP07_Ship_Plug_A_v1.1.zip?v=20261211-report",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP07 results of the program on Baseline A (zip)",
        "x": "the SP07 program run by us on Baseline A: the tables of STU-SP07.1 to .7 (consumables, tanks, conditions, ballast plan, strength, IS criteria, ballast water), the figures, the assumed inputs and your draft report D9_SP07_draft.docx. Nothing to install",
        "file": "groups/common/sp07/SP07_Baseline_A_results.zip?v=20261209-sp07b",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP05 Student guide: your role, the method, the range and the steps",
        "x": "read it first: what SP05 is for, your two tools (the Hull Explorer and the program's results), the method (Lackenby shift of the KCS), the validity range including the LCB, what you will find on Baseline A, and the steps to the delivery",
        "file": "groups/common/sp05/SP05_Guide.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP05 Video: the logic, the method and how to use the Hull Explorer (5.1 min, narrated)",
        "x": "the method (Lackenby shift of the KCS to your C_B and LCB, then the stretch to L, B, T, D), its validity range, the Holtrop-Mennen power against the KCS model test, and the Hull Explorer step by step",
        "file": "groups/common/sp05/SP05_How_To_narrated.mp4?v=20261209-sp05",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP05 Hull Explorer: your own hull, its hydrostatics, power, containers and lines (web page)",
        "x": "nothing to install: give your hull C_B, LCB, L, B, T and D; the page builds it from the KCS and gives the hydrostatics, the Holtrop-Mennen power and an indicative MCR, the containers counted bay by bay (k_U), a flag on every value outside the method's range, the lines and a 3D view against Baseline A, and the offsets as a CSV file for DWG-SP05.1. Same equations as the SP05 program",
        "file": "groups/common/sp05/SP05_Hull_Explorer_Baseline_A.html",
        "released": true,
        "fresh": true
      },
      {
        "t": "SP05 results of the program on Baseline A (zip)",
        "x": "the SP05 program run by us on Baseline A and on the optimum at LCB -2 %: the tables of STU-SP05.1 to .6, the figures, the assumed inputs and your draft report D9_SP05. Nothing to install",
        "file": "groups/common/sp05/SP05_Baseline_A_results.zip?v=20261209-sp05",
        "released": true,
        "fresh": true
      }
    ],
    "notes": []
  }
};
