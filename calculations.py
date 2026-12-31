"""Recalculates every derived number in the article. Run: python3 calculations.py
Inputs are published values (source in brackets) unless marked ASSUMED. See inputs.csv in the repository."""
import math

GRID = {"Brazil": 0.110, "EU": 0.210, "World": 0.458, "India": 0.670}  # kg CO2e/kWh, 2025 [Ember 2026]
G = GRID["World"]
HOURS = 8760
C_SYS, L_SYS = 82, 18            # smart metering system, kg CO2e and years [Weigel 2021]
C_UNIT = 61.5                    # its gateway unit, 75% of 82 kg [Weigel 2021]
C_LOW, L_LOW = 1.4, 10           # low-carbon device [Pirson and Bol 2021]; life ASSUMED
R0 = 8                           # remaining life, years, ASSUMED
C_BOARD, W_BOARD = 6.5, 2.1      # board-class gateway: carbon ASSUMED (6 to 10 kg quoted in Gaggero 2026), W [Bertoldi 2021]
W_GRADE = 8                      # metering-grade gateway, W [Weigel 2021]
KWH_LOW = 8.5                    # the same function, kWh/year [Gaehrs 2021]
SAVING = W_GRADE * HOURS / 1000 - KWH_LOW


def replace(C=C_SYS, L=L_SYS, R=R0, saving=0, i=G):
    """Eq. (3): early replacement, kg CO2e per device."""
    return C * R / L - R * i * saving


def gateway(C=C_BOARD, W=W_BOARD, i=G, R=R0, n=1, share=1.0):
    """Numerator of Eq. (7): total burden of one gateway, kg CO2e."""
    return share * (n * C + R * i * W * HOURS / 1000)


def module(C=C_UNIT, saving=0, i=G, R=R0, kappa=1.0):
    """Eq. (5) with one module and no extra site visit, kg CO2e per device."""
    return kappa * C - R * i * saving


def threshold(total, burden):
    """Eq. (8): N* and the smallest whole number of devices above it."""
    if burden <= 0:
        return "no threshold"
    return f"N* = {total / burden:6.2f}, needs {math.floor(total / burden) + 1}"


print("A. Yearly emissions at one operation per hour, world average grid (whole, increment)")
for name, whole, base in (
        ("BLE key establishment, ML-KEM highest case [Liu]", 2.633e-3, 0.328e-3),
        ("Cortex-M4 handshake, Kyber + Dilithium [Tasopoulos]", 15.01e-3, 18.24e-3),
        ("ESP32 handshake, ML-KEM-512 + ML-DSA-44 [Gillot TLS]", 1 / 56.5, 1 / 52.1),
        ("Pi 5 connection over 5G, 1 client [Hoque]", 0.180, 0.176),
        ("Pi 5 connection over 5G, 4 clients [Hoque]", 0.126, 0.133),
        ("SLH-DSA-SHA2-128s signature, Pi Zero [Gillot energy]", 7.2222, None),
        ("Cortex-M4 handshake, Kyber + SPHINCS+ [Tasopoulos]", 11.76786, 18.24e-3)):
    mg = lambda joule: joule * HOURS / 3.6e6 * G * 1e6
    inc = "" if base is None else f"{(whole-base)*1000:10.2f} mJ {mg(whole-base):9.1f} mg"
    print(f"  {name:55s} {whole*1000:9.2f} mJ {mg(whole):9.1f} mg {inc}")
print(f"  Smart meter alone, 17.8 kWh/year [Gaehrs]: {17.8*G:.2f} kg")
upd = 400 * R0 / 3.6e6 * G * 1000
print(f"  Firmware updates, 4 a year at 100 J (ASSUMED), over {R0} years: {upd:.2f} g")
print(f"  Hourly SPHINCS+ sessions over {R0} years, increment: {(11.76786-0.01824)*HOURS*R0/3.6e6*G*1000:.1f} g")

print("B. Embodied carbon allocated per lost year, C/L")
for name, C, L in (("Metering system", 82, 18), ("Metering gateway unit", 61.5, 18), ("Meter only", 20.5, 18), ("EV charger, whole life cycle [Wallbox]", 65.4, 10),
                   ("Consumer UAV [Pirson], life ASSUMED", 14.1, 5), ("Professional UAV without batteries [Figliozzi]", 56, 3), ("Battery car [Negri]", 10400, 20)):
    print(f"  {name:48s} {C/L:8.2f} kg")
print(f"  One million metering systems retired five years early: {82/18*5:.1f} kt")
print(f"  Metering production share of life cycle: {82/558*100:.1f}%")

