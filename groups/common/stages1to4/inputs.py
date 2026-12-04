"""inputs.py : EVERY input of the hold-capacity project, by stage, and where each number comes from.

This is the only file you need to change for your own ship. main.py, the stage files and deadweight.py read it.

THE BRIEF: Baseline A, Azores Express (0.2 Ship Design Project, slide 4)
    container ship, gearless, 1 300 TEU, forward superstructure, aft engine room, bow thruster
    Lisbon - Ponta Delgada - Praia da Vitoria - Lisbon, one round voyage a week
    18-19 kn (7-8 kn on the generators through a PTI); dual-fuel HFO/LNG, single shaft, LNG in tanks or tank containers aft
    the owner gives NO deadweight: it is built up from the cargo, the fuel and the stores (deadweight.py)
Other values: the reference ship of the Design Manual (a 596 TEU feeder, as in the Week 3 programs) and the voyage model
of Baseline A (Voyage_Model_A_Basic.py). Replace them by your own reference ships and say which you changed.
"""

# ==== STAGE 1. A. THE BRIEF and the designer's choices =================================================================
N_TEU = 1300           # total containers (TEU), from the owner's brief (Baseline A)
s_H = 0.45             # share carried in the hold (a choice). Used when a stage file runs alone; main.py sweeps it:
S_H_MIN, S_H_MAX = 0.30, 0.50  # main.py: the range of shares in the hold (the manual sweeps 0.30 to 0.50)
N_SHARES = 10          # main.py: how many shares, evenly spaced from S_H_MIN to S_H_MAX (both included)
add_row, add_tier = 1, 1   # 0 or 1: one more row or tier than the whole number of step 3

# ==== STAGE 1. B. FROM SIMILAR SHIPS: the lengths at the ends of the ship ==============================================
# In metres (USE_RATIOS = False) or as fractions of the length L (USE_RATIOS = True).
USE_RATIOS = False
L_AP_m, L_ER_m, L_FP_m = 4.0, 17.6, 15.1     # aft peak, engine room, fore peak (m)
r_AP, r_ER, r_FP = 0.035, 0.156, 0.134       # the same three as fractions of L

# ==== STAGE 1. C. FROM A REFERENCE SHIP (Design Manual I.3, I.5, III.1), metres ========================================
w_DH, h_DB, h_CO, c_HC = 2.1, 0.8, 1.6, 0.49   # double hull, double bottom, coaming, margin under the hatch cover
t_cover = 0.6                                  # hatch cover
n_l = 2                                        # deck bays over the engine room
x_eye, h_eye = 10.8, 1.8                       # officer's eye: distance from the stern, height above the bridge deck
C_B_assumed = 0.68                             # assumed block coefficient: k_U, the first hull, the start of Stage 3

# ==== STAGE 1. D. FROM TABLES AND STANDARDS ============================================================================
g_BC, g_BF = 0.15, 0.08                        # beam gaps, Table 2.9.2 (lower values)
b_c, h_c = 2.438, 2.896                        # high-cube container: width, height
gap = 0.013                                    # gap added to each tier (m)
# ADAPTED (update 3): the bay is no longer a fixed input of 6.55 m. It is built from its parts. One hold is two
# 20 ft bays in one set of cell guides, plus the space for one transverse bulkhead:
#     hold_len = 2 l_c + 2 g_LB + g_LF + t_BH        bay = hold_len / 2
g_LB, g_LF, l_c = 0.115, 0.180, 6.058          # cell-guide clearances at the hold ends and between the two boxes;
                                               # 20 ft container length (m). MOVED here from Stage 3. B (update 3)
t_BH = 0.574           # ADDED (update 3): length taken by one transverse bulkhead, per hold (m). 0.574 gives back the
                       # 6.55 m bay of the earlier releases; a real box or corrugated bulkhead takes 0.8 to 1.2 m
hold_len = 2 * l_c + 2 * g_LB + g_LF + t_BH    # ADDED (update 3): length of one hold, 13.10 m
bay = hold_len / 2                             # ADAPTED (update 3): length of one bay, 6.55 m

# ==== STAGE 2. THE HULL FORM (make_hull.py) ============================================================================
LCB = -1.0             # centre of buoyancy, per cent of L from midship (+ forward); the KCS has about -0.7
deck_pitch = 2.464     # m, container pitch across the deck

# ==== STAGE 3. A. FROM THE BRIEF =======================================================================================
V = 18.5               # service speed, knots (the brief: 18-19 kn)

# ==== DEADWEIGHT (deadweight.py): not given by the owner, built up from the brief ======================================
t_per_TEU = 10.0       # t per TEU, design (homogeneous) weight: 1 300 x 10 = 13 000 t of cargo, as Weight_and_CoG_Basic.py
                       # (the voyage model uses 12 t per LOADED TEU, but the ship sails part empty)
