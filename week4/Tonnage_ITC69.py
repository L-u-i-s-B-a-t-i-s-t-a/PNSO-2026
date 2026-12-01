# Gross and net tonnage by the International Convention on Tonnage Measurement of Ships, 1969 (ITC 69).
#
# Use it once the general arrangement exists: every enclosed space is listed with its moulded volume
# (measured to the inner side of the shell or structural boundary plating, Regulation 6), marked as
#   'cargo'     a cargo space, counted in V and in Vc       (Regulation 2(7))
#   'enclosed'  any other enclosed space, counted in V      (Regulation 2(4))
#   'excluded'  an excluded space, Regulation 2(5)(a)-(e): listed for the record, counted in neither
#
#   GT = K1 V                       K1 = 0.2 + 0.02 log10 V                               (Regulation 3)
#   NT = K2 Vc (4d/3D)^2            K2 = 0.2 + 0.02 log10 Vc                              (Regulation 4)
#        + K3 (N1 + N2/10)          K3 = 1.25 (GT + 10 000) / 10 000
#   (4d/3D)^2 <= 1;  K2 Vc (4d/3D)^2 >= 0.25 GT;  NT >= 0.30 GT;  N1 = N2 = 0 when N1 + N2 < 13.
#   d = moulded draught at the summer load line (passenger ships: deepest subdivision load line);
#       a ship with neither: d = 0.75 D.                                                   (Regulation 4(2))
#
# Change only sections 1 to 3. Units: m, m3.

import math

# ---- 1. SHIP -------------------------------------------------------------------------------------
NAME = "Baseline A (example)"
D = 13.34                     # m, moulded depth amidships to the upper deck (Regulation 2(2))
d = 9.42                      # m, moulded draught amidships at the summer load line; None -> 0.75 D
PASSENGER_SHIP = False        # True: d is the deepest subdivision load line instead

# ---- 2. SPACES (name, volume m3, kind). ASSUMED VOLUMES: take them from your capacity plan ---------
SPACES = [
    ("Holds 1-6",                         22_870, "cargo"),
    ("Hatchways over the holds",           3_667, "cargo"),
    ("Engine room",                        5_350, "enclosed"),
    ("Double bottom and ballast tanks",    4_900, "enclosed"),   # ballast counts in GT (see note at the end)
    ("Fuel, LNG and service tanks",        2_200, "enclosed"),
    ("Fore peak, aft peak, steering gear", 1_730, "enclosed"),
    ("Forecastle",                           421, "enclosed"),
    ("Deckhouse and wheelhouse",           4_104, "enclosed"),
    ("Engine casing above deck",             240, "enclosed"),
    ("Mooring deck aft, open at the sides",  310, "excluded"),   # Regulation 2(5)(c)
]
SBT = 0                       # m3, segregated ballast tanks of an oil tanker (Reduced GT, IMO A.747(18)); 0 otherwise

# ---- 3. PASSENGERS -------------------------------------------------------------------------------
N1 = 0                        # passengers in cabins with not more than 8 berths
N2 = 0                        # other passengers

# ---- CALCULATION ---------------------------------------------------------------------------------
def k(v):
    return 0.2 + 0.02 * math.log10(v)

def gross_tonnage(V):
    return k(V) * V

def net_tonnage(Vc, GT, D, d, N1=0, N2=0):
    f = min((4 * d / (3 * D)) ** 2, 1.0)
    cargo = max(k(Vc) * Vc * f, 0.25 * GT)
    if N1 + N2 < 13:
        N1 = N2 = 0
    K3 = 1.25 * (GT + 10000) / 10000
    NT = max(cargo + K3 * (N1 + N2 / 10), 0.30 * GT)
    return NT, f, cargo, K3

if d is None:
    d = 0.75 * D
V = sum(v for _, v, kind in SPACES if kind in ("cargo", "enclosed"))
Vc = sum(v for _, v, kind in SPACES if kind == "cargo")
V_ex = sum(v for _, v, kind in SPACES if kind == "excluded")

GT = gross_tonnage(V)
NT, f, cargo, K3 = net_tonnage(Vc, GT, D, d, N1, N2)

# ---- OUTPUT --------------------------------------------------------------------------------------
print(f"{NAME}\n")
print(f"{'space':38s} {'m3':>9s}  kind")
for name, v, kind in SPACES:
    print(f"{name:38s} {v:9,.0f}  {kind}")
print(f"\nV  (enclosed)  {V:9,.0f} m3      excluded, not counted: {V_ex:,.0f} m3")
print(f"Vc (cargo)     {Vc:9,.0f} m3")
print(f"\nK1 = {k(V):.4f}   GT = {GT:,.0f}")
print(f"K2 = {k(Vc):.4f}   (4d/3D)^2 = {f:.3f}   cargo term = {cargo:,.0f}   (floor 0.25 GT = {0.25 * GT:,.0f})")
print(f"K3 = {K3:.3f}   passengers N1 = {N1}, N2 = {N2}")
print(f"NT = {NT:,.0f}   NT/GT = {NT / GT:.2f}   (floor 0.30 GT = {0.30 * GT:,.0f})")
if SBT:
    print(f"\nReduced GT (segregated ballast tankers, IMO A.747(18)): GT - K1 x V_SBT = {GT - k(V) * SBT:,.0f}")