print("C. Three accounting views of early replacement (R = 8 years)")
for name, C, L, horizons in (("Low-carbon device", C_LOW, L_LOW, (18, 20)), ("Metering system", C_SYS, L_SYS, (18, 26))):
    n = 20000
    add = lambda H: math.ceil(H / L) - math.ceil((H - R0) / L)
    mean = sum(add(R0 + L * (k + .5) / n) for k in range(n)) / n
    print(f"  {name}: allocated {C*R0/L:.2f} kg; mean over one replacement cycle {C*mean:.2f} kg; " +
          ", ".join(f"horizon {H} years {C*add(H):.1f} kg" for H in horizons))

print("D. Gateway against early replacement at equal electricity use")
cases = [(f"Board-class, {k}", gateway(i=i)) for k, i in GRID.items()]
cases += [("Metering-grade, 8.5 kWh/year", gateway(C_UNIT, KWH_LOW / 8.76)), ("Metering-grade carbon, 2.1 W", gateway(C_UNIT)),
          ("Metering-grade, 8 W", gateway(C_UNIT, W_GRADE)), ("Existing gateway, +0.1 W (ASSUMED)", gateway(0, 0.1)),
          ("Board-class, 25% allocated (ASSUMED)", gateway(share=.25)), ("Board-class, replaced once", gateway(n=2))]
for name, total in cases:
    print(f"  {name:38s} {total:6.1f} kg; metering {threshold(total, replace())}; low-carbon {threshold(total, replace(C_LOW, L_LOW))}")

print("E. Electricity savings")
for k, i in GRID.items():
    print(f"  {k:7s} saving that offsets replacement {C_SYS/L_SYS/i:5.1f} kWh/year; full system with {SAVING:.1f} kWh/year saved {replace(saving=SAVING, i=i):7.1f} kg")
print(f"  9.9 kWh is {C_SYS/L_SYS/G/26*100:.0f}% of 26 kWh [Gaehrs] and {C_SYS/L_SYS/G/(10.4*8.76)*100:.0f}% of {10.4*8.76:.0f} kWh [Weigel]")
k = R0 / L_SYS
print(f"  Gateway unit: retires with meter {module():.1f} kg, reused {module(kappa=k):.1f} kg; with saving {module(saving=SAVING):.1f} and {module(saving=SAVING, kappa=k):.1f} kg")
print(f"  Unit that retires with the meter repays its production above {C_UNIT/R0/G:.1f} kWh/year")
print(f"  Module at 20% of production (ASSUMED): {.2*C_SYS:.1f} kg; board-class gateway {threshold(gateway(), .2*C_SYS)}")

print("F. Sensitivity around the board-class case")
for name, total, burden in (
        ("Gateway power 1 W", gateway(W=1), replace()), ("Gateway power 8 W", gateway(W=8), replace()),
        ("System 123 kg (ASSUMED)", gateway(), replace(123)), ("System 41 kg (ASSUMED)", gateway(), replace(41)),
        ("New system saves 5 kWh/year", gateway(), replace(saving=5)), ("Half of lost service reused", gateway(), replace() / 2),
        ("Gateway 6 kg", gateway(6), replace()), ("Gateway 10 kg", gateway(10), replace()), ("Gateway 61.5 kg", gateway(C_UNIT), replace()),
        ("Grid 110 g", gateway(i=.110), replace(i=.110)), ("Grid 670 g", gateway(i=.670), replace(i=.670)),
        ("System life 12 years", gateway(), replace(L=12)), ("System life 20 years", gateway(), replace(L=20)),
        ("Remaining life 10 years", gateway(R=10), replace(R=10)), ("Remaining life 2 years", gateway(R=2), replace(R=2)),
        ("PQC term of 105 g carried by replacement", gateway(), replace() + .105),
        ("All favorable: 110 g, 1 W, 6 kg, 123 kg", gateway(6, 1, .110), replace(123)),
        ("All unfavorable: 670 g, 8 W, 61.5 kg, 41 kg", gateway(C_UNIT, 8, .670), replace(41))):
    print(f"  {name:46s} {total:6.1f} kg; {threshold(total, burden)}")

