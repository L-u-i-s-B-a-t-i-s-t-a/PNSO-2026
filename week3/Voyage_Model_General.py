# Voyage model: the time, fuel and cost of one round voyage of a container ship.
#
# The round voyage is a chain of PORT CALLS and LEGS (port 1, leg 1, port 2, leg 2, ... back to port 1).
# A leg is split into SEGMENTS wherever the speed, the fuel or a fee changes (speed limit, ECA, canal).
# A port call has three phases: at anchor, manoeuvring, at berth.
#
#   segment:    t = margin x nm / v,   P = P_V x (v / V)^n x (displacement / design displacement)^(2/3)
#   port call:  t = anchor + manoeuvring + service + boxes / (cranes x rate) x 24 / hours worked a day
#   voyage:     Tv = sum of segments + sum of port calls
#   cost:       C_RT = OC + FC + PD + TP + CD + ETS + CHC
#
# Change only the inputs in sections 1 to 4. The program prints a leg sheet, a port sheet and a summary.
# Units: nm, kn, h, t, kW, g/kWh; prices in USD unless marked EUR.

import math

# ---- 1. SHIP ----------------------------------------------------------------------------------------
TEU_CAP = 1300          # TEU slots, hold + deck
L, B, D = 156.9, 24.91, 13.34     # m
T, C_B = 9.42, 0.653    # design draught (m) and block coefficient
LWT, DWT = 6365.0, 17333.0        # t, light ship and deadweight
V = 18.5                # kn, speed at which P_V is known
P_V = 9605.0            # kW, brake power at V, fully loaded (LWT + DWT)
N_EXP = 3.0             # P grows with speed^N_EXP
K_VOL = 0.80            # enclosed volume / (L x B x D), for the gross tonnage

# ---- 2. SERVICE -------------------------------------------------------------------------------------
SPEED = 18.5            # kn, service speed where there is no limit
WEEK = 168.0            # h available for a round voyage (None if the service has no fixed frequency)
FUEL = "LNG"            # "LNG", or "OIL" (VLSFO, and gas oil inside ECAs)

# ---- 3. ROUTE AND PORTS (one value per port, in the order of the round voyage) -----------------------
PORTS  = ["Lisbon", "Ponta Delgada", "Praia da Vitoria"]
LOAD   = [1000, 460, 260]       # TEU loaded
DISCH  = [680, 650, 390]        # TEU discharged
CRANES = [3, 2, 2]              # quay cranes working the ship
RATE   = [25.0, 25.0, 25.0]     # moves per hour per crane
WORK_H = [24.0, 24.0, 24.0]     # hours a day the terminal works
T_WAIT = [0.0, 1.0, 1.0]        # h at anchor
T_MAN  = [2.0, 1.0, 1.0]        # h manoeuvring, in + out
T_SERV = [2.0, 2.0, 2.0]        # h at berth without cargo work (mooring, papers, lashing)

# The leg that leaves each port, as a list of segments:
# (name, nm, speed limit in kn (0 = none), inside an ECA, canal fee USD, extra hours)
LEGS = [
    [("River and approaches", 10.0, 12.0, False, 0.0, 0.0),
     ("Open sea", 770.0, 0.0, False, 0.0, 0.0)],
    [("Open sea", 92.0, 0.0, False, 0.0, 0.0)],
    [("Open sea", 827.0, 0.0, False, 0.0, 0.0),
     ("Approaches and river", 10.0, 12.0, False, 0.0, 0.0)],
]

# Operation
SEA_MARGIN = 1.03       # extra time at sea for weather
BUFFER = 6.0            # h kept spare in the week
V_MAN = 8.0             # kn, mean speed while manoeuvring
TEU_PER_BOX = 1.6       # TEU per box moved
T_PER_TEU = 12.0        # t of cargo per TEU
STORES = 300.0          # t of stores, water, crew and constants
FUEL_ON_BOARD = 150.0   # t, mean fuel on board
TANK_T = 17.0           # t of LNG per tank container (LNG only)
DAYS_OFF = 10           # days a year out of service

# Engines
SFOC = 147.0 if FUEL == "LNG" else 170.0    # g/kWh, main engine
PILOT = 1.0 if FUEL == "LNG" else 0.0       # g/kWh of gas oil as pilot fuel
SFOC_AUX = 200.0                            # g/kWh, generators (gas oil)
AUX_KW = {"sea": 450.0, "manoeuvring": 1100.0, "berth": 600.0, "anchor": 350.0}   # generator load

