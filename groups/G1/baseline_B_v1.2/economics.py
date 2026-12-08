"""economics.py : the economics of one closed ship, Baseline B

    from economics import run, week
    wk = week(n_bat)          # the port times (with the battery swap) and the week at V_OP
    e = run(ship, d_summer)   # ship: main.design(x)["ship"]; d_summer: its summer draught (compliance.summer_draught)

Five parts, each the equations of a course program made into a function, with the ship's own values put in:
    1. week()             the cargo, the port times with the battery swap, the hours of the week at V_OP (STU-D4.1)
    2. tonnage()          gross and net tonnage from the main dimensions (STU-D3.1)            Tonnage_Basic.py
    3. voyage_year()      one week and one year: electricity, battery sets, swaps, MGO, costs (STU-D4.1)
    4. building_cost()    the nine groups, the external items, the price (STU-D4.2)            Newbuilding_Cost_Basic.py
    5. finance()          capital, the required freight rate (RFR), the NPV curve             notebook H3, Buxton (1976)

THE BATTERY SETS. The batteries are swapped at Ponta Delgada and Praia da Vitoria: one set on board, one charging at
each station, N_SETS = 3 sets in the rotation (ASSUMED reading of the brief). They are paid as a yearly charge (the
capital recovery of N_SETS x N_BAT x E_BAT x PRICE_BAT_KWH over BAT_LIFE years at DISCOUNT): the same yearly cost as a
lease from a battery owner, so the ship's price is the ship without its batteries. The electricity is bought at
PRICE_EL per kWh charged (the week's energy / ETA_CHARGE).
NO CARBON COSTS: the EU ETS and FuelEU Maritime cover ships of 5,000 GT and above (Directive 2003/87/EC as amended by
Directive (EU) 2023/959; Regulation (EU) 2023/1805, Art. 2); Baseline B is below. compliance.py reports the CO2 of the
grid electricity as information.
"""
import math
import inputs as I
from stage1 import L_ER


# ==== 1. THE WEEK =====================================================================================================
def week(n_bat=None):
    """The cargo on board each leg, the boxes moved, the hours in port (with the battery swap of n_bat containers at
    the hubs, the forward crane swapping while cargo is worked), the hours at sea at V_OP and the week: kept or not.
    Returns dict(on_board, boxes, t_port, Tp, Tn, Tv, week, keeps, V_week, swap_h)."""
    I.operating_speed(n_bat)
    on_board = []
    for loop in (range(0, 4), range(4, 8)):
        teu = 0
        for i in loop:
            teu = I.LOAD[i] if i == loop[0] else teu - I.DISCH[i] + I.LOAD[i]
            on_board.append(teu)
        assert teu == I.DISCH[loop[0]], "the cargo of a loop does not close: what the hub receives must be what it " \
                                        "discharges"
    on_board.insert(4, 0)                                  # the transit carries no cargo (ASSUMED)
    Tn = I.SEA_MARGIN * I.ROUND_NM / I.V_OP
    Tp = sum(I.T_PORT)
    week_h = I.ROUND_DAYS * 24
    swap_h = 2 * n_bat / I.SWAP_RATE if n_bat else 0.0
    return dict(on_board=on_board, boxes=I.BOXES, t_port=list(I.T_PORT), Tp=Tp, Tn=Tn, Tv=Tn + Tp, week=week_h,
                keeps=Tn + Tp + I.BUFFER <= week_h + 1e-6, V_week=I.V_WEEK, swap_h=swap_h)