print("G. Scenarios for one metering system, kg CO2e")
print("  scenario                 existing  board  grade | unit   full | unit   full (saving)")
for name, i, R, N in (("Central", G, 8, 10), ("Low-carbon grid", .110, 8, 10), ("High-carbon grid", .670, 8, 10), ("Remaining life 2 years", G, 2, 10),
                      ("Remaining life 10 years", G, 10, 10), ("3 systems per gateway", G, 8, 3), ("50 systems per gateway", G, 8, 50)):
    print(f"  {name:24s} {gateway(0,.1,i,R)/N:7.2f} {gateway(i=i,R=R)/N:6.1f} {gateway(C_UNIT,8,i,R)/N:6.1f} | {module():.1f} {replace(R=R):6.1f} | "
          f"{module(saving=SAVING,i=i,R=R):7.1f} {replace(saving=SAVING,i=i,R=R):7.1f}")
print(f"  One watt over eight years equals {R0*G*8.76:.1f} kg of embodied carbon")


print("H. Highest continuous gateway power at which a retrofit still adds less than early replacement, W")


def max_power(N, C=C_BOARD, i=G, R=R0, n=1, share=1.0):
    """Eq. (9): power limit for N devices per gateway at equal electricity use, W."""
    return (N * replace(R=R) / share - n * C) * 1000 / (R * i * HOURS)


print("  production  grid     " + "".join(f"{'N = ' + str(N):>9s}" for N in (1, 2, 3, 5, 10, 20)))
for C in (C_BOARD, C_UNIT):
    for k, i in GRID.items():
        print(f"  {C:5.1f} kg    {k:7s} " + "".join(f"{max_power(N, C, i):9.2f}" for N in (1, 2, 3, 5, 10, 20)))

L_BOARD = 10                     # board-class gateway life, years, ASSUMED (tested from 5 to 18)
L_GRADE = 18                     # metering-grade gateway life, years, from a grid operator [Weigel 2021]


def gateway_life(C=C_BOARD, W=W_BOARD, L=L_BOARD, i=G, R=R0):
    """Numerator of Eq. (7) with service-life allocation: production charged as C * R / L."""
    return C * R / L + R * i * W * HOURS / 1000


print("I. Production of the gateway: full charge against service-life allocation (kappa = R / (n L_gw))")
print("  case                                    full charge                    service life")
rows = [(f"Board-class, {k}", C_BOARD, W_BOARD, L_BOARD, i, R0) for k, i in GRID.items()]
rows += [(f"Board-class, gateway life {L} years", C_BOARD, W_BOARD, L, G, R0) for L in (5, 18)]
rows += [("Metering-grade, 8.5 kWh/year", C_UNIT, KWH_LOW / 8.76, L_GRADE, G, R0), ("Metering-grade carbon, 2.1 W", C_UNIT, W_BOARD, L_GRADE, G, R0),
         ("Metering-grade, 8 W", C_UNIT, W_GRADE, L_GRADE, G, R0)]
rows += [(f"Board-class, {R} years remaining", C_BOARD, W_BOARD, L_BOARD, G, R) for R in (2, 5, 10)]
rows += [(f"Metering-grade 8 W, {R} years remaining", C_UNIT, W_GRADE, L_GRADE, G, R) for R in (2, 5, 10)]
for name, C, W, L, i, R in rows:
    a, b = gateway(C, W, i, R, math.ceil(R / L)), gateway_life(C, W, L, i, R)
    print(f"  {name:38s} {a:6.1f} kg {threshold(a, replace(R=R)):24s} | {b:6.1f} kg {threshold(b, replace(R=R))}")
print("  Power limit, W, world average grid, N = 1, 2, 3, 5, 10, 20")
for name, C, L in (("Board-class", C_BOARD, L_BOARD), ("Metering-grade", C_UNIT, L_GRADE)):
    for label, prod in (("full charge", C), ("service life", C * R0 / L)):
        print(f"  {name:15s} {label:13s} " + "".join(f"{(N * replace() - prod) * 1000 / (R0 * G * HOURS):8.2f}" for N in (1, 2, 3, 5, 10, 20)))
print("  Scenarios of section G, ten systems unless stated: board and metering-grade 8 W, full charge | service life | full replacement")
flips = []
for name, i, R, N in (("Central", G, 8, 10), ("Low-carbon grid", .110, 8, 10), ("High-carbon grid", .670, 8, 10), ("Remaining life 2 years", G, 2, 10),
                      ("Remaining life 10 years", G, 10, 10), ("3 systems per gateway", G, 8, 3), ("50 systems per gateway", G, 8, 50)):
    f = [gateway(i=i, R=R) / N, gateway(C_UNIT, 8, i, R) / N]
    s = [gateway_life(i=i, R=R) / N, gateway_life(C_UNIT, 8, L_GRADE, i, R) / N]
    r = replace(R=R)
    flips += [f"{name} ({g})" for g, x, y in zip(("board", "grade"), f, s) if (x < r) != (y < r)]
    print(f"  {name:24s} {f[0]:6.1f} {f[1]:6.1f} | {s[0]:6.1f} {s[1]:6.1f} | {r:6.1f}")
