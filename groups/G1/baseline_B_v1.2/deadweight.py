"""deadweight.py : the DEADWEIGHT of Baseline B, built up from the brief.

    from deadweight import deadweight
    dw = deadweight(dims, verbose)   # dims = (P_op, P_tr, P_inst, L, T) of the round's ship (Stage 3); None: the
                                     # first round's guess. A dictionary: cargo, batteries, mgo, stores, DWT, el, items

    DWT = cargo + batteries + MGO + stores
        cargo      = N_TEU x t_per_TEU                    every slot full at the design weight per TEU
        batteries  = N_BAT x m_BAT                        the battery set on board (battery.py: one loop + transit)
        MGO        = one mainland trip + FUEL_RESERVE     the gensets at V_TR (battery.py)
        stores     = crew, provisions, fresh water        the rates of Lecture 3.1 over STORES_DAYS
                     + lubricating and hydraulic oil (LUB_T)
The batteries depend on the power at V_OP, the power on the displacement: main.py calls this after every Stage 3 and
repeats the round until the deadweight settles.
"""
import inputs as I
from battery import energy


def deadweight(dims=None, verbose=False):
    if dims is None:                                   # the first round: the first student program's powers
        import stage1
        s1 = stage1.run(verbose=False)
        dims = (300.0, 200.0, 1100.0, stage1.length(s1["n_B"]), s1["T0"])
    el = energy(*dims)
    cargo = I.N_TEU * I.t_per_TEU
    batteries = el["N_BAT"] * I.m_BAT
    items = dict(crew=I.CREW * I.CREW_T, provisions=I.CREW * I.PROV_T_DAY * I.STORES_DAYS,
                 fresh_water=I.CREW * I.FW_T_DAY * I.STORES_DAYS, lubricants=I.LUB_T)
    stores = sum(items.values())
    DWT = cargo + batteries + el["mgo"] + stores
    if verbose:
        print(f"DEADWEIGHT {DWT:.0f} t = cargo {cargo:.0f} ({I.N_TEU} TEU x {I.t_per_TEU:.0f} t) + batteries "
              f"{batteries:.0f} ({el['N_BAT']} x {I.m_BAT:.0f} t) + MGO {el['mgo']:.1f} + stores {stores:.1f} ("
              + ", ".join(f"{k.replace('_', ' ')} {v:.1f}" for k, v in items.items()) + ")")
    return dict(cargo=cargo, batteries=batteries, N_BAT=el["N_BAT"], mgo=el["mgo"], gas_oil=el["mgo"],
                stores=stores, DWT=DWT, items=items, el=el)


def volumes(mgo, items):
    """STU-D3.4: the tank volumes the liquids need, m3 = t / density x (1 + allowance)."""
    k = 1 + I.TANK_ALLOW
    return {"MGO": mgo / I.RHO_GO * k, "fresh water": items["fresh_water"] / I.RHO_FW * k,
            "lubricating oil": items["lubricants"] / I.RHO_LO * k}


if __name__ == "__main__":          # python deadweight.py : the deadweight at the first round's powers
    deadweight(verbose=True)
