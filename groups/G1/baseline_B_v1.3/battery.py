"""battery.py : the electric load, the battery for one loop plus the transit, and the gensets, Baseline B

T. Santos, L. Batista · Ship and Ocean Systems Design 2026 · Baseline B program (the electric.py of Baseline A)

    from battery import energy
    el = energy(P_op, P_tr, P_inst, L, T)   # kW at V_OP and V_TR (service, with the sea margin), installed motor kW, m
    # a dictionary: loads, energy of each charge, N_BAT, gensets, MGO; report(el) prints it

STU-D3.3, STU-D4.1, STU-SP02.6, STU-SP02.8:
    1. THE LOAD     kW of each condition = sum of installed kW x load factor (Klein Woud and Stapersma 2002, 3.5), at
                    sea, manoeuvring and in port, as Baseline A. The table is CONSUMERS in inputs.py.
    2. PROPULSION   from the motor shafts to the battery: P_el = P / (ETA_MOTOR x ETA_CONV) on the DC bus;
                    the battery gives (P_el + hotel) / ETA_BAT
    3. ONE CHARGE   a battery set is swapped at Ponta Delgada and at Praia da Vitoria: each set sails ONE LOOP PLUS THE
                    TRANSIT (the brief). Its energy, MWh:
                      at sea        the loop's legs and the transit at V_OP: SEA_MARGIN x nm / V_OP hours
                      manoeuvring   every call of the loop and the arrival at the other hub: T_MAN hours at
                                    P_MAN_PROP of the installed power + the manoeuvring load (bow thruster)
                      at the islands the port load over the berth hours + CRANE_KWH_MOVE per box moved
                      at the hubs   from the shore while the set is swapped (SHORE_AT_HUBS)
                    usable energy = the larger loop x BAT_RESERVE; one container gives E_BAT x DoD x AGEING
                    N_BAT = the containers that hold it (whole containers)
    4. THE GENSETS  ONE genset runs both motors at V_TR with the sea margin and the ship's load at sea, at no more than
                    DG_MAX_LOAD (SP02.6): the smallest of GEN_SIZES; N_DG of them (one stands by)
                    MGO for one mainland trip: MAINLAND_NM at V_TR, + FUEL_RESERVE (bunkered again on the mainland)
"""
from math import ceil
import inputs as I

CONDITIONS = ("sea", "manoeuvring", "port")


def consumers(P_inst, L, T, n_bat):
    """The rows of CONSUMERS with their installed kW worked out: list of (name, kW, {condition: load factor})."""
    rule = {"prop_aux": I.PROP_AUX * P_inst,
            "thruster": I.F_THRUSTER * L * T / I.C0_THRUSTER,
            "ballast": I.N_BALLAST_PUMPS * 1.025 * 9.81 * I.BALLAST_HEAD * I.BALLAST_PUMP_FLOW / 3600 / I.PUMP_ETA,
            "reefers": I.N_REEFERS * I.KW_REEFER,
            "batteries": I.KW_BAT_AUX * n_bat}
    return [(name, rule[kw] if isinstance(kw, str) else kw, dict(zip(CONDITIONS, lf)))
            for name, kw, *lf in I.CONSUMERS]


def to_dc(P_shaft):
    """kW on the DC bus for P_shaft kW at the motor shafts."""
    return P_shaft / (I.ETA_MOTOR * I.ETA_CONV)


def per_container():
    """Usable MWh of one battery container at the end of its life."""
    return I.E_BAT * I.DoD * I.AGEING


def charges(P_op, P_inst, load):
    """The energy of each battery set (loop 1 + transit, loop 2 + transit), MWh from the battery, by part."""
    man_kw = to_dc(I.P_MAN_PROP * P_inst) + load["manoeuvring"]          # kW while manoeuvring
    sea_kw = to_dc(P_op) + load["sea"]                                    # kW at sea, at V_OP
    out = []
    for k, loop in enumerate((I.LOOP1, I.LOOP2)):
        legs = range(0, 4) if k == 0 else range(5, 9)
        sea_h = I.SEA_MARGIN * (sum(I.DIST[j] for j in legs) + I.TRANSIT_NM) / I.V_OP
        calls = [I.PORTS.index(p) for p in loop]
        islands = [i for i in calls if I.PORTS[i] not in I.SWAP_PORTS]
        berth_h = sum(I.T_PORT[i] - I.T_MAN for i in islands)
        moves = sum(I.BOXES[i] for i in islands)
        n_man = len(calls) + 1                                            # every call, and the other hub's arrival
        hub_kwh = 0.0 if I.SHORE_AT_HUBS else sum((I.T_PORT[i] - I.T_MAN) * load["port"] for i in calls
                                                  if I.PORTS[i] in I.SWAP_PORTS)
        parts = dict(sea=sea_kw * sea_h, manoeuvring=man_kw * I.T_MAN * n_man, islands=load["port"] * berth_h,
                     cranes=I.CRANE_KWH_MOVE * moves, hubs=hub_kwh)
        mwh = sum(parts.values()) / I.ETA_BAT / 1000
        out.append(dict(loop=k + 1, sea_h=sea_h, berth_h=berth_h, moves=moves, n_man=n_man,
                        parts={p: v / I.ETA_BAT / 1000 for p, v in parts.items()}, MWh=mwh))
    return out


