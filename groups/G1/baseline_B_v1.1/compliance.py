"""compliance.py : the rules a closed ship must meet, and how far it is from each, Baseline B

    from compliance import run
    c = run(r, econ)     # r = main.design(x): the ship, its hull and freeboard; econ = economics.run(...)

Six parts (STU-D7), each with the rule it comes from:
    1. summer()         the summer draught and its deadweight
    2. applicability()  EEDI, CII, EU ETS, FuelEU: why they do NOT apply to Baseline B (STU-D7.1)
                        EEDI: MARPOL Annex VI Reg. 19.3 exempts ships with non-conventional propulsion (diesel-
                        electric, hybrid; a battery-electric ship) and Reg. 24 Table 1 sets no required EEDI for
                        container ships below 10,000 DWT; CII: Reg. 28 applies from 5,000 GT; EU ETS (Directive
                        2003/87/EC as amended by (EU) 2023/959) and FuelEU (Regulation (EU) 2023/1805, Art. 2): from
                        5,000 GT. (MGN 683 (M+F), UK MCA, paras 2.4, 3.3, 6.1, summarises the IMO rules.)
    3. energy_per_teu_nm()  energy from the batteries per TEU-nm carried, and the CO2 of the grid that charges them
                        (GRID_CO2, ASSUMED) beside a diesel ship's, as information (STU-D7.1)
    4. eca()            the North-East Atlantic ECA (MEPC.407(84)), only on the mainland trip: NOx Tier III for the
                        gensets (contract from 2027), 0.10 % sulphur MGO (STU-D7.5)
    5. port_draughts()  the draught at every call, even keel, against the port limits the group finds (STU-D7.3)
    6. freeboard        from main.design (freeboard.py), reported here (STU-D7.4)
The ship is judged, not changed.
"""
import inputs as I
from make_hull import hydrostatics
from stage4 import at_draught


# ==== 1. THE SUMMER DRAUGHT AND ITS DEADWEIGHT =======================================================================
def summer_draught(r):
    """The summer draught: the ship's final draught, never deeper than the load line allows (as Baseline A)."""
    fb = r["fb"]
    return min(r["ship"]["T"], fb["T_max"]) if fb else r["ship"]["T"]


def summer(ship, hull, T_s):
    h = hydrostatics(hull["x"], hull["y"], hull["z"], hull["L"], hull["B"], T_s)
    Delta = 1.030 * h["V"]
    return dict(T=T_s, Delta=Delta, DWT=Delta - ship["LWT"])


# ==== 2. WHY EEDI, CII, ETS AND FUELEU DO NOT APPLY ==================================================================
def applicability(sm, GT):
    """Each rule with its threshold and the ship's value; applies = False when the ship is outside its scope."""
    return [dict(rule="EEDI (MARPOL Annex VI Reg. 19.3, 24)", applies=False,
                 why="battery-electric (non-conventional) propulsion is exempt (Reg. 19.3); no required EEDI for "
                     f"container ships below 10,000 DWT (Reg. 24, Table 1): DWT {sm['DWT']:,.0f} t"),
            dict(rule="CII (Reg. 28)", applies=GT >= 5000, why=f"ships of 5,000 GT and above: GT {GT:,.0f}"),
            dict(rule="EU ETS (Directive 2003/87/EC, (EU) 2023/959)", applies=GT >= 5000,
                 why=f"ships of 5,000 GT and above: GT {GT:,.0f}"),
            dict(rule="FuelEU Maritime (Reg. (EU) 2023/1805, Art. 2)", applies=GT >= 5000,
                 why=f"ships of 5,000 GT and above: GT {GT:,.0f}")]


# ==== 3. ENERGY PER TEU-NM ============================================================================================
def energy_per_teu_nm(ship, econ):
    """kWh from the batteries per TEU-nm carried in the week: the week's energy / sum over the legs of TEU on board
    x nm. CO2 of the grid electricity charged (GRID_CO2, ASSUMED) per TEU-nm, as information."""
    wk = econ["wk"]
    teu_nm = sum(t * d for t, d in zip(wk["on_board"], I.DIST))
    kwh = ship["el"]["week_MWh"] * 1000
    kwh_bought = econ["voy"]["kwh_week"]
    return dict(teu_nm=teu_nm, kWh=kwh, kWh_TEU_nm=kwh / teu_nm, g_CO2_TEU_nm=kwh_bought * I.GRID_CO2 * 1000 / teu_nm)


