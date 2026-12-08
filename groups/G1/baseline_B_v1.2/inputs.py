"""inputs.py : EVERY input of the Baseline B program, by stage, and where each number comes from.
THE ARRANGEMENT: the battery set stacked amidships in an open-top hold, from the tank top to BATT_DECK_TIERS above the
deck; TWO cranes on the centreline on transverse foundations: the aft one at the forward end of the machinery space,
the forward one in a gap just forward of the battery stack; cargo on deck over the machinery space (N_MR_DECK_BAYS);
the azimuth thruster room at the transom, with the aft deck bay partly over it.

This is the only file you need to change for your own ship. main.py, the stage files and the other modules read it.

THE BRIEF: Baseline B, Azores Feeder (0.2 Ship Design Project, p. 5), with Rev. 1 of the scope sheet (26-11-2026)
    geared container ship, 130 TEU at 10 t per TEU, forward superstructure (PSV-type), bow thruster, own cranes
    battery-electric: swappable 20 ft battery containers, two electric motors
    service 11-12 kn; 6-7 kn on the gensets to the dry dock on the mainland or in an emergency; ECA only on that trip
    two island loops and the transit Ponta Delgada - Praia da Vitoria every week; batteries sized for one loop plus
    the transit, swapped at Ponta Delgada and Praia da Vitoria
    Rev. 1: A. operating speed 7 kn; B. azimuth propellers; C. open-top configuration for the battery containers
Other values: the arrangement of the Baseline B GA (lecturer's notes, Nov 2026), the first student program
Hold_Capacity_B_Stages_1_2_3.py, the lecturer workbook Feeder_TS_2511 and the Baseline A program. Every value
marked ASSUMED is a lecturer's assumption: replace it by your own source and say which ones you changed.
"""
from math import radians, sin, cos, asin, sqrt

# ==== STAGE 1. A. THE BRIEF and the designer's choices ================================================================
N_TEU = 130            # total containers (TEU), from the owner's brief (Baseline B)
s_H = 0.30             # share carried in the hold (a choice). Used when a stage file runs alone; main.py sweeps it.
                       # Baseline B: s_H sets Stage 1's bays; Stage 2 adds bays until hold + deck carry N_TEU, so the
                       # hold may take less than N_H and the deck the rest (the KCS-like hull is narrow low down)
S_H_MIN, S_H_MAX = 0.25, 0.45  # main.py: the range of shares in the hold
N_SHARES = 5           # main.py: how many shares, evenly spaced from S_H_MIN to S_H_MAX (both included)
N_ROWS, N_TIERS = 4, 2 # rows across and tiers in the hold, CHOSEN: the ship is too small for the statistics of the
                       # manual (they are printed as a comparison only). 4 rows give B 15.09 m (the GA)
add_row, add_tier = 0, 0   # 0 or 1: one more row or tier than N_ROWS, N_TIERS (the versions of main.py)
DECK_EXTRA_ROWS = 2    # the deck stack is this many columns wider than the hold (GA: 4 in the hold, 6 above the
                       # coaming, the outer columns over the side decks)
N_TD_MAX = 2           # most deck tiers (GA: two; lashing and the GM)

# ==== STAGE 1. B. THE ENDS OF THE SHIP (m), from the GA ==============================================================
# Aft block: the azimuth thruster room at the transom + the machinery space (motors, converters, switchboards). Deck
# bays of cargo stand over the machinery space (N_MR_DECK_BAYS); the aft crane's foundation closes it forward.
L_AP_m = 3.6           # aft peak: the AZIMUTH THRUSTER ROOM at the transom (GA: bulkhead 3.6 m from the AP)
MR_DECK_OVER_AP = True # True: the aft deck bay may stand over the thruster room, up to AFT_CLEAR from the AP (the
                       # arrangement of Baseline B: a shorter ship). The thrusters are then lifted out through hatches
                       # under that bay, with its containers off; the stern mooring station is beside and under it.
                       # False: the thruster-room deck is kept free and the machinery space is longer
AFT_CLEAR = 0.3        # m kept clear forward of the AP for the stern rail (ASSUMED)
L_MR_MIN = 12.6        # machinery space, least length (GA: 3.6 to 16.2 m)
L_CRANE_m = 3.5        # m, the gap a centreline crane foundation takes along the ship (transverse girder) (ASSUMED)
# Forward block: auxiliary machinery space (gensets and bow thruster) and the fore peak, under the forward house
L_AUX_m = 9.0          # auxiliary machinery space (GA: 73.9 to 82.9 m)
L_FP_m = 4.1           # fore peak (GA: collision bulkhead 4.1 m abaft the FP)
FP_MIN = 0.05          # [RULE] collision bulkhead at least 0.05 L abaft the FP (SOLAS II-1/12.1)