# ==== 2. TONNAGE (Tonnage_Basic.py: ITC 69 Reg. 3 and 4; Papanikolaou 2.17.2, method B.3) =============================
def tonnage(ship, d_summer):
    """GT and NT before the general arrangement exists: the hull to the deck, the hatchways and the erections as boxes.
    d_summer: the summer load-line draught, which ITC 69 (Reg. 2) puts in the net tonnage; Tonnage_Basic.py uses the
    design draught T in its place. The volumes are those of the design draught T."""
    L, B, D, T, C_B = ship["L"], ship["B"], ship["D"], ship["T"], ship["C_B"]
    C_BD = C_B + I.FB_C4 * (D - T) / T * (1 - C_B)        # block coefficient up to the depth D
    V_D = L * B * D * C_BD                                 # hull up to the depth D
    V_S = L * B * (I.S_F + I.S_A) / 6                      # sheer
    V_B = L * B * I.CAMBER * I.C3                          # camber
    n_HO = ship["n_B"] // 2                                # holds, two bays each
    l_cell = I.hold_len - I.t_BH                           # the hatchway of a hold: the cells, without the bulkhead
    V_H = n_HO * l_cell * (B - 2 * I.w_DH) * I.h_CO        # hatchways above the deck, as Stage 3 counts the coamings
    V_UD = V_D + V_S + V_B + V_H
    V_E = sum(l * b * h for _, l, b, h in I.ERECTIONS)
    V = V_UD + V_E                                         # all enclosed spaces
    Vc = I.K_HOLD * (V_UD - V_H) + V_H                     # cargo spaces: the holds and the hatchways over them
    K1 = 0.2 + 0.02 * math.log10(V)
    GT = K1 * V
    K2 = 0.2 + 0.02 * math.log10(Vc)
    K3 = 1.25 * (GT + 10000) / 10000
    f_d = min((4 * d_summer / (3 * D)) ** 2, 1.0)          # (4d/3D)^2, not more than 1; d = the summer draught
    term_c = max(K2 * Vc * f_d, 0.25 * GT)                 # not less than 0.25 GT
    N1, N2 = (I.N1_PAX, I.N2_PAX) if I.N1_PAX + I.N2_PAX >= 13 else (0, 0)
    NT = max(term_c + K3 * (N1 + N2 / 10), 0.30 * GT)
    return dict(C_BD=C_BD, V_UD=V_UD, V_H=V_H, V_E=V_E, V=V, Vc=Vc, GT=GT, NT=NT, d_summer=d_summer)


# ==== 3. ONE WEEK AND ONE YEAR ========================================================================================
def voyage_year(ship, wk):
    """Electricity, battery sets, swaps, port and cargo costs of one week, and of one year (STU-D4.1)."""
    el = ship["el"]
    kwh_week = el["week_MWh"] * 1000 / I.ETA_CHARGE           # kWh bought at the stations
    EC = kwh_week * I.PRICE_EL                                 # electricity
    SW = 2 * ship["N_BAT"] * I.SWAP_FEE                        # two swaps a week
    PD, TP = sum(I.PD_CALL), sum(I.TP_CALL)
    CHC = sum(wk["boxes"]) * I.CHC_BOX
    VC = EC + SW + PD + TP
    OC = I.OC_DAY_EUR * wk["week"] / 24
    Z = (365 - I.DAYS_OFF) / (wk["week"] / 24)                 # weeks of service a year
    teu_year = sum(I.LOAD) * Z
    set_eur = ship["N_BAT"] * I.E_BAT * 1000 * I.PRICE_BAT_KWH
    crf_b = I.DISCOUNT / (1 - (1 + I.DISCOUNT) ** -I.BAT_LIFE)
    bat_year = I.N_SETS * set_eur * crf_b                      # the battery sets, a yearly charge
    mgo_year = ship["el"]["mgo_trip"] * 2 * I.TRIPS_YEAR       # there and back
    MGO = mgo_year * I.PRICE_MGO_USD / I.FX
    return dict(Tn=wk["Tn"], Tv=wk["Tv"], spare=wk["week"] - wk["Tv"] - I.BUFFER, kwh_week=kwh_week, EC=EC, SW=SW,
                PD=PD, TP=TP, CHC=CHC, VC=VC, OC=OC, C_RT=OC + VC + CHC, Z=Z, teu_year=teu_year, set_eur=set_eur,
                bat_year=bat_year, mgo_year=mgo_year, MGO=MGO, kwh_year=kwh_week * Z,
                oc_year=OC * Z, voyage_year=(VC + CHC) * Z + MGO, ship_year=(OC + EC + SW) * Z + MGO + bat_year)


