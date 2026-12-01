# Voyage model, general version: any route, any number of ports, legs split into segments.
# The structure of the course notes (PNSO 3.01): describe the complete round voyage, split it into
# LEGS (at sea) and PORT CALLS, give each its own data, then sum them in a VOYAGE SUMMARY.
# Like the course spreadsheet, it prints three sheets: the leg sheet, the port sheet and the summary.
# Plain steps: no functions, no classes, only numbers, formulas, short loops and print.
#
# What is new compared with Voyage_Model_A_Basic.py (slide 3.2 of the Voyage Costs Story):
#   1. a leg is split into SEGMENTS (ECA, speed limit, river, canal, lock): each has its own speed and fuel
#   2. each leg has its own CARGO on board, so its own displacement and power: P ~ displacement^(2/3) x speed^n
#   3. the generators work by OPERATING CONDITION: at sea, manoeuvring, at berth, at anchor (kW, not t a day)
#   4. each port has its WORKING HOURS a day (8, 16 or 24 h) and its waiting, manoeuvring and service times
#   5. port costs are built from the BASIS of each tariff: per GT, per manoeuvre, per tug-hour, per operation
#      (so they change when the design changes: a larger ship has a larger GT and pays more dues)
# What stays from the Baseline A file: the minimum speed of a weekly service, the checks, the carbon (EU ETS).
#
#   Tv   = sum of segment hours (legs) + sum of port hours (calls)
#   VC   = FC + PD + TP + CD + ETS
#   C_RT = OC_d x 7 days + VC + CHC            (a weekly line: the ship's time is the week)
#
# Change only sections A to D. The example is Baseline A (the Azores Express), the same as slide 3.2.
# Units: nm, kn, h, t, kW, g/kWh, USD (EUR converted). ASSUMED and ESTIMATE mark values to check.

import math

# ---- A. FROM YOUR OTHER PROGRAMS (as in Voyage_Model_A_Basic.py) ---------------------------------
TEU_CAP = 1300          # TEU, hold + deck (Hold_Capacity_Stage2_Basic.py)
L, B, D = 156.9, 24.91, 13.34     # m (Stage 3)
T, C_B = 9.42, 0.653    # m, block coefficient at T (Stage 3)
LWT, DWT = 6365.0, 17333.0        # t (Stage 3 or Weight_and_CoG_Basic.py)
V = 18.5                # kn, the speed at which P_V is known
P_V = 9605.0            # kW, brake power at V and at the design displacement LWT + DWT (ASSUMED: 85 % MCR)
N_EXP = 3.0             # P = P_V x (speed / V)^N_EXP x (displacement / design displacement)^(2/3)
K_VOL = 0.80            # enclosed volume / (L x B x D), for the gross tonnage (ASSUMED: hull + superstructure)

# ---- B. FROM THE BRIEF ---------------------------------------------------------------------------
SPEED = 18.5            # kn, the speed you sail where there is no limit
WEEK = 168.0            # h, one round voyage a week (None if the service is not weekly)
FUEL = "LNG"            # main engine at sea: "LNG" (gas mode) or "OIL" (VLSFO outside ECAs, gas oil inside)