# ==== STAGE 1. C. FROM THE GA AND THE REFERENCE SHIP, metres ==========================================================
w_DH, h_CO, c_HC = 2.4, 1.6, 0.49     # wing tank (side deck, about one container wide); hatch coaming; margin under
                                      # the cover. h_CO: the GA draws 2.0 m (the headroom of a walkway under the
                                      # outer deck columns) but D is then 5.20 m and the freeboard fails with the
                                      # battery of one loop + transit; 1.6 m is Baseline A's. A design variable of
                                      # optimize.py (H_CO_RANGE)
H_DB_MIN = 1.5         # m, double bottom used (ASSUMED as the first student program and the GA: ballast and the MGO)
h_DB = 1.5             # m: SET BY STAGE 1 from the breadth, h_db(B) below (this value is only the start)


def h_db(B):
    """[RULE] Double bottom height, SOLAS II-1 Reg. 9.2: h = B/20 m, not less than 0.76 m, need not exceed 2.0 m;
    Baseline B uses H_DB_MIN when it is deeper (ASSUMED)."""
    return max(H_DB_MIN, 0.76, min(2.0, B / 20))


t_cover = 0.6          # hatch cover
n_l = 0                # deck bays over the machinery space carrying CARGO: none (the battery bays are there)
BRIDGE = "forward"     # the house is forward of all the cargo: no sight-line cap on the deck tiers
x_eye, h_eye = 10.8, 1.8   # kept for the stage files (not used with the forward bridge)
x_eye_fwd = 4.0        # m, the eye aft of the FP (ASSUMED); all the cargo is aft of it
K_U = 0.85             # hold utilisation of Stage 1: slots / (bays x rows x tiers). The manual's eq. (8), 0.5 C_B + 0.4
                       # = 0.73, is for large ships; the GA counts 56 slots in 8 bays x 4 x 2 = 0.875 on a hull of B/T 4
                       # (ASSUMED 0.85). None: eq. (8)
C_B_assumed = 0.65     # assumed block coefficient: k_U, the first hull, the start of Stage 3 (Katsoulis gives about
                       # 0.63-0.65 at 12 kn for this ship)

# ==== STAGE 1. D. FROM TABLES AND STANDARDS ===========================================================================
g_BC, g_BF = 0.15, 0.08                        # beam gaps, Table 2.9.2 (lower values)
b_c, h_c = 2.438, 2.591                        # standard 20 ft container (8 ft 6 in): width, height
gap = 0.013                                    # gap added to each tier (m)
g_LB, g_LF, l_c = 0.115, 0.180, 6.058          # cell-guide clearances at the hold ends and between two boxes; 20 ft
t_BH = 0.574                                   # length taken by one transverse bulkhead, per hold (m), as Baseline A
hold_len = 2 * l_c + 2 * g_LB + g_LF + t_BH    # length of one hold (two bays), 13.10 m
bay = hold_len / 2                             # length of one bay, 6.55 m

# ==== STAGE 2. THE HULL FORM (make_hull.py) ===========================================================================
LCB = 0.0              # centre of buoyancy, per cent of L from midship (+ forward): a slow ship, Fn 0.22 (ASSUMED)
deck_pitch = 2.518     # m, container pitch across the deck: 2.438 + 0.08 (GA, Manual Table 2.9.2)
# The parent is the KCS (a container ship of 230 m): with B/T about 4 the hull is outside its range (make_hull warns).
# A PSV-type parent is the subject of SP05; until then the counts of the forebody are those of a KCS-like hull.

# ==== STAGE 3. A. FROM THE BRIEF ======================================================================================
V = 12.0               # knots, the SERVICE speed of the brief (11-12 kn): it sizes the motors, the azimuth units and
                       # the hull (C_B by Katsoulis). The ship SAILS in the island service at V_OP (below)

# ==== THE ROUTE (STU-D1.1): eight ports, two loops and the transit ====================================================
# Positions: harbour entrances, approximate (ASSUMED, read from a map; the group measures the real routes on a chart).
PORT_POS = {"Ponta Delgada": (37.738, -25.665), "Graciosa": (39.052, -27.969), "Pico": (38.524, -28.317),
            "Santa Maria": (36.942, -25.146), "Praia da Vitoria": (38.728, -27.052), "Sao Jorge": (38.680, -28.206),
            "Faial": (38.533, -28.624), "Flores": (39.378, -31.170)}