# ==== 4. THE ECA: ONLY ON THE MAINLAND TRIP ===========================================================================
def eca(ship):
    el = ship["el"]
    share = I.ECA_MAINLAND_NM / I.MAINLAND_NM
    return dict(nm=I.ECA_MAINLAND_NM, mgo=el["mgo_trip"] * share, tier3=I.CONTRACT_YEAR >= I.ECA_TIER3_CONTRACT,
                gen_kw=el["gen_kw"], sox_ok=I.MGO_S <= 0.10)


# ==== 5. THE DRAUGHT AT EVERY CALL, EVEN KEEL (STU-D7.3) =============================================================
def port_draughts(ship, hull, econ):
    """Arriving and leaving every call with the cargo on board (t_per_TEU per loaded TEU), the batteries, the MGO, the
    stores and the ballast of Stage 4. Draught from the hull (at_draught)."""
    wk = econ["wk"]
    fixed = ship["LWT"] + ship["batteries"] + ship["mgo"] + ship["stores"] + ship["ballast"]
    legs_after = [wk["on_board"][k if k < 4 else k + 1] for k in range(8)]      # the leg after each call
    out = []
    for k, p in enumerate(I.PORTS):
        before = legs_after[k - 1] if k % 4 else (wk["on_board"][3] if k == 0 else wk["on_board"][8])
        arr = at_draught(hull, fixed + before * I.t_per_TEU)[0]
        dep = at_draught(hull, fixed + legs_after[k] * I.t_per_TEU)[0]
        lim = I.PORT_T_MAX.get(p)
        out.append(dict(port=p, arr=arr, dep=dep, limit=lim, ok=None if lim is None else max(arr, dep) <= lim))
    return out


# ==== RUN AND REPORT ================================================================================================
def run(r, econ):
    ship, hull = r["ship"], r["hull"]
    sm = dict(summer(ship, hull, econ["ton"]["d_summer"]), T_max=r["fb"]["T_max"] if r["fb"] else None)
    return dict(summer=sm, rules=applicability(sm, econ["ton"]["GT"]), epm=energy_per_teu_nm(ship, econ),
                eca=eca(ship), ports=port_draughts(ship, hull, econ), fb=r["fb"])


def report(c):
    sm, e, ec, fb = c["summer"], c["epm"], c["eca"], c["fb"]
    print(f"SUMMER DRAUGHT  {sm['T']:.2f} m" + (f" (the load line allows {sm['T_max']:.2f} m)" if sm["T_max"] else "")
          + f": displacement {sm['Delta']:,.0f} t, DWT {sm['DWT']:,.0f} t")
    for x in c["rules"]:
        print(f"D7.1  {x['rule']:<46} " + ("APPLIES" if x["applies"] else "does not apply") + f": {x['why']}")
    print(f"D7.1  energy {e['kWh']:,.0f} kWh from the batteries a week for {e['teu_nm']:,.0f} TEU-nm: "
          f"{e['kWh_TEU_nm']:.3f} kWh per TEU-nm; with the grid at {I.GRID_CO2} kg CO2/kWh (ASSUMED) "
          f"{e['g_CO2_TEU_nm']:.0f} g CO2 per TEU-nm (information)")
    print(f"D7.5  North-East Atlantic ECA only on the mainland trip ({ec['nm']:.0f} nm, {ec['mgo']:.1f} t of MGO "
          f"inside): NOx Tier III " + (f"required for the {ec['gen_kw']:.0f} kWe gensets (contract {I.CONTRACT_YEAR}): "
          "SCR in the building cost" if ec["tier3"] else "not required") + f"; sulphur {I.MGO_S:.2f} % MGO: "
          + ("OK" if ec["sox_ok"] else "NOT OK"))
    if fb:
        print(f"D7.4  freeboard: T {sm['T']:.2f} m, deepest allowed {fb['T_max']:.2f} m; bow height {fb['bow']:.0f} / "
              f"{fb['F_b']:.0f} mm: " + ("OK" if fb["ok"] else "NOT ENOUGH"))
    print("D7.3  draught at every call, even keel [m]:  " + ";  ".join(
        f"{p['port']} {p['arr']:.2f}/{p['dep']:.2f}" + (f" (limit {p['limit']:.1f}" + (")" if p["ok"] else " TOO DEEP)")
                                                        if p["limit"] else "") for p in c["ports"])
          + "   (arrival/departure; the port limits are for the group to find, STU-D1.1)")


if __name__ == "__main__":          # python compliance.py : the share s_H of inputs.py, closed, then its compliance
    import economics
    from main import design
    r = design({"s_H": I.s_H})
    if r is None or r["fb"] is None:
        print("This share does not close or is rejected (Stages 1-4).")
    else:
        print(f"Ship of s_H {I.s_H}: {r['status']}")
        report(run(r, economics.run(r["ship"], summer_draught(r))))
