# Carbon model for post-quantum cryptographic migration

**Author:** Muhammad Asghar Khan

This repository holds the calculation script and the input values for a review article on the post-quantum migration of smart meters and connected urban infrastructure. It implements the carbon-threshold model of the article.

The script compares the added carbon of migration options for a device in service: firmware upgrade, retrofit with an existing or new gateway, replacement of a module, and early replacement of the whole device.

## Files

| File | Content |
|---|---|
| `calculations.py` | All calculations, in sections A to N |
| `inputs.csv` | Every main input with its unit, source, and basis (published or assumed) |
| `results.txt` | Output of the script |
| `figure-data.csv` | Values plotted in the article's break-even and sensitivity figures |

## Run

Python 3 is enough. No other packages are needed.

```
python3 calculations.py
```

The output should match `results.txt`.

## Equations

R is the remaining service life in years, L the service life of a new device, I the grid intensity in kg CO2e/kWh, and N the number of devices behind one gateway.

| Quantity | Equation |
|---|---|
| Early replacement | C_new × R / L − R × I × (E_old − E_new) |
| Module replacement | κ × n_mod × C_mod + C_inst + R × I × (E_new,mod − E_old,mod) |
| Gateway retrofit, per device | α × (κ_gw × n × C_gw + R × I × E_gw) / N |
| Break-even number N* | α × (κ_gw × n × C_gw + R × I × E_gw) / early replacement |
| Highest gateway power P_max (W) | 1000 / (8760 × R × I) × (N × early replacement / α − κ_gw × n × C_gw) |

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

## Limits

The results are illustrative. They combine published values from studies with different methods and the assumptions marked in `inputs.csv`. They cover greenhouse gases only.