# ==== 4. BUILDING COST (Newbuilding_Cost_Basic.py, PART 2, the nine groups) ===========================================
def building_cost(ship, ton):
    """Direct cost by the nine groups, the external items and the price, in EUR. The design values come from the
    closed ship; the equipment from inputs.py. The equations are those of the week 4 program, with the electric plant
    of Baseline B: group 3 is the motors, converters and azimuth units (rates per kW, ASSUMED); group 4 keeps the
    systems that the gensets and the ship need; group 5 is the gensets and the switchboards; the battery system and
    the open-top cells are external items. The battery CONTAINERS are not in the price: they are paid as a yearly
    charge (economics.voyage_year)."""
    L, B, D = ship["L"], ship["B"], ship["D"]
    GT = ton["GT"]
    HOLD_VOLUME = ton["Vc"]                                # the cargo spaces of the tonnage
    ER_LENGTH = L_ER(L)                                    # the engine room of Stage 1
    ER_HEIGHT = D - I.h_DB                                 # from the tank top to the deck
    MCR_KW = ship["P_inst"]                                # installed motor power, both motors
    P_BHP = MCR_KW * 1.341
    GEN_KW = ship["el"]["n_dg"] * ship["el"]["gen_kw"]     # the gensets
    G_BHP = GEN_KW * 1.341
    W = ship["steel"] + ship["deckhouse"]                  # the steel weight of Stage 3, hull and deckhouse
    TEU_ON_DECK = ship["deck"]
    n_HO = ship["n_B"] // 2
    N_HATCHES, HATCH_L, HATCH_B = 2 * n_HO, I.hold_len - I.t_BH, (B - 2 * I.w_DH) / 2   # two pontoon covers per hold
    LABOUR_COST = I.LABOUR_COST
    people = I.PASSENGERS + I.CREW

    # ---- 1. steel structure
    steel_bought = W * (1 + I.WASTE)
    s1_labour = W * I.MH_PER_T * LABOUR_COST
    s1_consumables = I.F1 * s1_labour
    s1_steel = steel_bought * I.STEEL_PRICE
    s1_logistics = 240 * steel_bought + I.N_DELIVERIES * I.COST_DELIVERY
    s1_paint = 0.036 * I.S_UW * I.T_UW + 0.023 * I.S_AW * I.T_AW + 0.018 * I.S_IN * I.T_IN
    s1_piping_coating = 1.4 * (0.1 * P_BHP + 0.3 * L)
    s1_galvanising = 0.075 * s1_paint
    s1_anodes = 2.5 * I.S_UW
    G1_EQUIP = s1_consumables + s1_steel + s1_logistics + s1_paint + s1_piping_coating + s1_galvanising + s1_anodes
    G1_LABOUR = s1_labour

    # ---- 2. deck and cargo handling (container family: loose lashing gear on deck)
    K_CHAIN = {1: 0.067, 2: 0.074, 3: 0.081}[I.CHAIN_GRADE]
    s2_anchors = 4050 * I.N_ANCHORS * I.ANCHOR_T
    s2_chains = K_CHAIN * I.CHAIN_LEN * I.CHAIN_D ** 2
    s2_cranes = sum(4074 * swl ** 0.765 * jib ** 0.85 for _, _, jib, swl in I.CRANE_LIST)
    s2_ventilation = 21 * (10 * HOLD_VOLUME) ** 0.5
    s2_hatches = 98.61 * HATCH_L * HATCH_B ** 1.77 * N_HATCHES
    s2_rudder = s2_steering = 0.0                          # no rudders: the azimuth units steer (group 3)
    s2_windlass = 300 * I.WINDLASS_CHAIN_D ** 1.3
    s2_mooring = 3748 * I.CAPSTAN_T ** 1.6 if I.CAPSTAN_T < 5 else 3500 * I.WINCH_PULL_KN ** 0.65 * I.WINCH_DRUMS
    s2_family = 72 * TEU_ON_DECK
    G2_EQUIP = (s2_anchors + s2_chains + s2_cranes + s2_ventilation + s2_hatches + s2_rudder + s2_steering
                + s2_windlass + s2_mooring + s2_family)
    deck_hours = (27 * (I.ANCHOR_T * I.N_ANCHORS) ** 0.4 + sum(290 * swl ** (1 / 3) for *_, swl in I.CRANE_LIST)
                  + 460 * (HATCH_L * HATCH_B) ** 0.3)
    if I.DECK_LABOUR_FIX:                                  # the correction: 0.2 x equipment counted in EUR
        G2_LABOUR = LABOUR_COST * deck_hours + 0.2 * G2_EQUIP
    else:                                                  # as printed in the cost model
        G2_LABOUR = LABOUR_COST * (deck_hours + 0.2 * G2_EQUIP)

    # ---- 3. propulsion: electric motors, converters, azimuth units (rates per kW, ASSUMED)
    s3_motors = I.RATE_MOTOR_KW * MCR_KW
    s3_converters = I.RATE_CONV_KW * MCR_KW
    s3_azimuth = I.RATE_AZ_KW * MCR_KW
    G3_EQUIP = s3_motors + s3_converters + s3_azimuth
    prop_hours = 10 * (P_BHP / I.N_AZ) ** (2 / 3) * I.N_AZ + 700 + 0.44 * P_BHP + 420 + 0.47 * L * (B + D)
    G3_LABOUR = LABOUR_COST * prop_hours

    # ---- 4. auxiliary machinery and systems (the week 4 equations; the engine terms on the gensets' power)
    K1gt = 1 if GT < 150 else (2 if GT < 4000 else 3)
    K2gt = 0.0 if GT < 1000 else (2.5 if GT < 2000 else 4.0)
    K3gt = 0 if GT < 1000 else 1
    p_ratio = P_BHP / 2237
    s4_cooling = 55000 * p_ratio ** 0.65 + 35000 * p_ratio ** 0.5      # motors, converters, batteries (no jacket)
    s4_starting = 126 * I.N_COMPRESSORS * I.COMPRESSOR_FLOW
    s4_fuel_transfer = 71.13 * I.N_FUEL_PUMPS * I.FUEL_PUMP_FLOW + 3.4 * G_BHP
    s4_purifiers = 16165 * I.N_LO_PUR * I.LO_PUR_FLOW
    s4_bilge_separator = 252 * GT ** 0.5
    s4_pumps = (970 * K1gt * I.BILGE_PUMP_FLOW ** (1 / 3) + 1552 * K1gt * I.FIRE_PUMP_FLOW ** (1 / 3)
                + 1552 * K2gt * I.FIRE_PUMP_FLOW + 1778 * K3gt * I.BILGE_PUMP_FLOW)
    s4_firefighting = 13.58 * I.PROTECTED_VOLUME
    s4_piping = 73 * ER_LENGTH * ER_HEIGHT * B + 787 * L + 13 * G_BHP + 3 * HOLD_VOLUME + 10 * I.CABIN_AREA
    s4_ballast_treatment = 150000 + 100 * I.BALLAST_PUMP_FLOW
    P_thruster = ship["el"]["bt_kw"]
    s4_bow_thruster = 1086 * P_thruster ** 0.82 * I.N_BOW_THRUSTERS
    s4_nox = I.RATE_SCR_KW * GEN_KW                         # SCR on the gensets: Tier III in the ECA
    G4_EQUIP = (s4_cooling + s4_starting + s4_fuel_transfer + s4_purifiers + s4_bilge_separator + s4_pumps
                + s4_firefighting + s4_piping + s4_ballast_treatment + s4_bow_thruster + s4_nox)
    aux_hours = 5.5 * L + 11 * P_BHP ** 0.35 + 2250 + 0.18 * G_BHP + I.N_COMPRESSORS * (40 + 3.5 * I.COMPRESSOR_FLOW)
    G4_LABOUR = LABOUR_COST * aux_hours

    # ---- 5. electrical power: the gensets (week 4 equation) and the installation on the total installed power
    s5_diesel_gen = I.N_DG * (407 * I.DG_BORE ** 2.2 * I.DG_CYL ** 0.8 / I.DG_RPM
                              + 38797 * (ship["el"]["gen_kw"] / I.DG_RPM) ** (2 / 3))
    s5_installation = 776 * (MCR_KW + GEN_KW) ** 0.77
    G5_EQUIP = s5_diesel_gen + s5_installation
    G5_LABOUR = LABOUR_COST * (4 * I.CABIN_AREA + 6 * (GEN_KW + MCR_KW))

    # ---- 6. living spaces
    G6_EQUIP = (606 * I.CABIN_AREA + 485 * people + 2910 * I.COLD_STORE_M3 ** (2 / 3) + 388 * I.CREW
                + 97 * I.CABIN_AREA + 367 * people + 2 * I.CABIN_AREA + 4372 * people ** 0.48 + 36 * L ** 1.6)
    G6_LABOUR = LABOUR_COST * (18 * I.CABIN_AREA + 115 * I.CREW)

    # ---- 7. sanitary system
    G7_EQUIP = (2231 * I.N_FW_GEN * I.FW_GEN_T_DAY + 1067 * people ** 0.5
                + 4268 * people ** 0.4 + 18428 * people ** 0.2)
    G7_LABOUR = LABOUR_COST * (280 + 8 * I.N_FW_GEN * I.FW_GEN_T_DAY + 200 + 3.5 * people)

    # ---- 8. navigation and communication
    nav = {"low": 203561, "medium": 292291, "high": 381021}[I.NAV_LEVEL]
    internal_comm = 800 * I.PASSENGERS ** 0.85 + {"low": 20000, "medium": 40000, "high": 60000}[I.NAV_LEVEL]
    G8_EQUIP = nav + 0.08 * nav + internal_comm
    G8_LABOUR = 0.12 * nav

    # ---- 9. safety equipment
    b = I.BOATS
    G9_EQUIP = (1616 * b["ROWBOATS"][0] * b["ROWBOATS"][1] ** (2 / 3)
                + 3232 * b["OPEN_BOATS"][0] * b["OPEN_BOATS"][1] ** (2 / 3)
                + 3636 * b["SEMI_CLOSED"][0] * b["SEMI_CLOSED"][1] ** (2 / 3)
                + 4849 * b["CLOSED_BOATS"][0] * b["CLOSED_BOATS"][1] ** (2 / 3)
                + 7274 * b["FIRE_RES_BOATS"][0] * b["FIRE_RES_BOATS"][1] ** (2 / 3)
                + 1778 * b["LIFERAFTS"][0] * b["LIFERAFTS"][1] ** (1 / 3))
    boats = [b[k] for k in ("ROWBOATS", "OPEN_BOATS", "SEMI_CLOSED", "CLOSED_BOATS", "FIRE_RES_BOATS")]
    n_boats, max_people = sum(n for n, _ in boats), max(p for _, p in boats)
    G9_EQUIP = G9_EQUIP + 6465 * n_boats * max_people ** (2 / 3) + 4041 + 30 * people
    G9_LABOUR = LABOUR_COST * (300 + 1.5 * people)

    # ---- external items: cost = size x rate; a share is labour
    external = [("Battery system (DC grid, switchboards, gas detection)", 1.0, I.BATT_SYSTEM_EUR, I.LAB_BATT),
                ("Open-top battery cells", ship["batt_slots"], I.RATE_BATT_SLOT, I.LAB_BATT),
                ("Cell guides", ship["hold"], I.RATE_CELL_TEU, I.LAB_CELL)]
    GX_EQUIP = sum(size * rate * (1 - lab) for _, size, rate, lab in external)
    GX_LABOUR = sum(size * rate * lab for _, size, rate, lab in external)

    groups = [("1 Steel structure", G1_EQUIP, G1_LABOUR), ("2 Deck and cargo handling", G2_EQUIP, G2_LABOUR),
              ("3 Propulsion", G3_EQUIP, G3_LABOUR), ("4 Auxiliary machinery", G4_EQUIP, G4_LABOUR),
              ("5 Electrical power", G5_EQUIP, G5_LABOUR), ("6 Living spaces", G6_EQUIP, G6_LABOUR),
              ("7 Sanitary system", G7_EQUIP, G7_LABOUR), ("8 Navigation", G8_EQUIP, G8_LABOUR),
              ("9 Safety equipment", G9_EQUIP, G9_LABOUR)]
    direct = sum(e + lab for _, e, lab in groups)
    cost = direct + GX_EQUIP + GX_LABOUR
    price = cost * (1 + I.DESIGN_ENGINEERING + I.CLASS_CERTIFICATION + I.YARD_OVERHEADS + I.CONTINGENCY + I.PROFIT)
    return dict(groups=groups, external=external, direct=direct, GX=GX_EQUIP + GX_LABOUR, cost=cost, price=price,
                W=W, MCR=MCR_KW, GEN_KW=GEN_KW, labour_share=sum(lab for _, _, lab in groups) / direct)