ROUND_NM = 1709.0      # nm, one round voyage: 780 + 92 + 837 (Voyage_Model_A_Basic.py)
ROUND_DAYS = 7.0       # days, one round voyage a week
SEA_MARGIN = 1.03      # 3 % more time at sea for weather (voyage model)
VOYAGES_ON_BOARD = 1.3 # fuel carried for 1.3 round voyages (voyage model: the LNG tanks) (ASSUMED)
SFOC_LNG = 147.0       # g/kWh, main engine in gas mode (ASSUMED, voyage model)
PILOT = 1.0            # g/kWh of gas oil as pilot fuel (ASSUMED, voyage model)
AUX_T_DAY = 2.5        # t of gas oil a day in the generators (ASSUMED, voyage model)
STORES = 300.0         # t of water, stores, crew and constants (voyage model)
P_START = 9605.0       # kW, the power used for the fuel of the FIRST round only (voyage model); then Stage 3 gives it
TOL_DWT = 20.0         # t: the deadweight has settled when it moves less than this between rounds
DWT = None             # set by main.py from deadweight.py in every round (Stage 3 reads it): do not give it here

# ==== STAGE 3. B. FROM THE REFERENCE SHIP AND THE MANUAL (sections 6.1 to 6.6) =========================================
C_N = 403.0                       # Admiralty constant of the reference ship (Manual 6.1)
# g_LB, g_LF, l_c: MOVED to Stage 1. D (update 3); Stage 3 still uses them for the hatch coamings, eq. (6)
C_ST, C_1 = 0.093, 0.25           # Schneekluth steel constant; C_BD constant (Manual 6.3)
K_OT, R_frac = 0.36, 0.02         # outfit, t per m2; reserve margin (Manual 6.5)
C_DH = [57, 55, 52, 53, 40]       # deckhouse weights, kp per m3, layers I-IV and wheelhouse (Manual 6.3)
dh_l, dh_layers = 12.0, 5         # deckhouse length (m) and number of layers
rpm, mach_exp = 500.0, 1.0        # engine speed; exponent of the machinery weight as printed in the Manual (eq. 28)

# ==== CONTROL (main.py) ================================================================================================
MAX_ROUNDS = 6         # hull -> count -> close; a loop must have a limit
MAX_PASSES = 50        # passes of the draught loop of Stage 3
TOL_CB, TOL_T = 0.003, 0.05       # MOVED if the closed C_B or T differ more than this from the hull's
SHOW_PASSES = False    # True: print every pass of the draught loop
SHOW_ROUNDS = False    # True: print every round of every share (long); False: one line per share and the table

# ==== STAGE 4. STABILITY (stage4.py, main.py) ==== ADDED with Stage 4: the lines above are those of the Stages 1-3 release
# ==========================================================================
GM_MIN = 0.30          # m, minimum GM at departure and arrival (Papanikolaou 2.18.7: not less than about 0.30-0.35 m;
                       # the IS Code 2008 minimum is 0.15 m)
GM_HIGH = 0.60         # m, upper end of Table 2.39 for container ships: above it the ship is stiff (only a note)
KG_ST, KG_OT, KG_M = 0.59, 0.955, 0.41   # KG of steel, outfit, machinery as shares of D_S (Table 2.19)
KG_RES = 1.2           # the reserve sits 20 % above the KG of the groups
VCG_BOX = 0.45         # centre of gravity of a container, share of its height above its base (ASSUMED)
KG_LNG = 0.60          # LNG tanks aft, share of D (ASSUMED: type C tanks over the tank top)
KG_STORES = 0.60       # water, stores, crew, share of D (ASSUMED)
ARRIVAL = 0.10         # share of fuel and stores left at arrival
GM0_IS = 0.15          # m, IS Code minimum initial GM, checked in the two BALLAST conditions (information only)   # ADDED (update 2)
FS_L, RHO_GO = 10.0, 0.85   # one slack gas-oil double-bottom tank each side at arrival: length (m), density (t/m3)
TANK_NET = 0.97        # share of a ballast tank's moulded volume that holds water (frames, girders) (ASSUMED)
RHO_BW = 1.025         # t/m3, sea water ballast
BALLAST_MODE = "add_to_dwt"   # "add_to_dwt": ballast is deadweight, Stage 3 closes the ship again (new T, Delta, power)
                              # "keep_draught": the ship keeps its draught; the same weight of containers stays ashore
TOL_BALLAST = 20.0     # t: the ballast has settled when it moves less than this between rounds
MAX_BALLAST_ROUNDS = 10        # rounds Stage 4 -> Stage 3; a loop must have a limit

# ==== MAIN. THE CANDIDATES (main.py) ==================================================================================
# ADDED with Stage 4: main.py sweeps these (add_row, add_tier) versions for every share, 4 x N_SHARES candidates.
# They replace, in main.py only, the line "add_row, add_tier = 1, 1" of Stage 1 above (stage1.py run alone still uses it).
COMBOS = [(0, 0), (0, 1), (1, 0), (1, 1)]

# ==== STAGE 4. FREEBOARD (freeboard.py): ICLL 1966/88, type B, as Freeboard_Basic.py ==================================
FB_TYPE = "B"          # "A": liquid cargo in bulk only; "B": all other ships
FB_LF = 1.022          # freeboard length / L_PP (ASSUMED)
FB_C4 = 0.40           # flare above the waterline, C_B at 0.85 D: 0.25 small, 0.40 large (container ships)
FB_TDECK = 0.015       # m, deck stringer plate
FB_E = 0.07            # effective length of enclosed superstructures / L: a forecastle of 0.07 L (ASSUMED)
FB_FC_H = 2.6          # m, height of the forecastle above the freeboard deck (ASSUMED)
FB_C_WF = 0.78         # waterplane coefficient of the fore body at 0.85 D (ASSUMED)
