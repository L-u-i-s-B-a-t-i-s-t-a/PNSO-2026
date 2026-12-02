# Freeboard by the International Convention on Load Lines, 1966 (ICLL), as amended by the 1988 Protocol
# and the 2003 amendments: Annex I, Chapter III, Regulations 27 to 40, for a ship whose general
# arrangement, sheer and hydrostatics are known.
#
#   F_S = F_0 + dF_29 + dF_30 + dF_31 + dF_32 + dF_37 + dF_38       summer freeboard, mm (not less than 50 mm)
#   Reg. 27  type A, B, B-60, B-100: F_0 = F_B - x (F_B - F_A), x = 0, 0.6, 1.0 (B-60, B-100 need a damage calculation)
#   Reg. 28  tabular freeboard, tables A and B
#   Reg. 29  type B under 100 m:      + 7.5 (100 - L)(0.35 - E1/L), if E1/L < 0.35  (E1: superstructures, no trunks)
#   Reg. 30  block coefficient:       x (C_B + 0.68)/1.36, if C_B > 0.68  (C_B at d1 = 0.85 D)
#   Reg. 31  depth:                   + (D - L/15) R, if D > L/15; R = L/0.48 (L < 120 m), 250
#   Reg. 32  position of the deck line: + (actual depth to the deck line - D) x 1000
#   Reg. 37  superstructures:         - p(E/L) x [350 mm at 24 m, 860 at 85 m, 1,070 from 122 m]
#   Reg. 38  sheer:                   (deficiency or excess) x (0.75 - S/2L)
#   Reg. 39  minimum bow height;  Reg. 40  seasonal and fresh water freeboards
#
# The tabular values are interpolated from the 10 m steps of Papanikolaou (2026), Table 2.42; the Convention
# prints them every metre (differences of a few millimetres). The depth D used here is the depth for freeboard
# (moulded depth + stringer plate); Freeboard_Basic.py and the presentation use the moulded depth, a few mm less.
# Check every result against the Convention text.
# Change only sections 1 to 4. Units: m, t; freeboards in mm.

# ---- 1. SHIP (Baseline A, Stage 3) ---------------------------------------------------------------
L = 160.4              # m, freeboard length (Reg. 3)
B = 24.91              # m, moulded breadth
D = 13.34              # m, least moulded depth to the freeboard deck at side, amidships
T = 9.42               # m, summer draught (top of keel to the centre of the ring)
T_STRINGER = 0.015     # m, thickness of the freeboard deck stringer plate
D_DECKLINE = 13.355    # m, from the top of the keel to the upper edge of the deck line, as marked
C_B1 = 0.681           # block coefficient at d1 = 0.85 D, from the hydrostatics
C_WF = 0.78            # waterplane coefficient of the fore body at d1: A_wf / (L/2 x B)
DISP = 24640.0         # t, displacement in salt water at the summer load line
TPC = 32.05            # t per cm immersion at the summer load line
TYPE = "B"             # "A", "B", "B-60" or "B-100"

# ---- 2. SUPERSTRUCTURES (name, length within L, height, breadth b, breadth of the ship there Bs, kind) ---
# kind: "fc" forecastle, "bridge", "poop", "rqd" raised quarterdeck. Enclosed superstructures only;
# a deckhouse narrower than 0.92 B is not a superstructure and is not listed.
SUPERSTRUCTURES = [
    ("forecastle", 11.2, 2.6, 24.0, 24.0, "fc"),
]
DETACHED_BRIDGE = False

# ---- 3. SHEER (actual ordinates, mm above the deck at amidships) ----------------------------------
SHEER_AFT = [0, 0, 0, 0]          # at AP, L/6, L/3 from AP, amidships
SHEER_FWD = [0, 0, 0, 0]          # at amidships, L/3 from FP, L/6 from FP, FP
SHEER_CREDIT_OK = False           # True only if the conditions of Reg. 38 for crediting excess sheer are met

# ---- 4. BOW (Regulation 39) ----------------------------------------------------------------------
FC_TOP_AT_FP = D + 2.6            # m, height of the exposed deck at side at the FP, from the keel (forecastle deck)

# ---- TABLES ---------------------------------------------------------------------------------------
TL = [24, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230,
      240, 250, 260, 270, 280, 290, 300, 310, 320, 330, 340, 350, 360, 365]
TA = [200, 250, 334, 443, 573, 706, 841, 984, 1135, 1293, 1459, 1632, 1803, 1968, 2126, 2268, 2393, 2508, 2612,
      2705, 2792, 2875, 2946, 3012, 3072, 3128, 3176, 3220, 3262, 3298, 3331, 3358, 3382, 3406, 3425, 3433]
TB = [200, 250, 334, 443, 573, 721, 887, 1075, 1271, 1479, 1690, 1901, 2109, 2315, 2520, 2716, 2915, 3098, 3264,
      3430, 3586, 3735, 3880, 4018, 4152, 4276, 4397, 4513, 4630, 4736, 4844, 4955, 5055, 5160, 5260, 5303]
PCT = {   # Regulation 37: share of the full deduction at E/L = 0, 0.1, ..., 1.0
    "A": [0, 7, 14, 21, 31, 41, 52, 63, 75.3, 87.7, 100],
    "B": [0, 5, 10, 15, 23.5, 32, 46, 63, 75.3, 87.7, 100],            # with forecastle, no detached bridge
    "B_bridge": [0, 6.3, 12.7, 19, 27.5, 36, 46, 63, 75.3, 87.7, 100],  # with forecastle and detached bridge
}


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
    if L < 400:
        return 221 + 16.10 * L - 0.02 * L**2 if kind == "A" else -587 + 23 * L - 0.0188 * L**2
    return 3460 if kind == "A" else 5605


