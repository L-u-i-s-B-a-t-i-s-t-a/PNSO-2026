# Gross and net tonnage in preliminary design: an estimate from the main dimensions.
#
# The International Convention on Tonnage Measurement of Ships, 1969 (ITC 69), Annex I:
#   GT = K1 x V                     K1 = 0.2 + 0.02 log10(V)     V  = volume of all enclosed spaces, m3
#   NT = K2 x Vc x (4d/3D)^2        K2 = 0.2 + 0.02 log10(Vc)    Vc = volume of the cargo spaces, m3
#        + K3 x (N1 + N2/10)        K3 = 1.25 (GT + 10 000) / 10 000
#   with (4d/3D)^2 <= 1,  K2 x Vc x (4d/3D)^2 >= 0.25 GT,  NT >= 0.30 GT,  N1 = N2 = 0 if N1 + N2 < 13.
#
# Before the lines plan exists, V and Vc are estimated (Papanikolaou 2026, section 2.17.2, method B.3, Schneekluth):
#   V_UD = L B D C_BD + sheer + camber + hatchways      volume of the hull below the upper deck
#   C_BD = C_B + C4 (D - T)/T (1 - C_B)                block coefficient up to the depth D
#   V    = V_UD + volume of the erections (forecastle, deckhouse, casing)
#   Vc   = k x (V_UD - hatchways) + hatchways           holds: k = 0.60 to 0.77 of the hull below the upper deck
#
# Change only sections 1 to 3. Units: m, m3.

import math

# ---- 1. MAIN DIMENSIONS (Baseline A, Stage 3) ----------------------------------------------------
L, B, D, T = 156.9, 24.91, 13.34, 9.42     # m: length between perpendiculars, beam, depth to the upper deck, draught
C_B = 0.653                                # block coefficient at T
C4 = 0.40                                  # 0.25 small flare above the waterline, 0.40 large flare (container ships)
S_F, S_A = 0.0, 0.0                        # m, sheer at the forward and aft perpendicular (0 for a straight deck)
CAMBER = 0.0                               # m, camber of the upper deck at the centreline (about 0.02 B, 0 for a flat deck)
C3 = 0.55                                  # fullness of the camber area (0.5 to 0.6)

# ---- 2. HATCHWAYS, ERECTIONS AND HOLDS (ASSUMED: take them from your general arrangement) ---------
HATCH = (97.0, 21.0, 1.8)                  # m: total length of the hatchways, their width, height of the coamings
ERECTIONS = [                              # (name, length, breadth, height) in m, each a box
    ("forecastle", 9.0, 18.0, 2.6),
    ("deckhouse, 5 tiers", 14.0, 18.0, 5 * 2.8),
    ("wheelhouse", 8.0, 24.0, 3.0),
    ("engine casing", 10.0, 8.0, 3.0),
]
K_HOLD = 0.62                              # holds / hull volume below the upper deck (0.60 to 0.77)

# ---- 3. PASSENGERS (cargo ships: 0) --------------------------------------------------------------
N1 = 0                                     # passengers in cabins with not more than 8 berths
N2 = 0                                     # other passengers

# ---- CALCULATION ---------------------------------------------------------------------------------
C_BD = C_B + C4 * (D - T) / T * (1 - C_B)
V_D = L * B * D * C_BD                     # hull up to the depth D
V_S = L * B * (S_F + S_A) / 6              # sheer
V_B = L * B * CAMBER * C3                  # camber
V_H = HATCH[0] * HATCH[1] * HATCH[2]       # hatchways above the deck
V_UD = V_D + V_S + V_B + V_H
V_E = sum(l * b * h for _, l, b, h in ERECTIONS)
V = V_UD + V_E                             # all enclosed spaces
Vc = K_HOLD * (V_UD - V_H) + V_H           # cargo spaces: the holds and the hatchways over them

K1 = 0.2 + 0.02 * math.log10(V)
GT = K1 * V

K2 = 0.2 + 0.02 * math.log10(Vc)
f_d = min((4 * T / (3 * D)) ** 2, 1.0)     # (4d/3D)^2, not greater than 1; d = summer draught, here T
term_c = max(K2 * Vc * f_d, 0.25 * GT)     # not less than 0.25 GT
if N1 + N2 < 13:
    N1 = N2 = 0
K3 = 1.25 * (GT + 10000) / 10000
NT = max(term_c + K3 * (N1 + N2 / 10), 0.30 * GT)

# ---- OUTPUT --------------------------------------------------------------------------------------
print(f"C_BD = {C_BD:.3f}")
print(f"hull to depth D   {V_D:10,.0f} m3")
print(f"sheer + camber    {V_S + V_B:10,.0f} m3")
print(f"hatchways         {V_H:10,.0f} m3")
print(f"erections         {V_E:10,.0f} m3")
print(f"V  (enclosed)     {V:10,.0f} m3")
print(f"Vc (cargo)        {Vc:10,.0f} m3")
print()
print(f"K1 = {K1:.4f}   GT = {GT:,.0f}")
print(f"K2 = {K2:.4f}   (4d/3D)^2 = {f_d:.3f}   K2 Vc (4d/3D)^2 = {K2 * Vc * f_d:,.0f}   (0.25 GT = {0.25 * GT:,.0f})")
print(f"NT = {NT:,.0f}   NT/GT = {NT / GT:.2f}   (0.30 GT = {0.30 * GT:,.0f})")
print(f"Quick check: V / (L B D) = {V / (L * B * D):.2f}")
