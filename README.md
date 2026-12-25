# Carbon model for post-quantum cryptographic migration

**Author:** Muhammad Asghar Khan

This repository holds the calculation script and the input values for a review article on the environmental sustainability of post-quantum cryptographic migration in connected and autonomous devices.

The script compares the added carbon of migration options for a device in service: firmware upgrade, retrofit with an existing or new gateway, replacement of a module, and early replacement of the whole device.

## Files

| File | Content |
|---|---|
| `calculations.py` | All calculations, in sections A to S |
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
| Gateway retrofit, per device | α × (n × C_gw + R × I × E_gw) / N |
| Break-even number N* | α × (n × C_gw + R × I × E_gw) / early replacement |

## Central case

With eight years of remaining life and the 2025 world average grid (458 g CO2e/kWh), a new gateway of 2.1 W causes 73.9 kg CO2e. It adds less carbon than early replacement if it serves at least 66 simple sensors or three smart metering systems.

## Limits

The results are illustrative. They combine published values from studies with different methods and the assumptions marked in `inputs.csv`. They cover greenhouse gases only.
