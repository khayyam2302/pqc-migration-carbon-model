# Energy and carbon thresholds for post-quantum migration of smart metering

**Author:** Muhammad Asghar Khan

This repository holds the calculation script and the input values for the review article "Energy and Carbon Thresholds for Upgrading, Retrofitting, or Replacing Smart Metering Systems: A Critical Review for the Post-Quantum Transition". It implements the energy and carbon threshold model of the article (Section 5.4) and reproduces the results for smart metering (Section 6).

The script compares the added carbon of the options for a metering system in service: firmware upgrade, retrofit with an existing or new gateway, replacement of a module, and early replacement of the whole system. The article first tests each option for security (Stage 1). The model applies only to options that pass that test (Stage 2).

The model gives three thresholds:

- the smallest number of systems that a new gateway must serve
- the highest continuous power that the gateway may draw
- the yearly electricity saving above which early replacement lowers emissions

## Files

| File | Content |
|---|---|
| `calculations.py` | All calculations, in sections A to O |
| `inputs.csv` | Every main input with its unit, source, and basis (published or assumed) |
| `results.txt` | Output of the script |
| `figure-data.csv` | Values plotted in Figures 4 and 5 of the article, by panel |

## Run

Python 3 is enough. No other packages are needed.

```
python3 calculations.py
```

The output should match `results.txt`.

## Equations

R is the remaining service life in years, L the service life of a new device, I the grid intensity in kg CO2e/kWh, and N the number of devices behind one gateway.

| Quantity | Equation | Number in the article |
|---|---|---|
| Early replacement | C_new × R / L − R × I × (E_old − E_new) | (3) |
| Saving threshold (kWh/year) | C_new / (L × I) | From (3) |
| Module replacement | κ × n_mod × C_mod + C_inst + R × I × (E_new,mod − E_old,mod) | (5) |
| Gateway retrofit, per device | α × (κ_gw × n × C_gw + R × I × E_gw) / N | (7) |
| Break-even number N* | α × (κ_gw × n × C_gw + R × I × E_gw) / early replacement | (8) |
| Highest gateway power P_max (W) | 1000 / (8760 × R × I) × (N × early replacement / α − κ_gw × n × C_gw) | (9) |
| Break-even number N* with service-life allocation | (C_gw / L_gw + I × E_gw) / (C_new / L − I × (E_old − E_new)) | (10) |

κ_gw is the share of gateway production charged to the period R. The default is 1 (full charge). Service-life allocation uses R / (n × L_gw), the same rule as for early replacement.

## Central case

One smart metering system (82 kg CO2e of production, 18-year life) has eight years of remaining life on the 2025 world average grid (458 g CO2e/kWh). Early replacement is allocated 36.4 kg CO2e.

| Gateway | Allocation of gateway production | Burden | Systems needed at equal electricity use |
|---|---|---|---|
| Board-class, 6.5 kg and 2.1 W | Full charge | 73.9 kg | 3 |
| Board-class, 6.5 kg and 2.1 W | Service life (10 years) | 72.6 kg | 2 |
| Metering-grade, 61.5 kg and 8 W | Full charge | 318.3 kg | 9 |
| Metering-grade, 61.5 kg and 8 W | Service life (18 years) | 284.1 kg | 8 |

If the new system saves more than about 9.9 kWh a year, early replacement lowers emissions and no gateway threshold exists.

## Fleet of one million metering systems

Totals for the central case over eight years (Section 6.8 of the article, section O of the script). Gateway electricity is per year.

| Choice | Gateway electricity | Added carbon |
|---|---|---|
| Early replacement, equal electricity use | None | 36.4 kt |
| New board-class gateways, ten systems each | 1.8 GWh | 7.4 kt |
| New 8 W gateways, ten systems each | 7.0 GWh | 31.8 kt |
| New board-class gateway in every home | 18.4 GWh | 73.9 kt |
| New 8 W gateway in every home | 70.1 GWh | 318.3 kt |

If every installed system has an 8 W gateway and the new units use 8.5 kWh a year, full replacement saves 61.6 GWh a year and lowers emissions by 189 kt.

## Limits

The results are illustrative. They combine published values from studies with different methods and the assumptions marked in `inputs.csv`. They cover greenhouse gases only.