# ==== 5. FINANCE (notebook H3: capital recovery, RFR, NPV; Buxton 1976) ===============================================
def finance(price, LWT, annual, teu_year, annual_ship, extra):
    """Year-by-year cash flows over the life: the price at year 0, (freight x TEU - annual cost - extra of that year)
    each year, the scrap value at the end. RFR = the level freight per TEU at which NPV = 0 (bisection); the capital
    recovery form, with the present value of the extra costs spread over the life, is printed as the check. NPV, IRR
    and payback at market freights around the RFR. annual_ship: the ship's own yearly costs, for RFR_ship. extra: the
    carbon costs of each year of the life (part 6), a list of LIFE values."""
    i, N = I.DISCOUNT, I.LIFE
    scrap = LWT * I.SCRAP_USD_LDT / I.FX

    def npv(f, r=i, cost=annual):
        return (-price + sum((f * teu_year - cost - extra[t - 1]) / (1 + r) ** t for t in range(1, N + 1))
                + scrap / (1 + r) ** N)

    def rfr_of(cost):                                      # the freight at which NPV = 0, by bisection
        lo, hi = 0.0, 10 * (cost + price) / teu_year
        for _ in range(100):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if npv(mid, i, cost) < 0 else (lo, mid)
        return (lo + hi) / 2

    rfr = rfr_of(annual)
    crf = i / (1 - (1 + i) ** -N)
    pv_extra = sum(x / (1 + i) ** t for t, x in enumerate(extra, start=1))
    rfr_crf = (annual + crf * (price - scrap / (1 + i) ** N + pv_extra)) / teu_year

    def irr(f):
        if npv(f, 0.0) <= 0:                               # the cash never pays the price back: no IRR above 0
            return None
        a, b = -0.99, 1.0
        for _ in range(100):
            m = (a + b) / 2
            a, b = (m, b) if npv(f, m) > 0 else (a, m)
        return (a + b) / 2

    def payback(f):                                        # years until the cash in, not discounted, pays the price
        paid = 0.0
        for t in range(1, N + 1):
            net = f * teu_year - annual - extra[t - 1]
            if net > 0 and paid + net >= price:
                return t - 1 + (price - paid) / net
            paid += net
        return None

    curve = [dict(k=k, freight=k * rfr, NPV=npv(k * rfr), IRR=irr(k * rfr), payback=payback(k * rfr))
             for k in I.FREIGHT_SCAN]
    loan = I.LOAN_SHARE * price
    return dict(scrap=scrap, crf=crf, capital_year=crf * (price - scrap / (1 + i) ** N), RFR=rfr, RFR_crf=rfr_crf,
                pv_extra=pv_extra, extra_year=crf * pv_extra,
                RFR_ship=rfr_of(annual_ship),
                curve=curve, loan=loan, equity=price - loan, debt_service_1=loan / I.LOAN_YEARS + loan * I.LOAN_RATE)