ROUTE_FACTOR = 1.10    # sailed distance / great circle (ASSUMED: around the islands, port approaches)
LOOP1 = ["Ponta Delgada", "Graciosa", "Pico", "Santa Maria"]          # back to Ponta Delgada
LOOP2 = ["Praia da Vitoria", "Sao Jorge", "Faial", "Flores"]          # back to Praia da Vitoria
SWAP_PORTS = ["Ponta Delgada", "Praia da Vitoria"]                    # battery swap stations (brief)


def nm(a, b):
    """Sailed distance a -> b, nm: great circle (haversine, Earth radius 3,440.065 nm) x ROUTE_FACTOR."""
    la1, lo1, la2, lo2 = map(radians, (*PORT_POS[a], *PORT_POS[b]))
    d = 2 * asin(sqrt(sin((la2 - la1) / 2) ** 2 + cos(la1) * cos(la2) * sin((lo2 - lo1) / 2) ** 2))
    return d * 3440.065 * ROUTE_FACTOR


# One week: loop 1, the transit, loop 2 (the transit alternates direction from week to week; one transit a week).
# Each hub call discharges the exports of its loop, loads the imports and swaps the battery set. The transit carries
# no cargo (ASSUMED). PORTS lists the 8 calls of the week, in order; LEGS the 9 legs.
PORTS = LOOP1 + LOOP2
LEGS = ([(LOOP1[i], LOOP1[(i + 1) % 4]) for i in range(4)] + [(LOOP1[0], LOOP2[0])]
        + [(LOOP2[i], LOOP2[(i + 1) % 4]) for i in range(4)])
DIST = [nm(a, b) for a, b in LEGS]                 # nm, the 9 legs of the week
LOOP_NM = [sum(DIST[0:4]), sum(DIST[5:9])]         # loop 1, loop 2
TRANSIT_NM = DIST[4]                               # Ponta Delgada - Praia da Vitoria
ROUND_NM = sum(DIST)                               # one week
ROUND_DAYS = 7.0                                   # days: both loops and the transit every week (brief)
SEA_MARGIN = 1.03                                  # 3 % more time at sea for weather (as Baseline A)
# TEU loaded and discharged at each call (ASSUMED: the hub loads a full ship of imports, the islands send back half)
LOAD = [130, 15, 30, 20, 130, 20, 30, 15]
DISCH = [65, 30, 55, 45, 65, 40, 55, 35]
TEU_PER_BOX = 1.25     # mostly 20 ft boxes in the island trade (ASSUMED)
CRANES = [2, 2, 2, 2, 2, 2, 2, 2]   # cranes working cargo: at the islands the ship's two cranes; at the hubs the aft
                                    # crane + a mobile harbour crane, the forward crane swaps the batteries (ASSUMED)
CRANE_RATE = 15.0      # moves per hour per crane (Feeder_TS_2511 workbook: 15 moves/h)
SWAP_RATE = 12.0       # battery moves per hour of the ship's crane (ASSUMED); a swap is 2 moves per container
T_FIXED = [2.0, 1.5, 1.5, 1.5, 2.0, 1.5, 1.5, 1.5]   # h per call: pilot, mooring, papers, lashing (ASSUMED)
BUFFER = 6.0           # h kept spare in the week for delays (ASSUMED, as Baseline A)
DAYS_OFF = 14          # days a year out of service (ASSUMED: the yearly trip to the mainland and repairs)

# ==== THE OPERATING SPEED ============================================================================================
# Rev. 1: the ship operates at 7 kn. The week needs a speed of its own: V_WEEK = SEA_MARGIN x the week's distance /
# (the week - the hours in port - BUFFER). main.py runs at V_OP = V_OP_SET and REPORTS whether the week is kept;
# optimize.py sweeps V_OP (V_OP_RANGE) and keeps only the ships that complete both loops in one week (D6).
V_OP_SET = 7.0         # kn, Rev. 1 of the scope sheet


def operating_speed(n_bat=None):
    """The boxes, the port hours and the speed the week needs (V_WEEK). n_bat: battery containers swapped at
    each hub (None: no swap time yet). Called once here and again by economics.py with the closed ship's batteries."""
    global BOXES, T_PORT, V_WEEK
    BOXES = [(LOAD[i] + DISCH[i]) / TEU_PER_BOX for i in range(len(PORTS))]
    T_PORT = []
    for i, p in enumerate(PORTS):
        t_cargo = BOXES[i] / (CRANES[i] * CRANE_RATE)
        t_swap = 2 * n_bat / SWAP_RATE if (n_bat and p in SWAP_PORTS) else 0.0
        T_PORT.append(T_FIXED[i] + max(t_cargo, t_swap))   # at the hubs the forward crane swaps while cargo is worked
    V_WEEK = SEA_MARGIN * ROUND_NM / (ROUND_DAYS * 24 - sum(T_PORT) - BUFFER)


