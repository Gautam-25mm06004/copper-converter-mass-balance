# Copper Converter Mass Balance (Peirce–Smith Converting)

A simple mass balance for converting copper matte (Cu₂S + FeS) to blister copper.

**Use:** for a given matte grade and air flow, it calculates the oxygen and air needed, the blowing times, the silica flux, and the slag, SO₂ and blister copper produced. It also shows how matte grade from the smelter changes the converter's work.

## Method
- Slag blow: 2FeS + 3O₂ → 2FeO + 2SO₂, then 2FeO + SiO₂ → 2FeO·SiO₂ (fayalite)
- Copper blow: Cu₂S + O₂ → 2Cu + SO₂
- Air = O₂ needed / 0.21 / oxygen efficiency (90%); time = air / air flow (700 Nm³/min).
- Check: mass in (matte + O₂ + silica) = mass out (Cu + slag + SO₂), matching to rounding error.

## Results (100 t matte, 60% Cu)
- Slag blow 72 min, copper blow 80 min.
- 8.5 t silica flux, 28.8 t slag, 48.4 t SO₂, 60 t blister copper.
- Going from 40% to 75% matte grade cuts slag blow time from 144 to 18 min and slag from 58 to 7 t. Copper blow time rises from 53 to 100 min.

![Matte grade effect](matte_grade_effect.png)

## Limits
- Matte is only Cu₂S + FeS (no Fe₃O₄, Ni, Pb, Zn, precious metals).
- Ideal fayalite slag, no Cu loss to slag, pure blister copper.
- No heat balance and a fixed oxygen efficiency.

## Run
```
pip install -r requirements.txt
python copper_converter_mass_balance.py
```
It prints the results (also saved in `results.txt`) and saves the graphs as PNG files in the same folder.