# ==== RUN AND REPORT ================================================================================================
def run(ship, d_summer, wk=None):
    """All five parts for one closed ship at I.V_OP. Returns a dictionary."""
    wk = wk or week(ship["N_BAT"])
    ton = tonnage(ship, d_summer)
    voy = voyage_year(ship, wk)
    bc = building_cost(ship, ton)
    annual = voy["oc_year"] + voy["voyage_year"] + voy["bat_year"]
    fin = finance(bc["price"], ship["LWT"], annual, voy["teu_year"], voy["ship_year"], [0.0] * I.LIFE)
    return dict(wk=wk, ton=ton, voy=voy, bc=bc, fin=fin, annual=annual)


def report(ship, e):
    """The economics of one ship, printed in the order of the deliverables."""
    wk, ton, voy, bc, fin = e["wk"], e["ton"], e["voy"], e["bc"], e["fin"]
    M = 1e6
    print(f"THE WEEK     {I.ROUND_NM:,.0f} nm (loop 1 {I.LOOP_NM[0]:.0f}, loop 2 {I.LOOP_NM[1]:.0f}, transit "
          f"{I.TRANSIT_NM:.0f}), {sum(wk['boxes']):,.0f} boxes moved, {wk['Tp']:.1f} h in port (swap "
          f"{wk['swap_h']:.1f} h at each hub); at V_OP {I.V_OP:.2f} kn {wk['Tn']:.1f} h at sea: {wk['Tv']:.1f} h + "
          f"buffer {I.BUFFER:.0f} h of {wk['week']:.0f} -> " + ("the week is KEPT" if wk["keeps"] else
          f"the week is NOT kept (it needs {wk['V_week']:.2f} kn)"))
    print(f"TONNAGE      V {ton['V']:,.0f} m3 (hull to deck {ton['V_UD']:,.0f}, erections {ton['V_E']:,.0f}), "
          f"cargo spaces {ton['Vc']:,.0f} m3 -> GT {ton['GT']:,.0f}, NT {ton['NT']:,.0f} (summer draught "
          f"{ton['d_summer']:.2f} m)")
    print(f"ONE WEEK     electricity {voy['kwh_week']:,.0f} kWh x {I.PRICE_EL:.2f} = {voy['EC']:,.0f}; swaps "
          f"{voy['SW']:,.0f}; port {voy['PD']:,.0f}; pilots, mooring {voy['TP']:,.0f}; cargo handling "
          f"{voy['CHC']:,.0f}; ship's time {voy['OC']:,.0f} = {voy['C_RT']:,.0f} EUR")
    print(f"ONE YEAR     {voy['Z']:.1f} weeks, {voy['teu_year']:,.0f} TEU carried; {voy['kwh_year'] / 1e6:.2f} GWh; "
          f"battery sets {I.N_SETS} x {voy['set_eur'] / M:.2f} M EUR -> {voy['bat_year'] / M:.2f} M a year over "
          f"{I.BAT_LIFE} years; MGO {voy['mgo_year']:.0f} t ({voy['MGO'] / M:.3f} M); operating "
          f"{voy['oc_year'] / M:.2f} + voyage {voy['voyage_year'] / M:.2f} + batteries {voy['bat_year'] / M:.2f} = "
          f"{e['annual'] / M:.2f} M EUR")
    print(f"BUILDING COST, EUR (nine groups; steel {bc['W']:,.0f} t of Stage 3; motors {bc['MCR']:,.0f} kW, "
          f"gensets {bc['GEN_KW']:,.0f} kW)")
    for name, eq, lab in bc["groups"]:
        print(f"  {name:28s} equipment {eq / M:6.2f}  labour {lab / M:6.2f}  total {(eq + lab) / M:6.2f} M")
    ext = ", ".join(f"{n} {s * r / M:.2f}" for n, s, r, _ in bc["external"] if s * r)
    print(f"  direct {bc['direct'] / M:.2f} M (labour {bc['labour_share']:.0%}); external items {bc['GX'] / M:.2f} M "
          f"({ext}); cost {bc['cost'] / M:.2f} M; PRICE {bc['price'] / M:.2f} M EUR (without the battery sets)")
    print(f"FINANCE      {I.DISCOUNT:.0%} over {I.LIFE} years, scrap {fin['scrap'] / M:.2f} M: capital "
          f"{fin['capital_year'] / M:.2f} M a year -> RFR {fin['RFR']:,.0f} EUR per TEU carried (capital recovery "
          f"form: {fin['RFR_crf']:,.0f}); RFR_ship {fin['RFR_ship']:,.0f} (capital, operating, electricity, swaps, "
          f"batteries, MGO)")
    print(f"             loan {fin['loan'] / M:.2f} M ({I.LOAN_SHARE:.0%}), equity {fin['equity'] / M:.2f} M, "
          f"debt service in year 1 {fin['debt_service_1'] / M:.2f} M")
    print("             market freight   EUR/TEU      NPV [M EUR]   IRR     payback [years]")
    for c in fin["curve"]:
        irr = f"{c['IRR']:6.1%}" if c["IRR"] is not None else "     -"
        pb = f"{c['payback']:5.1f}" if c["payback"] is not None else "    -"
        print(f"             {c['k']:4.1f} x RFR      {c['freight']:8,.0f}   {c['NPV'] / M:10.2f}   {irr}   {pb}")


if __name__ == "__main__":          # python economics.py : the share s_H of inputs.py, closed, then its economics
    from main import design
    from compliance import summer_draught
    r = design({"s_H": I.s_H})
    if r is None:
        print("This share does not close (Stages 1-3).")
    else:
        print(f"Ship of s_H {I.s_H}: {r['status']}" + (f" ({r['why']})" if r["why"] else ""))
        report(r["ship"], run(r["ship"], summer_draught(r)))
