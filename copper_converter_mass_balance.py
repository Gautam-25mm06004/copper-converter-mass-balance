"""
Copper Converter Mass Balance (Peirce–Smith Converting)

A simple mass balance for converting copper matte to blister copper.

Use: for a given matte grade and air flow, it calculates the oxygen and air needed, the blowing times, the silica flux, and the amounts of slag, SO2 and blister copper. It then shows how matte grade from the smelter changes the converter's work.

Matte is taken as Cu2S + FeS only. Converting runs in two stages:
- Slag blow:   2FeS + 3O2 -> 2FeO + 2SO2, then 2FeO + SiO2 -> 2FeO.SiO2 (fayalite slag)
- Copper blow: Cu2S + O2 -> 2Cu + SO2
"""

import numpy as np
import matplotlib.pyplot as plt

# ======================================================================
# 1. Inputs and molar masses
# ======================================================================

MATTE = 100.0        # t of matte charged
GRADE = 60.0         # wt% Cu in matte
AIR_FLOW = 700.0     # Nm3/min of air blown
O2_EFF = 0.90        # fraction of blown oxygen that reacts
O2_IN_AIR = 0.21
NM3_PER_KMOL = 22.414

# molar masses, kg/kmol
Cu, Fe, S, O, Si = 63.55, 55.85, 32.06, 16.00, 28.09
Cu2S = 2*Cu + S
FeS = Fe + S
FeO = Fe + O
SiO2 = Si + 2*O
SO2 = S + 2*O
O2 = 2*O
FAYALITE = 2*FeO + SiO2

# ======================================================================
# 2. Mass balance
# ======================================================================

def converter(matte_t=MATTE, grade=GRADE, air_flow=AIR_FLOW, o2_eff=O2_EFF):
    cu_t = matte_t * grade / 100
    cu2s_t = cu_t * Cu2S / (2 * Cu)
    fes_t = matte_t - cu2s_t
    if fes_t < 0:
        raise ValueError(f"Grade above {200*Cu/Cu2S:.1f}% is not possible (pure Cu2S)")

    n_fes = fes_t * 1000 / FeS        # kmol
    n_cu2s = cu2s_t * 1000 / Cu2S     # kmol

    # slag blow
    o2_slag = 1.5 * n_fes
    sio2 = 0.5 * n_fes                # kmol SiO2 for fayalite
    slag = 0.5 * n_fes                # kmol fayalite
    so2_slag = n_fes

    # copper blow
    o2_cu = n_cu2s
    so2_cu = n_cu2s
    cu_out = 2 * n_cu2s

    def air(o2_kmol):                 # Nm3 of air needed
        return o2_kmol * NM3_PER_KMOL / O2_IN_AIR / o2_eff

    return {
        "Cu in matte (t)": cu_t,
        "Cu2S (t)": cu2s_t,
        "FeS (t)": fes_t,
        "O2 reacted (t)": (o2_slag + o2_cu) * O2 / 1000,
        "Silica flux (t)": sio2 * SiO2 / 1000,
        "Slag (t)": slag * FAYALITE / 1000,
        "SO2 (t)": (so2_slag + so2_cu) * SO2 / 1000,
        "Blister Cu (t)": cu_out * Cu / 1000,
        "Air, slag blow (Nm3)": air(o2_slag),
        "Air, copper blow (Nm3)": air(o2_cu),
        "Slag blow time (min)": air(o2_slag) / air_flow,
        "Copper blow time (min)": air(o2_cu) / air_flow,
    }

r = converter()
for k, v in r.items():
    print(f"{k:24s}: {v:10,.1f}")

# ======================================================================
# 3. Check: mass in = mass out
# ======================================================================
# In: matte + reacted O2 + silica. Out: blister Cu + slag + SO2.

mass_in = MATTE + r["O2 reacted (t)"] + r["Silica flux (t)"]
mass_out = r["Blister Cu (t)"] + r["Slag (t)"] + r["SO2 (t)"]
print(f"Mass in : {mass_in:.3f} t")
print(f"Mass out: {mass_out:.3f} t")
print(f"Difference: {abs(mass_in - mass_out):.2e} t")

# ======================================================================
# 4. Effect of matte grade
# ======================================================================
# Higher grade means more of the iron was already removed in the smelter, so the converter does less work.

grades = np.arange(40, 76, 5)
rows = [converter(grade=g) for g in grades]

print("Grade (%) | Slag blow (min) | Cu blow (min) | Silica (t) | Slag (t) | SO2 (t)")
for g, x in zip(grades, rows):
    print(f"{g:9d} | {x['Slag blow time (min)']:15.0f} | {x['Copper blow time (min)']:13.0f} | "
          f"{x['Silica flux (t)']:10.1f} | {x['Slag (t)']:8.1f} | {x['SO2 (t)']:7.1f}")

fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].plot(grades, [x["Slag blow time (min)"] for x in rows], "o-", label="Slag blow")
ax[0].plot(grades, [x["Copper blow time (min)"] for x in rows], "s-", label="Copper blow")
ax[0].set_xlabel("Matte grade (wt% Cu)"); ax[0].set_ylabel("Blowing time (min)")
ax[0].set_title("Blowing time per 100 t matte"); ax[0].legend(); ax[0].grid(alpha=0.3)

ax[1].plot(grades, [x["Slag (t)"] for x in rows], "o-", label="Slag")
ax[1].plot(grades, [x["Silica flux (t)"] for x in rows], "s-", label="Silica flux")
ax[1].plot(grades, [x["SO2 (t)"] for x in rows], "^-", label="SO2")
ax[1].set_xlabel("Matte grade (wt% Cu)"); ax[1].set_ylabel("Mass (t)")
ax[1].set_title("Products per 100 t matte"); ax[1].legend(); ax[1].grid(alpha=0.3)
plt.tight_layout()
plt.savefig("matte_grade_effect.png", dpi=150)
plt.close()

# ======================================================================
# Limits
# ======================================================================
# - Matte is only Cu2S + FeS. Real matte also has Fe3O₄, Ni, Pb, Zn, precious metals, etc.
# - Ideal fayalite slag. Real slags have extra SiO2/Fe3O₄, and some Cu is lost to slag.
# - Blister copper is taken as pure Cu. There is no heat balance (scrap or cold charge additions) and no magnetite formation.
# - Oxygen efficiency is a single fixed number.
