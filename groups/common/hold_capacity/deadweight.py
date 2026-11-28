"""deadweight.py : the DEADWEIGHT of Baseline A, built up from the brief (it is not given by the owner).

    from deadweight import deadweight
    dw = deadweight(P)      # P: brake power at the service speed, kW (from Stage 3). A dictionary: cargo, fuel, ..., DWT

    DWT = cargo + LNG + gas oil + stores
        cargo    = N_TEU x t_per_TEU                         every slot full at the design weight per TEU
        LNG      = SFOC x P x (sea hours) x voyages on board  main engine in gas mode
        gas oil  = pilot fuel + generators                    for the same voyages
        stores   = water, provisions, crew, lubricants, constants
The fuel depends on the power, and the power on the displacement: main.py calls this after every Stage 3 and repeats
the round until the deadweight settles. The Manual's 596 TEU feeder had its DWT fixed by its brief; Baseline A has not.
"""
import inputs as I


def deadweight(P, verbose=False):
    sea_h = I.SEA_MARGIN * I.ROUND_NM / I.V                       # h at sea in one round voyage
    cargo = I.N_TEU * I.t_per_TEU
    lng = I.SFOC_LNG * P * sea_h * I.VOYAGES_ON_BOARD / 1e6
    gas_oil = (I.PILOT * P * sea_h / 1e6 + I.AUX_T_DAY * I.ROUND_DAYS) * I.VOYAGES_ON_BOARD
    DWT = cargo + lng + gas_oil + I.STORES
    if verbose:
        print(f"DEADWEIGHT {DWT:.0f} t = cargo {cargo:.0f} ({I.N_TEU} TEU x {I.t_per_TEU:.0f} t) + LNG {lng:.0f}"
              f" + gas oil {gas_oil:.0f} + stores {I.STORES:.0f}  (power {P:.0f} kW, {sea_h:.0f} h at sea per voyage,"
              f" {I.VOYAGES_ON_BOARD} voyages on board)")
    return dict(cargo=cargo, lng=lng, gas_oil=gas_oil, stores=I.STORES, DWT=DWT)


if __name__ == "__main__":          # python deadweight.py : the deadweight at the starting power
    deadweight(I.P_START, verbose=True)
