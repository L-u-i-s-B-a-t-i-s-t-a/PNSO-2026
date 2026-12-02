# Freeboard in preliminary design: an estimate from the main dimensions.
#
# International Convention on Load Lines, 1966, as amended by the 1988 Protocol and the 2003 amendments (ICLL), Annex I:
#   F_S = F_0 + dF_Cb + dF_depth + dF_superstructures + dF_sheer          summer freeboard, mm
#   F_0              tabular freeboard, table A (type A) or table B (type B)     Regulation 28
#   dF_Cb            F x (C_B + 0.68)/1.36 - F, if C_B > 0.68, C_B at d1 = 0.85 D  Regulation 30
#   dF_depth         (D - L/15) x R, if D > L/15; R = L/0.48 (L < 120 m), 250       Regulation 31
#   dF_superstr.     - p(E/L) x 1,070 mm (L >= 122 m)                           Regulation 37
#   dF_sheer         flat deck: the whole standard sheer is a deficiency        Regulation 38
#   T_max = D + t_deck - F_S      deepest allowed summer draught
#   F_b   minimum bow height at the FP                                          Regulation 39
#
# Before the lines plan exists, C_B at 0.85 D is estimated from C_B at T (as in the tonnage estimate):
#   C_B(d1) = C_B + C4 (d1 - T)/T (1 - C_B)
#
# D is the moulded depth; the Convention uses the depth for freeboard (moulded depth + stringer plate), a few mm
# more: see Freeboard_ICLL66.py for the full calculation.
#
# Change only sections 1 and 2. Units: m, mm where stated.

# ---- 1. MAIN DIMENSIONS (Baseline A, Stage 3) ----------------------------------------------------
L = 160.4          # m, freeboard length: max(0.96 x waterline at 0.85 D, stem to rudder stock on it)
L_PP = 156.9       # m, length between perpendiculars
B, D, T = 24.91, 13.34, 9.42                # m: breadth, moulded depth to the freeboard deck, summer draught
C_B = 0.653        # block coefficient at T
C4 = 0.40          # 0.25 small flare above the waterline, 0.40 large flare (container ships)
T_DECK = 0.015     # m, thickness of the deck stringer plate (the deck line is at its upper edge)
TYPE = "B"         # "A": liquid cargo in bulk only; "B": all other ships

# ---- 2. SUPERSTRUCTURES, BOW AND WATERPLANE (ASSUMED: take them from your general arrangement) ----
E = 0.07 * L       # m, effective length of enclosed superstructures (here a forecastle, 0.07 L abaft the FP)
FC_HEIGHT = 2.6    # m, height of the forecastle above the freeboard deck
C_WF = 0.78        # waterplane coefficient of the fore body at d1: A_wf / (L/2 x B)
C_WP = 0.80        # waterplane coefficient at T (for the tonnes per cm immersion)

# ---- TABLES (Regulation 28 values at 10 m steps, Papanikolaou 2026 Table 2.42) -------------------
TL = [24, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230,
      240, 250, 260, 270, 280, 290, 300, 310, 320, 330, 340, 350, 360, 365]
TA = [200, 250, 334, 443, 573, 706, 841, 984, 1135, 1293, 1459, 1632, 1803, 1968, 2126, 2268, 2393, 2508, 2612,
      2705, 2792, 2875, 2946, 3012, 3072, 3128, 3176, 3220, 3262, 3298, 3331, 3358, 3382, 3406, 3425, 3433]
TB = [200, 250, 334, 443, 573, 721, 887, 1075, 1271, 1479, 1690, 1901, 2109, 2315, 2520, 2716, 2915, 3098, 3264,
      3430, 3586, 3735, 3880, 4018, 4152, 4276, 4397, 4513, 4630, 4736, 4844, 4955, 5055, 5160, 5260, 5303]


def interp(xs, ys, x):
    if x <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1])
    return ys[-1]


def tabular(L, kind):
    if L <= 365:
        return interp(TL, TA if kind == "A" else TB, L)
    if L < 400:   # IACS unified interpretation
        return 221 + 16.10 * L - 0.02 * L**2 if kind == "A" else -587 + 23 * L - 0.0188 * L**2
    return 3460 if kind == "A" else 5605