operating_speed()
V_OP = V_OP_SET        # kn, the operating speed of the run: main.design sets it from x (optimize.py sweeps it)

# ==== DEADWEIGHT (deadweight.py): cargo + batteries + MGO + stores ====================================================
t_per_TEU = 10.0       # t per TEU, design (homogeneous) weight: 1 300 t of cargo (brief)
CREW = 10              # crew (ASSUMED: small feeder, own cranes)
CREW_T = 0.135         # t per person, crew and luggage (Lecture 3.1)
PROV_T_DAY = 0.010     # t per person per day, provisions
FW_T_DAY = 0.135       # t per person per day, fresh water
STORES_DAYS = 14.0     # days of provisions and water on board (ASSUMED: two weeks)
LUB_T = 2.0            # t of lubricating and hydraulic oil (azimuth units, gensets, cranes) (ASSUMED)
RHO_FW, RHO_LO, RHO_GO = 1.000, 0.90, 0.85   # t/m3: fresh water, lubricating oil, MGO
TANK_ALLOW = 0.04      # tank volume over the liquid's: 98 % filling and about 2 % structure (ASSUMED)
TOL_DWT = 5.0          # t: the deadweight has settled when it moves less than this between rounds
DWT = None             # set by main.py in every round (Stage 3 reads it): do not give it here

# ==== THE BATTERY (battery.py): sized for one loop plus the transit, at V_OP ==========================================
E_BAT = 2.8            # MWh per 20 ft battery container, nominal (lecturer)
m_BAT = 25.0           # t per battery container (lecturer; to confirm with the supplier)
DoD = 0.80             # depth of discharge used (ASSUMED)
AGEING = 0.90          # capacity left at the end of the battery's life (ASSUMED)
BAT_RESERVE = 1.20     # energy reserve on the loop: weather and a missed swap of a few hours (ASSUMED)
ETA_BAT = 0.97         # battery discharge, DC side (ASSUMED)
ETA_CONV, ETA_MOTOR = 0.98, 0.96   # converter (drive) and electric motor (ASSUMED, typical values)
ETA_CHARGE = 0.95      # shore charger to battery (ASSUMED), for the electricity bought
N_BAT_START = 16       # the first round's batteries (the GA's 16 slots); battery.py replaces it
N_BAT = N_BAT_START    # the battery containers of the round: SET BY main.py (Stage 1 reads it for the aft block)
N_BB = None            # the battery bays of the round: SET BY main.py (None: as many as N_BAT needs)
# THE BATTERY STACK: an open-top hold in the middle of the cargo length, the containers stacked in cell guides from the
# tank top, the hold's rows and tiers + BATT_DECK_TIERS above the deck, no hatch covers; the forward crane stands in a
# gap (L_CRANE_m) just forward of it
BATT_BAY_H = 6.55      # m, one bay of the battery hold (a 20 ft box, its guides and its share of the bulkheads)
BATT_BH = 0.6          # m, the extra watertight (A-60) bulkhead that closes the battery hold (ASSUMED)
BATT_DECK_TIERS = 2    # battery tiers above the hold tiers, in open-top cell guides above the deck
BATT_AFT_BAYS = None   # cargo bays aft of the battery stack (even); None: half the holds, rounded up
N_MR_DECK_BAYS = 2     # deck bays of cargo over the machinery space, on raised covers, between the aft crane's
                       # foundation and AFT_CLEAR (or the thruster room's bulkhead); the machinery space is made long
                       # enough for them (a design variable of optimize.py: MR_BAYS_RANGE)
VCG_BAT = 0.45         # centre of gravity of a battery container, share of its height (ASSUMED)
KW_BAT_AUX = 1.5       # kW per battery container: cooling, HVAC, battery management (ASSUMED)

# ==== THE MAINLAND TRIP (gensets, MGO), SP02.6 ========================================================================
V_TR = 7.0             # kn on the gensets (brief: 6-7 kn)
MAINLAND_NM = 780.0    # nm, Ponta Delgada - Lisbon one way (Baseline A route); the MGO is bunkered again there
TRIPS_YEAR = 0.8       # mainland trips a year: there and back every 2.5 years for dry dock (ASSUMED)
FUEL_RESERVE = 0.30    # reserve on the MGO (Papanikolaou 2.15.7: C = 1.2 to 1.4)
SFC_AE = 220.0         # g/kWh of MGO, gensets at about 85 % load (ASSUMED, check maker)
N_DG = 2               # gensets: ONE must run both motors at V_TR with the sea margin (SP02.6), the other stands by
GEN_SIZES = [150, 200, 250, 300, 350, 400, 450, 500, 600]   # kWe, standard ratings (ASSUMED list)
DG_MAX_LOAD = 0.85     # a genset runs at no more than this share of its rating (as Baseline A)