print("  Order of retrofit and replacement changes in:", "; ".join(flips) or "none")

print("J. Limiting cases")
near = lambda x, y: abs(x - y) < 1e-9
checks = {
    "R = L charges the whole new device": near(replace(R=L_SYS), C_SYS),
    "R -> 0 makes replacement free": near(replace(R=0), 0),
    "R -> 0 leaves the full production of a gateway (full charge)": near(gateway(R=0), C_BOARD),
    "R -> 0 makes the gateway free (service-life allocation)": near(gateway_life(R=0), 0),
    "N* does not depend on R under service-life allocation": near(gateway_life(R=2) / replace(R=2), gateway_life(R=10) / replace(R=10)),
    "N = 1 at P_max equals early replacement": near(gateway(W=max_power(1)), replace()),
    "Zero gateway power leaves production only": near(gateway(W=0), C_BOARD),
    "Zero saving leaves C R / L": near(replace(saving=0), C_SYS * R0 / L_SYS),
    "Saving of C / (L I) brings replacement to zero": near(replace(saving=C_SYS / L_SYS / G), 0),
    "Gateway production above replacement gives a negative power limit": max_power(1, C_UNIT) < 0,
    "Eq. (9) inverts Eq. (8)": all(near(gateway(W=max_power(N)) / replace(), N) for N in (1, 2, 3, 5, 10, 20))}
for name, ok in checks.items():
    print(f"  {'pass' if ok else 'FAIL'}  {name}")
assert all(checks.values())

print("K. Combined variation: smallest N by gateway power, grid, and allocation (metering system, 8 years)")
for i in (.110, .458, .670):
    for label, fn in (("full charge", lambda C, W, L, i: gateway(C, W, i)), ("service life", lambda C, W, L, i: gateway_life(C, W, L, i))):
        cells = [math.floor(fn(C, W, L, i) / replace()) + 1 for C, L in ((C_BOARD, L_BOARD), (C_UNIT, L_GRADE)) for W in (1, 2.1, 4, 8)]
        print(f"  {i * 1000:4.0f} g {label:13s} board 1, 2.1, 4, 8 W: {cells[:4]}   metering-grade: {cells[4:]}")

print("L. Saving above which early replacement also beats a new gateway, kWh/year per system")
for name, C, W in (("Board-class, 2.1 W", C_BOARD, W_BOARD), ("Metering-grade, 8 W", C_UNIT, W_GRADE)):
    print(f"  {name:22s} " + ", ".join(f"N = {N}: {(replace() - gateway(C, W) / N) / (R0 * G):.1f}" for N in (3, 5, 10, 20, 50)) + f"; no gateway: {C_SYS / L_SYS / G:.1f}")

print("M. Grid that becomes cleaner: mean intensity over the period 25% below 2025")
g = .75 * G
print(f"  board-class {threshold(gateway(i=g), replace())}; metering-grade 8 W {threshold(gateway(C_UNIT, 8, g), replace())}; saving threshold {C_SYS / L_SYS / g:.1f} kWh/year")
print("N. Sessions per hour of lattice-based cryptography that equal 1% of the allocated replacement (4.6 kg a year)")
print(f"  {.01 * C_SYS / L_SYS / ((2.633e-3 - .328e-3) * HOURS / 3.6e6 * G):.0f} at the largest BLE increment of 2.3 mJ; {.01 * C_SYS / L_SYS / (.0254 * HOURS / 3.6e6 * G):.0f} at a whole handshake of 25.4 mJ")

print("O. Fleet of one million metering systems, central case")
for name, C, W in (("Board-class, 2.1 W", C_BOARD, W_BOARD), ("Metering-grade, 8 W", C_UNIT, W_GRADE)):
    for N in (10, 1):
        units = 1_000_000 // N
        print(f"  {name:22s} {units:9,d} units: {units * W * HOURS / 1000 / 1e6:5.1f} GWh/year, {units * gateway(C, W) / 1e6:6.1f} kt")
SAVE = W_GRADE * HOURS / 1000 - 8.5
print(f"  Early replacement: {replace():.1f} kt; with 8 W units replaced by 8.5 kWh units: {SAVE:.1f} GWh/year saved, {replace() - R0 * G * SAVE:.0f} kt")
print(f"  Largest lattice-based increment: {(2.633e-3 - .328e-3) * HOURS / 3.6e6 * 1e6:.1f} kWh/year for the fleet")