# ---- C. THE VOYAGE DESCRIPTION (ASSUMED: check and change) ---------------------------------------
# One entry per port, in the order of the round voyage. The leg after a port goes to the next port.
PORTS  = ["Lisbon", "Ponta Delgada", "Praia da Vitoria"]
LOAD   = [1000, 460, 260]           # TEU loaded at each port
DISCH  = [680, 650, 390]            # TEU discharged at each port
CRANES = [3, 2, 2]                  # quay cranes on the ship (about one per 50 m of ship)
RATE   = [25.0, 25.0, 25.0]         # moves per hour per crane
WORK_H = [24.0, 24.0, 24.0]         # h a day the terminal works (8 h, 16 h or 24 h): try 16 for the Azores
T_WAIT = [0.0, 1.0, 1.0]            # h at anchor waiting for a berth or a pilot
T_MAN  = [2.0, 1.0, 1.0]            # h manoeuvring, in + out (river, channel, harbour)
T_SERV = [2.0, 2.0, 2.0]            # h at berth not working cargo: mooring, papers, lashing, unmooring
# Segments of each leg: (name, nm, speed limit in kn or 0 for none, inside an ECA?, canal fee USD, extra h)
LEGS = [
    [("Tagus estuary and approaches", 10.0, 12.0, False, 0.0, 0.0),
     ("Lisbon to Ponta Delgada, open sea", 770.0, 0.0, False, 0.0, 0.0)],
    [("Ponta Delgada to Praia da Vitoria", 92.0, 0.0, False, 0.0, 0.0)],
    [("Praia da Vitoria to Lisbon, open sea", 827.0, 0.0, False, 0.0, 0.0),
     ("Tagus approaches and estuary", 10.0, 12.0, False, 0.0, 0.0)],
]
# North-East Atlantic ECA: adopted 2026, 0.10 % sulphur from 1 September 2028. Check whether your route lies
# inside it and set the flag to True for those segments (it matters only when FUEL = "OIL").
SEA_MARGIN = 1.03                   # 3 % more time at sea for weather
BUFFER = 6.0                        # h kept spare in the week for delays
V_MAN = 8.0                         # kn, mean speed while manoeuvring (for the main-engine power then)
TEU_PER_BOX = 1.6                   # mix of 20 ft and 40 ft boxes
T_PER_TEU = 12.0                    # t of cargo per loaded TEU
STORES = 300.0                      # t of water, stores, crew and constants
FUEL_ON_BOARD = 150.0               # t, mean fuel on board on a leg (ASSUMED: about one voyage of LNG)
SFOC = 147.0 if FUEL == "LNG" else 170.0    # g/kWh, main engine (ASSUMED)
PILOT = 1.0 if FUEL == "LNG" else 0.0       # g/kWh of gas oil as pilot fuel in gas mode (ASSUMED)
SFOC_AUX = 200.0                    # g/kWh, generators on gas oil
# Generator load in kW by operating condition. ASSUMED: replace with the row of your ship type and size in the
# Fourth IMO GHG Study 2020, Table 17 (container ship, 1,000-1,999 TEU), and add the auxiliary boiler the same way.
AUX_KW = {"sea": 450.0, "manoeuvring": 1100.0, "berth": 600.0, "anchor": 350.0}
TANK_T = 17.0                       # t of LNG in one 40 ft tank container
DAYS_OFF = 10                       # days a year out of service

# ---- D. PRICES AND TARIFFS, NOVEMBER 2026 (date yours) -------------------------------------------
FX = 1.0989                         # USD per EUR
OC_DAY = 9031.0                     # USD per working day, OC + PM
P_LNG, P_VLSFO, P_MGO = 1630.0, 706.0, 1191.0   # USD/t, Rotterdam, November 2026
CF = {"LNG": 2.750, "VLSFO": 3.151, "MGO": 3.206}   # t CO2 per t of fuel
EUA = 90.5                          # EUR per t CO2
ETS_SHARE = 0.0                     # mainland <-> Azores: no allowances to surrender until 2030
CHC_BOX = 200.0                     # EUR per box moved (liner terms: the owner pays)
# Port tariffs by their basis, EUR (ESTIMATE: take the 2026 tariff of each port authority)
DUES_GT   = [0.2265, 0.20, 0.20]    # port use by the ship, EUR per GT per call
PILOT_GT  = [0.10, 0.09, 0.09]      # pilotage, EUR per GT per manoeuvre (2 a call: in and out)
TUGS      = [2, 1, 1]               # tugs per manoeuvre
TUG_H     = [1.5, 1.5, 1.5]         # h per tug per manoeuvre
TUG_RATE  = [900.0, 800.0, 800.0]   # EUR per tug-hour
MOORING   = [360.0, 300.0, 300.0]   # EUR per operation (2 a call: mooring and unmooring)
AGENCY    = [2000.0, 1800.0, 1800.0]    # EUR per call
WASTE     = [400.0, 300.0, 300.0]   # EUR per call: oily water, sewage, garbage

# ---- CHECKS ON THE INPUTS: the program stops if a value cannot be right ----------------------------
n = len(PORTS)
for x in (LOAD, DISCH, CRANES, RATE, WORK_H, T_WAIT, T_MAN, T_SERV, LEGS, DUES_GT, PILOT_GT, TUGS, TUG_H,
          TUG_RATE, MOORING, AGENCY, WASTE):
    assert len(x) == n, "one value per port (and one leg per port) in every list of sections C and D"