# ==== ELECTRIC LOAD (battery.py, STU-D3.3) ============================================================
# (consumer group, installed kW, load factor at sea, manoeuvring, in port), as Baseline A (Klein Woud and Stapersma
# 2002, 3.5). A kW given as a text is worked out: "prop_aux" = PROP_AUX x installed motor kW, "thruster" = the bow
# thruster, "ballast" = the ballast pumps, "reefers" = the plugs, "batteries" = KW_BAT_AUX x the battery containers.
CONSUMERS = [("propulsion auxiliaries (cooling, pumps)", "prop_aux", 0.85, 0.6, 0.05),   # (ASSUMED)
             ("azimuth units: steering hydraulics",       30.0,       0.5,  0.8, 0.0),    # (ASSUMED)
             ("accommodation, HVAC, galley",              60.0,       0.6,  0.6, 0.6),    # 10 crew (ASSUMED)
             ("navigation, communication, lighting",      20.0,       1.0,  1.0, 0.5),    # (ASSUMED)
             ("mooring winches, windlass",                60.0,       0.0,  0.4, 0.1),    # (ASSUMED)
             ("bow thruster",                             "thruster", 0.0,  0.8, 0.0),    # (ASSUMED load factors)
             ("ballast pumps",                            "ballast",  0.1,  0.2, 0.5),    # (ASSUMED load factors)
             ("bilge, fire, compressors, workshop",       20.0,       0.3,  0.5, 0.3),    # (ASSUMED)
             ("battery cooling and management",           "batteries", 1.0, 1.0, 1.0),    # (ASSUMED)
             ("reefer containers",                        "reefers",  1.0,  1.0, 1.0)]    # the average draw
PROP_AUX = 0.02        # kW of propulsion auxiliaries per kW of installed motor power (ASSUMED)
N_REEFERS = 10         # reefer plugs, about 8 % of the slots (ASSUMED)
KW_REEFER = 4.4        # kW per reefer, average (as Baseline A)
F_THRUSTER = 0.10      # kN per m2 of L x T, bow thruster (as Baseline A, Papanikolaou 2026, 5.4)
C0_THRUSTER = 0.150    # kN per kW, specific thrust of a bow thruster
N_BALLAST_PUMPS, BALLAST_HEAD, PUMP_ETA, BALLAST_PUMP_FLOW = 2, 25.0, 0.70, 150.0   # m, -, m3/h each (ASSUMED)
T_MAN = 0.75           # h manoeuvring per call, in and out (ASSUMED: azimuth units, short approaches)
P_MAN_PROP = 0.15      # share of the installed motor power used while manoeuvring (ASSUMED)
CRANE_KWH_MOVE = 6.0   # kWh per crane move (Feeder_TS_2511 workbook)
SHORE_AT_HUBS = True   # at the swap ports the ship takes its hotel load from the shore while it swaps (ASSUMED)

# ==== STAGE 3. B. LIGHT SHIP (Manual 6.3 to 6.5; the electric plant ASSUMED) ==========================================
C_N = 426.0            # Admiralty constant (first student program, calibrated at 12 kn): only the check printed beside
                       # Holtrop-Mennen, and stage3.py run without a hull
C_ST, C_1 = 0.093, 0.25          # Schneekluth steel constant; C_BD constant (0.25 small flare, as the student program)
K_OT, R_frac = 0.36, 0.02        # outfit, t per m2; reserve margin (Manual 6.5)
C_DH = [57, 55, 52, 53, 40]      # deckhouse weights, kp per m3, layers I-IV and wheelhouse (Manual 6.3)
dh_l, dh_layers = 12.0, 3        # forward house: length (m) and layers (two accommodation tiers and the wheelhouse,
                                 # GA) (ASSUMED)
H_LAYER = 2.6          # m, height of one deckhouse layer (as Baseline A's tonnage)
ENGINE_LOAD = 0.90     # service power / installed motor power (a 10 % margin, as Baseline A)
K_EM = 0.040           # t per kW of installed motor power: motors, converters, the two azimuth units (ASSUMED)
K_GEN = 0.015          # t per kW of genset rating (ASSUMED)
K_BT = 0.010           # t per kW of bow thruster (ASSUMED)
MACH_AUX_T = 20.0      # t: pumps, switchboards, piping of the machinery spaces (ASSUMED)
BATT_FIX_T, BATT_FIX_SLOT = 20.0, 0.8   # t: DC grid, protection, fire system; + t per battery slot: cell guides and
                                        # connection points of the open-top cells (ASSUMED)