# ---- 4. PRICES AND TARIFFS --------------------------------------------------------------------------
FX = 1.0989             # USD per EUR
OC_DAY = 9031.0         # USD per day: crew, repairs, insurance, stores, management
P_LNG, P_VLSFO, P_MGO = 1630.0, 706.0, 1191.0       # USD per t of fuel
CF = {"LNG": 2.750, "VLSFO": 3.151, "MGO": 3.206}   # t CO2 per t of fuel
EUA = 90.5              # EUR per t CO2
ETS_SHARE = 0.0         # share of the CO2 that pays the carbon price (0, 0.5 or 1)
CHC_BOX = 200.0         # EUR per box moved
# Port tariffs, EUR, one value per port
DUES_GT  = [0.2265, 0.20, 0.20]     # port dues per GT per call
PILOT_GT = [0.10, 0.09, 0.09]       # pilotage per GT per manoeuvre (2 per call)
TUGS     = [2, 1, 1]                # tugs per manoeuvre
TUG_H    = [1.5, 1.5, 1.5]          # h per tug per manoeuvre
TUG_RATE = [900.0, 800.0, 800.0]    # per tug-hour
MOORING  = [360.0, 300.0, 300.0]    # per operation (2 per call)
AGENCY   = [2000.0, 1800.0, 1800.0] # per call
WASTE    = [400.0, 300.0, 300.0]    # per call

# =====================================================================================================
# CALCULATION: no changes needed below this line
# =====================================================================================================

# ---- Input checks ---------------------------------------------------------------------------------
n = len(PORTS)
for x in (LOAD, DISCH, CRANES, RATE, WORK_H, T_WAIT, T_MAN, T_SERV, LEGS,
          DUES_GT, PILOT_GT, TUGS, TUG_H, TUG_RATE, MOORING, AGENCY, WASTE):
    assert len(x) == n, "every list in section 3 and 4 needs one value per port"
assert sum(LOAD) == sum(DISCH), "every TEU loaded must be discharged"
assert FUEL in ("LNG", "OIL"), "FUEL is LNG or OIL"
DISPL_DES = LWT + DWT
assert abs(DISPL_DES - 1.025 * C_B * L * B * T) / DISPL_DES < 0.05, "LWT + DWT does not match the hull"
VOL = K_VOL * L * B * D
GT = (0.2 + 0.02 * math.log10(VOL)) * VOL               # gross tonnage

# ---- Cargo on board on each leg ---------------------------------------------------------------------
# The ship arrives at the first port with the cargo for the ports ahead; the least amount that lets every
# port discharge what it should is A0. With one main loading port this is just what the first port discharges.
assert sum(LOAD) == sum(DISCH), "all cargo loaded must be discharged"
A0, cum = 0, 0
for i in range(n):
    A0 = max(A0, DISCH[i] - cum)
    cum += LOAD[i] - DISCH[i]
on_board = []
teu = A0
for i in range(n):
    teu = teu - DISCH[i] + LOAD[i]
    on_board.append(teu)

# ---- Legs -------------------------------------------------------------------------------------------
Q = {"LNG": 0.0, "VLSFO": 0.0, "MGO": 0.0}              # t of each fuel
Tn = 0.0               # h at sea
T_free = 0.0           # nm x margin where there is no speed limit
T_fixed = 0.0          # h that do not depend on the service speed
CD = 0.0               # canal fees
leg_rows = []
for i in range(n):
    displ = LWT + on_board[i] * T_PER_TEU + STORES + FUEL_ON_BOARD
    k_load = (displ / DISPL_DES) ** (2 / 3)
    for name, nm, limit, eca, canal, extra in LEGS[i]:
        v = min(SPEED, limit) if limit > 0 else SPEED
        h = SEA_MARGIN * nm / v + extra
        p = P_V * (v / V) ** N_EXP * k_load
        main_fuel = "LNG" if FUEL == "LNG" else ("MGO" if eca else "VLSFO")
        q_main = SFOC * p * h / 1e6
        q_go = (PILOT * p + SFOC_AUX * AUX_KW["sea"]) * h / 1e6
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

# ---- Port calls -------------------------------------------------------------------------------------
Tp = PD = TP = CHC = 0.0
port_rows = []
p_man = P_V * (V_MAN / V) ** N_EXP
for i in range(n):
    boxes = (LOAD[i] + DISCH[i]) / TEU_PER_BOX
    t_cargo = boxes / (CRANES[i] * RATE[i]) * 24.0 / WORK_H[i]
    t_berth = T_SERV[i] + t_cargo
    t_call = T_WAIT[i] + T_MAN[i] + t_berth
    q_go = (SFOC * p_man * T_MAN[i] + SFOC_AUX * (AUX_KW["manoeuvring"] * T_MAN[i]
            + AUX_KW["berth"] * t_berth + AUX_KW["anchor"] * T_WAIT[i])) / 1e6
    Q["MGO"] += q_go
    pd = (DUES_GT[i] * GT + 2 * MOORING[i] + AGENCY[i] + WASTE[i]) * FX
    tp = (2 * PILOT_GT[i] * GT + 2 * TUGS[i] * TUG_H[i] * TUG_RATE[i]) * FX
    chc = boxes * CHC_BOX * FX
    Tp += t_call
    PD += pd
    TP += tp
    CHC += chc
    port_rows.append((PORTS[i], T_WAIT[i], T_MAN[i], t_berth, t_call, boxes, q_go, pd, tp, chc))