assert sum(LOAD) == sum(DISCH), "every TEU loaded must be discharged in the round voyage"
assert FUEL in ("LNG", "OIL"), "FUEL is LNG or OIL"
assert all(0 < h <= 24 for h in WORK_H), "a terminal works between 1 and 24 h a day"
DISPL_DES = LWT + DWT
assert abs(DISPL_DES - 1.025 * C_B * L * B * T) / DISPL_DES < 0.05, "LWT + DWT is not 1.025 C_B L B T"
VOL = K_VOL * L * B * D
GT = (0.2 + 0.02 * math.log10(VOL)) * VOL               # gross tonnage, ITC 1969: GT = K1 x V

# ---- 1. CARGO ON EACH LEG ------------------------------------------------------------------------
on_board = []
teu = 0
for i in range(n):
    teu = teu - DISCH[i] + LOAD[i] if i > 0 else LOAD[0]     # the ship leaves the first port with what it loads
    on_board.append(teu)
assert on_board[-1] == DISCH[0], "the cargo does not close: what arrives at the first port must be what it discharges"

# ---- 2. LEG SHEET: each segment of each leg --------------------------------------------------------
Q = {"LNG": 0.0, "VLSFO": 0.0, "MGO": 0.0}              # t of each fuel in the round voyage
Tn = 0.0               # h at sea
T_free = 0.0           # nm x margin on segments without a speed limit (for the minimum speed of the week)
T_fixed = 0.0          # h on segments with a speed limit, and extra hours (locks, canal convoys)
CD = 0.0
leg_rows = []
for i in range(n):
    displ = LWT + on_board[i] * T_PER_TEU + STORES + FUEL_ON_BOARD     # t, displacement on this leg
    k_load = (displ / DISPL_DES) ** (2 / 3)                            # Admiralty: power ~ displacement^(2/3)
    for name, nm, limit, eca, canal, extra in LEGS[i]:
        v = min(SPEED, limit) if limit > 0 else SPEED
        h = SEA_MARGIN * nm / v + extra
        p = P_V * (v / V) ** N_EXP * k_load                            # kW, main engine on this segment
        if FUEL == "LNG":
            main_fuel = "LNG"
        else:
            main_fuel = "MGO" if eca else "VLSFO"                      # 0.10 % sulphur inside an ECA
        q_main = SFOC * p * h / 1e6
        q_go = (PILOT * p + SFOC_AUX * AUX_KW["sea"]) * h / 1e6        # pilot fuel + generators, gas oil
        Q[main_fuel] += q_main
        Q["MGO"] += q_go
        Tn += h
        CD += canal
        if limit > 0:
            T_fixed += h
        else:
            T_free += SEA_MARGIN * nm
            T_fixed += extra
        leg_rows.append((i + 1, name, nm, v, h, p, q_main, main_fuel, q_go, on_board[i], displ))

# ---- 3. PORT SHEET: each call ---------------------------------------------------------------------
Tp = 0.0
PD = 0.0
TP = 0.0
CHC = 0.0
boxes_total = 0.0
port_rows = []
p_man = P_V * (V_MAN / V) ** N_EXP                      # kW, main engine while manoeuvring
for i in range(n):
    boxes = (LOAD[i] + DISCH[i]) / TEU_PER_BOX
    t_work = boxes / (CRANES[i] * RATE[i])              # h of crane work
    t_cargo = t_work * 24.0 / WORK_H[i]                 # h it takes on the clock, with the terminal's hours
    t_berth = T_SERV[i] + t_cargo
    t_call = T_WAIT[i] + T_MAN[i] + t_berth
    q_go = (SFOC * p_man * T_MAN[i] + SFOC_AUX * (AUX_KW["manoeuvring"] * T_MAN[i] + AUX_KW["berth"] * t_berth
            + AUX_KW["anchor"] * T_WAIT[i])) / 1e6        # t of gas oil: main engine manoeuvring + generators
    Q["MGO"] += q_go
    pd = (DUES_GT[i] * GT + 2 * MOORING[i] + AGENCY[i] + WASTE[i]) * FX
    tp = (2 * PILOT_GT[i] * GT + 2 * TUGS[i] * TUG_H[i] * TUG_RATE[i]) * FX
    chc = boxes * CHC_BOX * FX
    Tp += t_call
    PD += pd
    TP += tp
    CHC += chc
    boxes_total += boxes
    port_rows.append((PORTS[i], T_WAIT[i], T_MAN[i], t_berth, t_call, boxes, q_go, pd, tp, chc))