CRANE_LIST = [("aft crane", 48.0, 21.0, 30.0),      # (name, mass t, jib m, SWL t): on the centreline at the forward
              ("forward crane", 48.0, 21.0, 30.0)]  # end of the machinery space, and in the gap forward of the battery
                       # stack (ASSUMED: a 30 t x 30 m heavy-duty crane weighs 76 t, MacGregor K3030-4; the jib is the
                       # least that reaches every stack of Baseline B, 20.2 m, rounded up: check the crane maker)
KG_CRANE = 5.0         # m, centre of gravity of a crane above the main deck (ASSUMED, the student program)

# ==== STAGE 3. C. THE POWER (power.py): Holtrop-Mennen, TWO azimuth units =============================================
N_AZ = 2               # azimuth propellers (Rev. 1 B): Holtrop's TWIN-SCREW w, t and eta_R (Holtrop 1984)
ETA0 = 0.60            # open-water efficiency of the propeller (STU-D3.3: 0.60)
ETA_SG = 0.95          # the azimuth unit's two bevel gears: motor shaft -> propeller (ASSUMED); P_B = motor shaft
SEA_POWER = 0.10       # sea margin on the power (as Baseline A)
K2_APP = 3.0           # 1 + k2 of the azimuth unit housing and strut (Holtrop 1984: strut bossings 3.0) (ASSUMED)
K_POD = 1.5            # wetted area of one azimuth unit below the hull = K_POD x Dp^2 (ASSUMED)
C_STERN = 0.0          # afterbody shape (ASSUMED: normal)
DP_T = 0.65            # propeller diameter / draught (ASSUMED, as the student program)
Z_BLADES = 4           # blades
P_D_RATIO = 1.0        # pitch ratio in Holtrop's twin-screw eta_R (ASSUMED; SP02 sets it)
K_KELLER, AE_MIN = 0.10, 0.30  # Keller's constant for twin screws (0 to 0.10); the least blade area ratio
SHAFT_H = 0.55         # height of the shaft above the keel / propeller diameter (ASSUMED)
D_THRUSTER, C_BTO = 1.24, 0.003  # bow thruster tunnel (GA); its resistance coefficient (Holtrop 1984)
N_BOW_THRUSTERS = 1
RUDDER_L, RUDDER_H = 0.0, 0.0    # no rudders: the azimuth units steer
SPEED_CURVE = (4.0, 14.0, 1.0)   # kn: from, to and step of the speed-power curve (SP02.1: 4 to 14 kn)

# ==== CONTROL (main.py) ===============================================================================================
MAX_ROUNDS = 8
MAX_PASSES = 50
TOL_CB, TOL_T = 0.003, 0.05
SHOW_PASSES = False
SHOW_ROUNDS = False

# ==== STAGE 4. STABILITY (stage4.py, main.py) ========================================================================
GM_MIN = 0.30          # m, minimum GM at departure and arrival (as Baseline A, Papanikolaou 2.18.7)
GM_HIGH = 1.50         # m: above it the ship is stiff (a note); small ships carry more GM than Baseline A's 0.60
KG_ST, KG_OT, KG_M = 0.59, 0.955, 0.41   # KG of steel, outfit, machinery as shares of D_S (Table 2.19)
KG_RES = 1.2
VCG_BOX = 0.45         # centre of gravity of a container, share of its height
KG_STORES = 0.60       # water, stores, crew, share of D (ASSUMED)
ARRIVAL = 0.10         # share of the stores left at arrival (the MGO stays: it is for the mainland trip)
GM0_IS = 0.15
FS_L = 6.0             # m, one slack fresh-water tank each side at arrival (ASSUMED)
TANK_NET = 0.97
RHO_BW = 1.025
BALLAST_MODE = "add_to_dwt"
TOL_BALLAST = 10.0
MAX_BALLAST_ROUNDS = 10
REACH_MARGIN = 0.0     # m kept between the farthest stack (hook to its centre) and the jib length (ASSUMED)
WALK_H = 2.0           # m, headroom wanted on the side-deck walkway under the outer deck columns (ASSUMED; check the
                       # class or flag rule for passages)
WING_GIRDER = 0.6      # m, depth of the girder that carries the outer deck columns over the side deck (ASSUMED)
HEEL_MAX = 5.0         # deg, the heel accepted while a crane lifts (ASSUMED: check against class and the crane maker)
ANTI_HEEL_T = 40.0     # t of water the anti-heeling system moves between the wing tanks (ASSUMED)
LIFTS = [("battery container", 25.0, 15.8),          # (what the crane holds, t, m from the centreline over the
         ("cargo box", 24.0, 15.8)]                    # quay: a box 7 m off the side, B/2 + 7) (ASSUMED)
CRANE_HEAD_Z = 12.0    # m above the main deck, the jib head holding the load (ASSUMED, GA cranes)