# ---- CALCULATION ---------------------------------------------------------------------------------
d1 = 0.85 * D
C_B1 = C_B + C4 * (d1 - T) / T * (1 - C_B)                      # block coefficient at d1

F0 = tabular(L, TYPE)
dF_short = 7.5 * (100 - L) * (0.35 - E / L) if (TYPE == "B" and L < 100 and E / L < 0.35) else 0.0
dF_cb = (F0 + dF_short) * (C_B1 + 0.68) / 1.36 - (F0 + dF_short) if C_B1 > 0.68 else 0.0
R = L / 0.48 if L < 120 else 250.0
dF_depth = (D - L / 15) * R if D > L / 15 else 0.0
full = interp([24, 85, 122], [350, 860, 1070], L)              # deduction for E = L
pct_B = [0, 5, 10, 15, 23.5, 32, 46, 63, 75.3, 87.7, 100]      # type B, with forecastle, no detached bridge
pct_A = [0, 7, 14, 21, 31, 41, 52, 63, 75.3, 87.7, 100]
pct = interp([i / 10 for i in range(11)], pct_A if TYPE == "A" else pct_B, min(E / L, 1.0))
dF_ss = -full * pct / 100
k = L / 3 + 10                                                 # standard sheer, flat deck: all deficiency
deficiency = ((25 + 3 * 11.1 + 3 * 2.8) * k / 8 + (3 * 5.6 + 3 * 22.2 + 50) * k / 8) / 2
dF_sheer = deficiency * (0.75 - E / (2 * L))                   # S = E: the forecastle is the only superstructure

F_S = max(50.0, F0 + dF_short + dF_cb + dF_depth + dF_ss + dF_sheer)
F_built = (D + T_DECK - T) * 1000
T_max = D + T_DECK - F_S / 1000

x = L / 100
F_b = (6075 * x - 1875 * x**2 + 200 * x**3) * (2.08 + 0.609 * C_B1 - 1.603 * C_WF - 0.0129 * L / d1)
bow_built = (D + T_DECK - T + FC_HEIGHT) * 1000

disp = 1.025 * L_PP * B * T * C_B                               # t
tpc = 1.025 * C_WP * L_PP * B / 100                             # t per cm
FWA = disp / (4 * tpc)                                          # mm
T48 = T * 1000 / 48

# ---- OUTPUT --------------------------------------------------------------------------------------
print(f"L = {L:.1f} m, type {TYPE}, C_B at d1 = {C_B1:.3f}, L/15 = {L / 15:.2f} m")
print(f"tabular freeboard      {F0:8.0f} mm")
print(f"short type B (L<100)   {dF_short:+8.0f} mm")
print(f"block coefficient      {dF_cb:+8.0f} mm")
print(f"depth                  {dF_depth:+8.0f} mm   (R = {R:.0f})")
print(f"superstructures        {dF_ss:+8.0f} mm   (E/L = {E / L:.3f}, {pct:.1f} % of {full:.0f})")
print(f"sheer (flat deck)      {dF_sheer:+8.0f} mm")
print(f"summer freeboard F_S   {F_S:8.0f} mm   as built {F_built:.0f} mm   margin {F_built - F_S:+.0f} mm")
print(f"deepest summer draught {T_max:8.3f} m   (design draught {T:.2f} m)")
print()
print(f"tropical {F_S - T48:.0f}  winter {F_S + T48:.0f}" + (f"  WNA {F_S + T48 + 50:.0f}" if L <= 100 else "") +
      f"  fresh {F_S - FWA:.0f}  tropical fresh {F_S - T48 - FWA:.0f} mm   (T/48 = {T48:.0f}, FWA = {FWA:.0f})")
print(f"minimum bow height {F_b:.0f} mm   flat deck {F_built:.0f} mm   with forecastle {bow_built:.0f} mm"
      f"   -> {'OK' if bow_built >= F_b else 'NOT ENOUGH'}; forecastle at least {0.07 * L:.1f} m abaft the FP")