# ---- 4. VOYAGE SUMMARY ----------------------------------------------------------------------------
Tv = Tn + Tp
FC = Q["LNG"] * P_LNG + Q["VLSFO"] * P_VLSFO + Q["MGO"] * P_MGO
CO2 = Q["LNG"] * CF["LNG"] + Q["VLSFO"] * CF["VLSFO"] + Q["MGO"] * CF["MGO"]
ETS = CO2 * EUA * FX * ETS_SHARE
VC = FC + PD + TP + CD + ETS
T_SHIP = WEEK if WEEK else Tv                           # h the ship is paid for: the week, or the voyage itself
C_RT = OC_DAY * T_SHIP / 24 + VC + CHC
Z = (365 - DAYS_OFF) / (T_SHIP / 24)                    # round voyages a year
tanks = math.ceil(1.3 * Q["LNG"] / TANK_T) if FUEL == "LNG" else 0
if WEEK:
    V_MIN = T_free / (WEEK - BUFFER - Tp - T_fixed)     # kn on the segments without a speed limit
    P_MIN = P_V * (V_MIN / V) ** N_EXP                  # kW at the design displacement

# ---- PRINT: the three sheets ----------------------------------------------------------------------
print(f"VOYAGE: " + " -> ".join(PORTS + [PORTS[0]]) + f";  GT about {GT:,.0f}")
print()
print("LEG SHEET")
print("  leg  segment                                  nm    kn      h      kW   main t  fuel  gas oil t  TEU on board  displ. t")
for r in leg_rows:
    print(f"  {r[0]:>3}  {r[1]:38s} {r[2]:6.0f} {r[3]:5.1f} {r[4]:6.1f} {r[5]:7,.0f} {r[6]:8.1f}  {r[7]:5s} {r[8]:8.1f} {r[9]:10,} {r[10]:11,.0f}")
print(f"       at sea                                   {sum(r[2] for r in leg_rows):6.0f}       {Tn:6.1f}")
print()
print("PORT SHEET")
print("  port                anchor h  manoeuv. h  berth h  call h   boxes  gas oil t     PD USD     TP USD     CHC USD")
for r in port_rows:
    print(f"  {r[0]:18s} {r[1]:8.1f} {r[2]:11.1f} {r[3]:8.1f} {r[4]:7.1f} {r[5]:7,.0f} {r[6]:9.1f} {r[7]:10,.0f} {r[8]:10,.0f} {r[9]:11,.0f}")
print(f"  in port            {'':8s} {'':11s} {'':8s} {Tp:7.1f}")
print()
print("VOYAGE SUMMARY")
print(f"  time   Tn {Tn:.1f} h + Tp {Tp:.1f} h = Tv {Tv:.1f} h = {Tv / 24:.2f} days")
if WEEK:
    print(f"  week   spare {WEEK - Tv:.1f} h; the week needs only {V_MIN:.1f} kn on open sea -> {P_MIN:,.0f} kW")
print(f"  fuel   LNG {Q['LNG']:.1f} t, VLSFO {Q['VLSFO']:.1f} t, gas oil {Q['MGO']:.1f} t;  CO2 {CO2:.0f} t"
      + (f";  {tanks} LNG tank containers" if tanks else ""))
print(f"  costs  FC {FC:,.0f} + PD {PD:,.0f} + TP {TP:,.0f} + CD {CD:,.0f} + ETS {ETS:,.0f} = VC {VC:,.0f} USD")
print(f"  C_RT = OC {OC_DAY * T_SHIP / 24:,.0f} + VC {VC:,.0f} + CHC {CHC:,.0f} = {C_RT:,.0f} USD, {C_RT / sum(LOAD):,.0f} USD per TEU carried")
print()
print("CHECKS")
if WEEK:
    print("  " + ("OK  " if Tv + BUFFER <= WEEK else "FAIL") + "  the round voyage fits in the week")
print("  " + ("OK  " if max(on_board) + 2 * tanks <= TEU_CAP else "FAIL") + "  the cargo fits in the slots left by the LNG tanks")
print("  " + ("OK  " if max(on_board) * T_PER_TEU + 1.3 * Q["LNG"] + Q["VLSFO"] + Q["MGO"] + STORES <= DWT else "FAIL")
      + "  cargo + fuel + stores fit in the deadweight")
print()
print("FOR THE FINANCIAL MODEL (Lecture 4.2), a year")
print(f"  Z {Z:.1f} round voyages, {sum(LOAD) * Z:,.0f} TEU carried")
print(f"  OC + PM {OC_DAY * T_SHIP / 24 * Z:,.0f}   VC {VC * Z:,.0f}   CHC {CHC * Z:,.0f} USD;   CO2 {CO2 * Z:,.0f} t")