def energy(P_op, P_tr, P_inst, L, T, n_bat=None):
    """Steps 1 to 4 for a ship whose power at V_OP is P_op kW, at V_TR P_tr kW (both service, with the sea margin),
    installed motor power P_inst kW, length L and draught T. n_bat: the battery containers whose cooling is in the load
    (default I.N_BAT, the round's). Returns dict(rows, load, sea_kw, charges, E_need, N_BAT, gen_kw, n_dg, P_gen_need,
    mgo_trip, mgo, bt_kw, week_MWh)."""
    n_bat = I.N_BAT if n_bat is None else n_bat
    rows = consumers(P_inst, L, T, n_bat)
    load = {c: sum(kw * lf[c] for _, kw, lf in rows) for c in CONDITIONS}
    ch = charges(P_op, P_inst, load)
    E_need = max(c["MWh"] for c in ch) * I.BAT_RESERVE                  # usable MWh a set must hold
    N_BAT = ceil(E_need / per_container() - 1e-9)
    # the gensets: one runs both motors at V_TR (with the sea margin) and the load at sea
    P_gen_need = (to_dc(P_tr) + load["sea"]) / I.DG_MAX_LOAD
    gen = next((g for g in I.GEN_SIZES if g >= P_gen_need), None)
    if gen is None:
        gen = ceil(P_gen_need / 50) * 50
    tr_h = I.SEA_MARGIN * I.MAINLAND_NM / I.V_TR
    mgo_trip = I.SFC_AE / 1e6 * (to_dc(P_tr) + load["sea"]) * tr_h       # t, one mainland trip
    bt_kw = next(kw for name, kw, _ in rows if name == "bow thruster")
    week = sum(c["MWh"] for c in ch) - (I.SEA_MARGIN * I.TRANSIT_NM / I.V_OP) * (to_dc(P_op) + load["sea"]) \
        / I.ETA_BAT / 1000                                                # both loops + ONE transit a week
    return dict(rows=rows, load=load, sea_kw=to_dc(P_op) + load["sea"], charges=ch, E_need=E_need, N_BAT=N_BAT,
                per_box=per_container(), gen_kw=gen, n_dg=I.N_DG, P_gen_need=P_gen_need, tr_h=tr_h,
                mgo_trip=mgo_trip, mgo=mgo_trip * (1 + I.FUEL_RESERVE), bt_kw=bt_kw, week_MWh=week,
                P_op=P_op, P_tr=P_tr, P_inst=P_inst)


def report(el):
    """The load table, the two charges, the battery and the gensets."""
    print("ELECTRIC (STU-D3.3)  load = installed kW x load factor (Klein Woud and Stapersma 2002, 3.5)")
    print(f"         {'consumer group':<42} {'kW':>6} " + " ".join(f"{c:>12}" for c in CONDITIONS))
    for name, kw, lf in el["rows"]:
        print(f"         {name:<42} {kw:6.0f} " + " ".join(f"{kw * lf[c]:12.0f}" for c in CONDITIONS))
    print(f"         {'total':<42} {'':>6} " + " ".join(f"{el['load'][c]:12.0f}" for c in CONDITIONS))
    print(f"BATTERY (STU-SP02.8)  at V_OP {I.V_OP:.2f} kn: propulsion {el['P_op']:.0f} kW at the motor shafts -> "
          f"{el['sea_kw']:.0f} kW on the DC bus with the ship's load at sea")
    for c in el["charges"]:
        print(f"         set for loop {c['loop']} + transit: {c['sea_h']:.1f} h at sea, {c['n_man']} manoeuvres, "
              f"{c['berth_h']:.1f} h at the islands, {c['moves']:.0f} crane moves: "
              + ", ".join(f"{k} {v:.2f}" for k, v in c["parts"].items()) + f" = {c['MWh']:.2f} MWh")
    print(f"         usable energy {el['E_need']:.1f} MWh (x {I.BAT_RESERVE:.2f} reserve); one container gives "
          f"{I.E_BAT} x {I.DoD} x {I.AGEING} = {el['per_box']:.2f} MWh -> {el['N_BAT']} containers, "
          f"{el['N_BAT'] * I.E_BAT:.1f} MWh nominal, {el['N_BAT'] * I.m_BAT:.0f} t; "
          f"a week takes {el['week_MWh']:.1f} MWh")
    print(f"GENSETS (STU-SP02.6)  one genset runs both motors at {I.V_TR:.0f} kn: ({el['P_tr']:.0f} kW shafts -> "
          f"{el['P_tr'] / (I.ETA_MOTOR * I.ETA_CONV):.0f} kW + {el['load']['sea']:.0f} kW at sea) / {I.DG_MAX_LOAD} "
          f"= {el['P_gen_need']:.0f} kWe -> {el['n_dg']} x {el['gen_kw']:.0f} kWe; "
          f"mainland trip {I.MAINLAND_NM:.0f} nm, "
          f"{el['tr_h']:.0f} h: {el['mgo_trip']:.1f} t of MGO, {el['mgo']:.1f} t with the reserve")


if __name__ == "__main__":          # python battery.py : the energy of a ship of the first student program's power
    el = energy(300.0, 200.0, 1100.0, 82.0, 3.7)
    report(el)
