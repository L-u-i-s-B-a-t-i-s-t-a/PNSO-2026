"""inputs.py : EVERY input of the hold-capacity project, by stage, and where each number comes from.

This is the only file you need to change for your own ship. main.py, stage1.py, stage2.py and stage3.py read it.
(Default values: the 596 TEU feeder of the Design Manual, Baseline A.)
"""

# ==== STAGE 1. A. THE BRIEF and the designer's choices =================================================================
N_TEU = 596            # total containers (TEU), from the owner's brief
s_H = 0.45             # share carried in the hold (a choice; the manual sweeps 0.30 to 0.50)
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
gap, bay = 0.013, 6.55                         # gap added to each tier; length of one bay

# ==== STAGE 2. THE HULL FORM (make_hull.py) ============================================================================
LCB = -1.0             # centre of buoyancy, per cent of L from midship (+ forward); the KCS has about -0.7
deck_pitch = 2.464     # m, container pitch across the deck

# ==== STAGE 3. A. FROM THE BRIEF =======================================================================================
V = 16.5               # service speed, knots
DWT = 8893.0           # deadweight, t (fixed by the brief of the Manual)

# ==== STAGE 3. B. FROM THE REFERENCE SHIP AND THE MANUAL (sections 6.1 to 6.6) =========================================
C_N = 403.0                       # Admiralty constant of the reference ship (Manual 6.1)
g_LB, g_LF, l_c = 0.115, 0.180, 6.058          # guide clearances and 20 ft container length (m)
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