def standard_height(L, kind):
    """Regulation 33: 0.9 / 1.2 / 1.8 m for a raised quarterdeck, 1.8 / 1.8 / 2.3 m for others, at L = 30 / 75 / 125 m."""
    return interp([30, 75, 125], [0.9, 1.2, 1.8] if kind == "rqd" else [1.8, 1.8, 2.3], L)


# ---- CALCULATION ---------------------------------------------------------------------------------
lines = []
D_FB = D + T_STRINGER                            # depth for freeboard (Reg. 3): moulded depth + stringer plate
fA, fB = tabular(L, "A"), tabular(L, "B")
x = {"A": None, "B": 0.0, "B-60": 0.6, "B-100": 1.0}[TYPE]
F0 = fA if TYPE == "A" else fB - x * (fB - fA)
lines.append(("Reg. 28 tabular freeboard, type " + TYPE, F0))

# effective length of the superstructures (Reg. 35): length x (b / Bs) x min(1, h / standard height)
E = 0.0
S = 0.0
for name, l, h, b, bs, kind in SUPERSTRUCTURES:
    hs = standard_height(L, kind)
    e = l * (b / bs) * min(1.0, h / hs)
    E += e
    S += l
    print(f"  {name:12s} length {l:5.1f} m  height {h:4.2f} m (standard {hs:.2f})  b/Bs {b / bs:.3f}  E {e:6.2f} m")
E1 = E

d29 = 7.5 * (100 - L) * (0.35 - E1 / L) if (TYPE != "A" and L < 100 and E1 / L < 0.35) else 0.0
lines.append(("Reg. 29 type B under 100 m", d29))
F = F0 + d29
d30 = F * (C_B1 + 0.68) / 1.36 - F if C_B1 > 0.68 else 0.0
lines.append((f"Reg. 30 block coefficient {C_B1:.3f}", d30))
R = L / 0.48 if L < 120 else 250.0
d31 = (D_FB - L / 15) * R if D_FB > L / 15 else 0.0
lines.append((f"Reg. 31 depth (D - L/15 = {D_FB - L / 15:.3f} m, R = {R:.0f})", d31))
d32 = (D_DECKLINE - D_FB) * 1000
lines.append(("Reg. 32 position of the deck line", d32))
full = interp([24, 85, 122], [350, 860, 1070], L)
col = "A" if TYPE == "A" else ("B_bridge" if DETACHED_BRIDGE else "B")
pct = interp([i / 10 for i in range(11)], PCT[col], min(E / L, 1.0))
d37 = -full * pct / 100
lines.append((f"Reg. 37 superstructures (E/L = {E / L:.3f}, {pct:.1f} % of {full:.0f})", d37))

k = L / 3 + 10
std_aft = [25 * k, 11.1 * k, 2.8 * k, 0]
std_fwd = [0, 5.6 * k, 22.2 * k, 50 * k]
f = [1, 3, 3, 1]
mean = lambda y: sum(a * b for a, b in zip(y, f)) / 8
dA = mean(std_aft) - mean(SHEER_AFT)
dF = mean(std_fwd) - mean(SHEER_FWD)
dev = (dA + dF) / 2                              # > 0 deficiency, < 0 excess
m = 0.75 - S / (2 * L)
d38 = dev * m
if d38 < 0:                                      # excess: a deduction only where allowed, at most 125 mm per 100 m
    d38 = max(d38, -125 * L / 100) if SHEER_CREDIT_OK else 0.0
lines.append((f"Reg. 38 sheer (aft {dA:.0f}, fwd {dF:.0f}, x {m:.3f})", d38))

F_S = max(50.0, sum(v for _, v in lines))
F_built = (D_DECKLINE - T) * 1000
T48 = T * 1000 / 48
FWA = DISP / (4 * TPC)

d1 = 0.85 * D
xL = L / 100
F_b = (6075 * xL - 1875 * xL**2 + 200 * xL**3) * (2.08 + 0.609 * C_B1 - 1.603 * C_WF - 0.0129 * L / d1)
bow = (FC_TOP_AT_FP - T) * 1000 + SHEER_FWD[3]

# ---- OUTPUT --------------------------------------------------------------------------------------
print()
for t, v in lines:
    print(f"{t:58s} {v:+8.0f} mm")
print(f"{'summer freeboard F_S':58s} {F_S:8.0f} mm")
print(f"{'freeboard as built (deck line to summer load line)':58s} {F_built:8.0f} mm   margin {F_built - F_S:+.0f} mm")
print(f"deepest summer draught {(D_DECKLINE - F_S / 1000):.3f} m")
print()
print(f"T  tropical        {F_S - T48:6.0f} mm   (summer - T/48, T/48 = {T48:.0f} mm)")
print(f"S  summer          {F_S:6.0f} mm")
print(f"W  winter          {F_S + T48:6.0f} mm")
if L <= 100:
    print(f"WNA                {F_S + T48 + 50:6.0f} mm")
print(f"F  fresh water     {F_S - FWA:6.0f} mm   (FWA = {DISP:.0f}/(4 x {TPC:.2f}) = {FWA:.0f} mm)")
print(f"TF tropical fresh  {F_S - T48 - FWA:6.0f} mm")
print()
print(f"minimum bow height {F_b:.0f} mm; actual at the FP {bow:.0f} mm -> {'OK' if bow >= F_b else 'NOT ENOUGH'}")
fc = [s for s in SUPERSTRUCTURES if s[5] == "fc"]
if fc and fc[0][1] < 0.07 * L:
    print(f"WARNING: the forecastle must extend at least 0.07 L = {0.07 * L:.1f} m abaft the FP to count for the bow height")