# ---- Round voyage -----------------------------------------------------------------------------------
Tv = Tn + Tp
FC = Q["LNG"] * P_LNG + Q["VLSFO"] * P_VLSFO + Q["MGO"] * P_MGO
CO2 = sum(Q[f] * CF[f] for f in Q)
ETS = CO2 * EUA * FX * ETS_SHARE
VC = FC + PD + TP + CD + ETS
T_SHIP = WEEK if WEEK else Tv
OC = OC_DAY * T_SHIP / 24
C_RT = OC + VC + CHC
Z = (365 - DAYS_OFF) / (T_SHIP / 24)
tanks = math.ceil(1.3 * Q["LNG"] / TANK_T) if FUEL == "LNG" else 0
if WEEK:
    V_MIN = T_free / (WEEK - BUFFER - Tp - T_fixed)
    P_MIN = P_V * (V_MIN / V) ** N_EXP

# ---- Output -----------------------------------------------------------------------------------------
print("ROUTE: " + " -> ".join(PORTS + [PORTS[0]]) + f"   (GT about {GT:,.0f})")
print()
print("LEG SHEET")
print("  leg  segment                        nm    kn      h      kW   main t  fuel  gas oil t   TEU  displ. t")
for r in leg_rows:
    print(f"  {r[0]:>3}  {r[1]:28s} {r[2]:6.0f} {r[3]:5.1f} {r[4]:6.1f} {r[5]:7,.0f} {r[6]:8.1f}  {r[7]:5s} {r[8]:8.1f} {r[9]:6,} {r[10]:9,.0f}")
print(f"       at sea                       {sum(r[2] for r in leg_rows):6.0f}       {Tn:6.1f}")
print()
print("PORT SHEET")
print("  port                anchor h  manoeuv. h  berth h  call h   boxes  gas oil t     PD USD     TP USD     CHC USD")
for r in port_rows:
    print(f"  {r[0]:18s} {r[1]:8.1f} {r[2]:11.1f} {r[3]:8.1f} {r[4]:7.1f} {r[5]:7,.0f} {r[6]:9.1f} {r[7]:10,.0f} {r[8]:10,.0f} {r[9]:11,.0f}")
print(f"  in port                                      {Tp:7.1f}")
print()
print("SUMMARY")
print(f"  time   at sea {Tn:.1f} h + in port {Tp:.1f} h = {Tv:.1f} h ({Tv / 24:.2f} days)")
if WEEK:
    print(f"  speed  the round voyage needs only {V_MIN:.1f} kn on open sea ({P_MIN:,.0f} kW); spare {WEEK - Tv:.1f} h")
print(f"  fuel   LNG {Q['LNG']:.1f} t, VLSFO {Q['VLSFO']:.1f} t, gas oil {Q['MGO']:.1f} t;  CO2 {CO2:.0f} t")
print(f"  cost   OC {OC:,.0f} + FC {FC:,.0f} + PD {PD:,.0f} + TP {TP:,.0f} + CD {CD:,.0f} + ETS {ETS:,.0f} + CHC {CHC:,.0f}")
print(f"         = {C_RT:,.0f} USD per round voyage, {C_RT / sum(LOAD):,.0f} USD per TEU")
print(f"  year   {Z:.1f} round voyages, {sum(LOAD) * Z:,.0f} TEU, {C_RT * Z:,.0f} USD, {CO2 * Z:,.0f} t CO2")
print()
print("CHECKS")
if WEEK:
    print("  " + ("OK  " if Tv + BUFFER <= WEEK else "FAIL") + "  the round voyage fits in the time available")
print("  " + ("OK  " if max(on_board) + 2 * tanks <= TEU_CAP else "FAIL") + "  the cargo fits in the slots" + (" left by the LNG tanks" if tanks else ""))
print("  " + ("OK  " if max(on_board) * T_PER_TEU + 1.3 * Q["LNG"] + Q["VLSFO"] + Q["MGO"] + STORES <= DWT else "FAIL")
      + "  cargo + fuel + stores fit in the deadweight")