# ==== MAIN. THE CANDIDATES (main.py) ==================================================================================
COMBOS = [(0, 0), (0, 1), (1, 0), (1, 1)]   # (add_row, add_tier): 4 or 5 rows, 2 or 3 tiers in the hold

# ==== STAGE 4. FREEBOARD (freeboard.py): ICLL 1966/88, type B =========================================================
FB_TYPE = "B"
FB_LF = 1.022
FB_C4 = C_1
FB_TDECK = 0.012       # m, deck stringer plate (ASSUMED, a smaller ship)
FB_E = 0.15            # effective length of enclosed superstructures / L: the forward house (dh_l) (ASSUMED)
FB_FC_H = 4.0          # m, height of the bow block above the freeboard deck at the FP (GA: about 9.2 m above base)
FB_C_WF = 0.78

# ==== ECONOMICS (economics.py) ======================================================================================
# Money in EUR. [DESIGN] from the ship, [EQUIPMENT] from the equipment, [YARD] from the yard or the market, [ASSUMED]
# a value of this program to replace with your own and its source.
FX = 1.0989            # USD per EUR, ECB reference rate (as Baseline A)
OC_DAY_EUR = 4500.0    # EUR per working day: crew of 10, insurance, repairs, management (ASSUMED)
PRICE_EL = 0.18        # EUR per kWh charged at the swap stations (ASSUMED: Azores tariff for large consumers)
SWAP_FEE = 150.0       # EUR per battery container swapped (handling at the station) (ASSUMED)
PRICE_BAT_KWH = 350.0  # EUR per kWh of a containerised battery system (ASSUMED, check a supplier)
N_SETS = 3             # battery sets in the rotation: one on board, one charging at each swap station (see README)
BAT_LIFE = 10          # years, life of a battery set (ASSUMED); the sets are paid as a yearly charge over it
PRICE_MGO_USD = 1191.0 # USD/t of MGO (as Baseline A, Nov 2026)
PD_CALL = [3000, 1500, 1500, 1500, 3000, 1500, 1500, 1500]   # EUR per call: port and light dues (ESTIMATE)
TP_CALL = [2500, 1000, 1000, 1000, 2500, 1000, 1000, 1000]   # EUR per call: pilotage, mooring (ESTIMATE)
CHC_BOX = 120.0        # EUR per box moved: stevedores on the ship's cranes (ASSUMED)

# ---- tonnage (as Baseline A)
S_F, S_A = 0.0, 0.0
CAMBER, C3 = 0.0, 0.55
ERECTION_LAYER = H_LAYER
ERECTIONS = [("forward house and bow block", dh_l, 15.0, dh_layers * ERECTION_LAYER),
             ("wheelhouse", 6.0, 10.0, 2.6)]   # (name, length, breadth, height) m (ASSUMED boxes, GA)
K_HOLD = 0.62
N1_PAX, N2_PAX = 0, 0

# ---- building cost (Newbuilding_Cost_Basic.py, the nine groups, adapted to the electric plant)
LABOUR_COST = 30.0
PASSENGERS = 0
CABIN_AREA = 180.0                 # [DESIGN] cabins, m2 (ASSUMED: 10 crew)
MH_PER_T, F1, WASTE = 45.0, 0.15, 0.08   # [YARD] a small ship takes more hours per tonne (ASSUMED)
STEEL_PRICE = 750.0
N_DELIVERIES, COST_DELIVERY = 10, 2000.0
S_UW, S_AW, S_IN = 1700.0, 1300.0, 9000.0    # [DESIGN] painted areas, m2 (ASSUMED)
T_UW, T_AW, T_IN = 300.0, 250.0, 200.0
N_ANCHORS, ANCHOR_T = 2, 1.5
CHAIN_D, CHAIN_LEN, CHAIN_GRADE = 34.0, 440.0, 2
WINDLASS_CHAIN_D, CAPSTAN_T = 34.0, 5.0
WINCH_PULL_KN, WINCH_DRUMS = 60.0, 2
DECK_LABOUR_FIX = True
RATE_MOTOR_KW = 120.0              # [EQUIPMENT] EUR per kW, electric motor (ASSUMED)
RATE_CONV_KW = 80.0                # [EQUIPMENT] EUR per kW, frequency converter (ASSUMED)
RATE_AZ_KW = 350.0                 # [EQUIPMENT] EUR per kW, azimuth unit with propeller (ASSUMED)
N_COMPRESSORS, COMPRESSOR_FLOW = 1, 30.0
N_FUEL_PUMPS, FUEL_PUMP_FLOW = 1, 5.0
N_LO_PUR, LO_PUR_FLOW = 1, 0.5
BILGE_PUMP_FLOW, FIRE_PUMP_FLOW = 40.0, 50.0
PROTECTED_VOLUME = 900.0           # [DESIGN] machinery spaces with fixed fire-fighting, m3 (ASSUMED)
LATERAL_AREA = 600.0               # [DESIGN] lateral wind area, m2 (ASSUMED)
DG_CYL, DG_BORE, DG_RPM = 6, 135.0, 1800.0   # [EQUIPMENT] high-speed gensets (ASSUMED)
COLD_STORE_M3 = 20.0
N_FW_GEN, FW_GEN_T_DAY = 0, 0.0    # no fresh-water generator: water from the shore every week (ASSUMED)
NAV_LEVEL = "medium"
BOATS = dict(ROWBOATS=(0, 0), OPEN_BOATS=(1, 6), SEMI_CLOSED=(0, 0), CLOSED_BOATS=(0, 0),
             FIRE_RES_BOATS=(0, 0), LIFERAFTS=(2, 12))
RATE_BATT_SLOT, LAB_BATT = 60000.0, 0.30     # EUR per battery slot: cell, connection, cooling, protection (ASSUMED)
BATT_SYSTEM_EUR = 1.2e6                      # EUR: DC grid, switchboards, energy management, gas detection (ASSUMED)
RATE_CELL_TEU, LAB_CELL = 500.0, 0.30        # EUR per TEU in the hold, cell guides (as Baseline A)
RATE_SCR_KW = 45.0                           # EUR per kW of genset, SCR for NOx Tier III in the ECA (ASSUMED)
DESIGN_ENGINEERING, CLASS_CERTIFICATION, YARD_OVERHEADS, CONTINGENCY, PROFIT = 0.08, 0.02, 0.15, 0.05, 0.08

# ---- finance (as Baseline A)
DISCOUNT = 0.08
LIFE = 25
LOAN_SHARE, LOAN_RATE, LOAN_YEARS = 0.70, 0.055, 12
SCRAP_USD_LDT = 270.0
FREIGHT_SCAN = [0.8, 0.9, 1.0, 1.1, 1.2]

# ==== COMPLIANCE (compliance.py) =====================================================================================
CONTRACT_YEAR = 2027
DELIVERY_YEAR = 2029
GRID_CO2 = 0.55        # kg CO2 per kWh of the Azores grid (ASSUMED: mostly fuel oil with geothermal; check EDA)
MGO_CO2 = 3.206        # t CO2 per t of MGO (MEPC.364(79))
MGO_S = 0.10           # % sulphur of the MGO in the ECA
ECA_TIER3_CONTRACT = 2027   # [RULE] NOx Tier III in the North-East Atlantic ECA, MEPC.407(84) (as Baseline A)
ECA_MAINLAND_NM = 200.0     # nm of the mainland trip inside the ECA (ASSUMED, as Baseline A)
# Port draught limits (STU-D7.3): NOT KNOWN to the lecturer. None = to be found by the group (STU-D1.1), each with
# its source. The draught at every call is reported against them when they are given.
PORT_T_MAX = {p: None for p in PORT_POS}

# ==== OPTIMIZATION (optimize.py, STU-D6): the least battery that completes both loops in one week ====================
V_OP_RANGE = [7.0, 7.5, 8.0, 8.5, 8.75, 9.0, 9.5, 10.0]   # kn, the operating speeds tried
H_CO_RANGE = [1.0, 1.6, 2.0]                         # m, the coaming heights tried (they set D)
OPT_SHARES = [0.25]    # the share of the sweep (s_H moves nothing in Baseline B: Stage 2 sets the bays)
MR_BAYS_RANGE = [2]          # deck bays over the machinery space: 2, the chosen arrangement of Baseline B ([1, 2] to
                             # let D6 choose; with 1 the ship is 0.7 m shorter and carries 14 TEU less on deck)
BATT_AFT_RANGE = [4, 6]   # cargo bays aft of the battery stack (the position of the stack)
HM_RANGE = {"Fn": (0.0, 0.30), "C_P": (0.55, 0.75), "L/B": (5.0, 7.5), "B/T": (2.4, 4.0)}   # Holtrop-Mennen's data
                       # (ASSUMED as general cargo ships; to check in Holtrop 1984): information, not a constraint
TORNADO = 0.10
TORNADO_STEP = {"ENGINE_LOAD": 0.05}
TORNADO_INPUTS = ["E_BAT", "m_BAT", "BAT_RESERVE", "CRANE_RATE", "ROUTE_FACTOR", "PRICE_EL", "PRICE_BAT_KWH",
                  "STEEL_PRICE", "OC_DAY_EUR", "DISCOUNT", "SEA_POWER", "ETA0", "t_per_TEU"]
