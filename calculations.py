"""Recalculates every derived number in the article. Run: python3 calculations.py
Inputs are published values (source in brackets) unless marked ASSUMED."""
I = {"Brazil": 0.110, "EU": 0.210, "World": 0.458, "India": 0.670}  # kg CO2e/kWh, 2025 [ember2026]
G = I["World"]
YEAR = 8760

print("A. Yearly energy and carbon of security operations (world average grid)")
def yearly(name, joule, per_year):
    kwh = joule * per_year / 3.6e6
    print(f"  {name:52s} {joule*per_year:10.1f} J  {kwh*1000:9.4f} Wh  {kwh*G*1e6:10.2f} mg CO2e")
yearly("BLE: ML-KEM worst case minus P-256, hourly [liu]", (2633-328)*1e-6, YEAR)
yearly("BLE: ML-KEM worst case, whole exchange, hourly", 2633e-6, YEAR)
yearly("ESP32: Kyber-512 minus ECDH handshake, hourly [gullu]", (38-12)*1e-3, YEAR)
yearly("Pi 5 over 5G: ML-KEM+ML-DSA connection, hourly [hoque]", 0.180, YEAR)
yearly("Pi 5 over 5G: difference to P-256, hourly", 0.004, YEAR)
yearly("Pi Zero: SLH-DSA-SHA2-128s signature, hourly [gillot]", 7.2222, YEAR)
yearly("Pi Zero: SLH-DSA-SHA2-128s signature, daily", 7.2222, 365)
kwh_meter = 17.8  # smart meter basic operation [gahrs]
print(f"  Smart meter own use: {kwh_meter} kWh/yr = {kwh_meter*G:.2f} kg CO2e/yr")

print("B. Embodied carbon forfeited per year of early replacement: C/L")
dev = {  # low, typical, high (kg CO2e), service life L (years)
 "Occupancy sensor": (0.6, 1.4, 3.2, 10),        # [pirson]; L ASSUMED
 "Small UAV": (6.1, 14.1, 23.4, 5),              # [pirson]; L ASSUMED
 "EV charger (whole life cycle)": (65.4,65.4,65.4,10),  # [wallbox]
 "Smart meter with gateway": (82, 82, 82, 18),   # [weigel]
 "Smart meter, gateway part": (61.5,61.5,61.5,18), # 75% of 82 [weigel]
 "Vehicle ECU": (154,154,154,20),                # [kleiven]; L = vehicle life [negri]
 "Battery electric car": (10400,10400,10400,20), # 6.5 t + 3.9 t [negri]
}
for k,(a,b,c,L) in dev.items():
    print(f"  {k:32s} {a/L:8.3f} {b/L:8.3f} {c/L:8.3f} kg per year")

print("C. Retrofit break-even, R = 8 years, gateway 6.5 kg [gaggero], 2.1 W [coc]")
R, Cgw, W = 8, 6.5, 2.1
Egw = W*YEAR/1000
print(f"  Gateway electricity {Egw:.1f} kWh/yr")
import math
for r,g in I.items():
    tot = Cgw + R*g*Egw
    row = [f"{r:7s} gateway total {tot:6.1f} kg"]
    for k in ("Occupancy sensor","Smart meter with gateway"):
        a,b,c,L = dev[k]
        row.append(f"{k}: replace {b*R/L:.2f} kg, N >= {math.ceil(tot/(b*R/L))} (range {math.ceil(tot/(c*R/L))}-{math.ceil(tot/(a*R/L))})")
    print("  " + "; ".join(row))
tot5 = Cgw + R*G*5*YEAR/1000
print(f"  World grid, 5 W gateway (ASSUMED): {tot5:.1f} kg; sensor N >= {math.ceil(tot5/1.12)}, meter N >= {math.ceil(tot5/(82*8/18))}")

print("D. Break-even efficiency gain for a smart meter")
for r,g in I.items():
    print(f"  {r}: new unit must save {82/18/g:.1f} kWh per year")
print("E. Fleet example: 1 million smart meters retired 5 years early:",
      f"{82/18*5*1e6/1e6:.1f} kt CO2e")
print("F. Use phase of smart meter:", 558-82, "kg;", f"{82/558*100:.1f}% production")
print("G. Size ratios: ML-KEM-768 ct/32 =", 1088/32, "; ML-DSA-44 sig/64 =", round(2420/64,1), "; SLH-DSA-128s/64 =", 7856/64)
print("H. Ratio of sensor annualized embodied to hourly BLE extra:", round(0.14/ (20.1918/3.6e6*G)))

print("I. Sensitivity of the break-even number (world average grid unless stated)")
def need(total, delta): return math.floor(total / delta) + 1
S, M = 1.4 * 8 / 10, 82 * 8 / 18          # forfeited carbon, sensor and metering system, R = 8
el = 8 * G * Egw                            # gateway electricity over 8 years, kg
print(f"  Gateway: {2.1*8*YEAR/1000:.1f} kWh, {el:.1f} kg electricity + 6.5 kg embodied = {el+6.5:.1f} kg")
for name, f, gw in (("base case", 1, 1), ("grid falls linearly by 50% over 8 years", .75, 1),
                    ("carbon-free electricity (limit)", 0, 1), ("gateway replaced once", 1, 2)):
    t = 6.5 * gw + el * f
    print(f"  {name:42s} total {t:6.1f} kg; sensor N >= {need(t,S)}, metering system N >= {need(t,M)}")
d = M - 8 * G * 5                           # new meter saves 5 kWh a year (ASSUMED)
print(f"  New meter saves 5 kWh/yr: replacement {d:.1f} kg, metering system N >= {need(el+6.5,d)}")
el18 = 18 * G * Egw                         # R = 18 years, gateway replaced every 8 years (3 units)
for name, f in (("constant grid", 1), ("grid falls linearly to zero", .5)):
    t = 19.5 + el18 * f
    print(f"  18 years, 3 gateways, {name:28s} total {t:6.1f} kg; replacement 82.0 kg; N >= {need(t,82)}")

print("J. Three carbon-accounting views of early replacement (R = 8 years, equal electricity use)")
def events(H, L, R0=0):              # units manufactured in [R0, H) when each lasts L years
    return max(0, math.ceil((H - R0) / L))
for name, C, L, Hs in (("Occupancy sensor", 1.4, 10, (8, 10, 18, 20)), ("Smart metering system", 82, 18, (8, 18, 26, 36))):
    print(f"  {name}: brought forward {C} kg by {R} years; annualized {C*R/L:.2f} kg")
    for H in Hs:
        a, b = events(H, L), events(H, L, R)
        print(f"    horizon {H:2d} y: {a} against {b} units, difference {C*(a-b):.1f} kg")
    n = 20000
    mean = sum(events(8 + L*(i+.5)/n, L) - events(8 + L*(i+.5)/n, L, R) for i in range(n)) / n
    print(f"    mean over horizons spanning one full cycle: {C*mean:.2f} kg (equals C*R/L)")

print("K. Gateway cases (8 years, world average grid): total kg, sensors, metering systems")
P0 = 2.1
def gw(Cg=6.5, P=P0, i=G, n=1, share=1.0, R=8): return share*(n*Cg + R*i*P*YEAR/1000)
def row(name, t, R=8, Cs=1.4, Ls=10, Cm=82, Lm=18, reuse=0):
    s, m = Cs*R/Ls*(1-reuse), Cm*R/Lm*(1-reuse)
    print(f"  {name:58s} {t:6.1f}  {need(t,s):4d}  {need(t,m):3d}")
row("New dedicated gateway (central)", gw())
row("Existing gateway, firmware update, +0.1 W (ASSUMED)", gw(Cg=0, P=0.1))
row("Existing gateway swapped for one with equal power", gw(P=0))
row("New gateway, 25% of burden allocated to this task (ASSUMED)", gw(share=.25))
row("New gateway replaced once", gw(n=2))
print("L. One-at-a-time sensitivity")
for name, k in (("grid 110", dict(i=.110)), ("grid 670", dict(i=.670)), ("power 1 W", dict(P=1)), ("power 5 W", dict(P=5)),
                ("gateway embodied 6", dict(Cg=6)), ("gateway embodied 10", dict(Cg=10))):
    row(name, gw(**k))
for r in (2, 4, 10): row(f"remaining life {r} years", gw(R=r), R=r)
row("sensor embodied 0.6 / meter 41 (-50%, ASSUMED)", gw(), Cs=.6, Cm=41)
row("sensor embodied 3.2 / meter 123 (+50%, ASSUMED)", gw(), Cs=3.2, Cm=123)
row("sensor life 8 / meter life 12", gw(), Ls=8, Lm=12)
row("sensor life 15 / meter life 20", gw(), Ls=15, Lm=20)
row("half of remaining service recovered by reuse", gw(), reuse=.5)
print(f"  floor for long R: {G*Egw/(1.4/10):.1f} sensors, {G*Egw/(82/18):.2f} metering systems")
print("M. Combined scenarios")
row("favors retrofit: 110 g, 1 W, 6 kg, high device carbon", gw(6,1,.110), Cs=3.2, Cm=123)
row("central", gw())
row("favors replacement: 670 g, 5 W, 10 kg, low device carbon", gw(10,5,.670), Cs=.6, Cm=41)
print("N. Additional yearly equivalents, hourly operation")
yearly("Cortex-M4 TLS, Dilithium+Kyber level 1, mutual, client [tasopoulos2023]", 15.01e-3, YEAR)
yearly("  difference to ECDSA+ECDHE", -3.23e-3, YEAR)
yearly("Cortex-M4 TLS, SPHINCS+ small, mutual, client", 11.76786, YEAR)
print("O. Professional UAV [figliozzi2017]: batteries", f"{4*.777*140:.0f} kg, airframe and other {56/10.1:.1f} kg per kg tare; 56/3 = {56/3:.1f}, 491/3 = {491/3:.0f} kg per year")

print("P. Module replacement: kappa*n*C_mod, installation and electricity change set to zero")
F = 0.20                                     # module share of device production carbon, ASSUMED
for name, C, L in (("Sensor", 1.4, 10), ("Metering system", 82, 18)):
    full = C*8/L
    print(f"  {name}: full replacement {full:.2f} kg; module at 20% {F*C:.2f} kg; module wins while its share is below R/L = {8/L*100:.0f}% ({full:.2f} kg)")
    t = gw(); print(f"    new gateway beats the module from N = {need(t, F*C)}; beats full replacement from N = {need(t, full)}")
print(f"  Metering gateway part, 61.5 kg: retired with the meter {61.5:.1f} kg; used for its full 18 years {61.5*8/18:.1f} kg; whole system {82*8/18:.1f} kg")
print(f"    share 75%: needs R > {0.75*18:.1f} years to beat full replacement when it retires with the meter")

print("Q. Operating term of PQC over eight years, world average grid: R*I*(E_crypto + E_comm + E_update)")
def pqc(joule_op, joule_update=100, updates=4, ops=YEAR, R=8, i=G):   # update energy and count ASSUMED
    return R*i*(joule_op*ops + joule_update*updates)/3.6e6
for name, j in (("Cortex-M4 lattice handshake, whole", 15.01e-3), ("Pi 5 connection over 5G, whole", 0.180), ("Cortex-M4 SPHINCS+ handshake, whole", 11.76786)):
    c = pqc(j); print(f"  {name:40s} {c*1000:8.2f} g; sensor threshold if replacement alone carries it: {need(gw(), 1.12+c)}")
print(f"  updates alone: {pqc(0)*1000:.2f} g; energy equal to replacing one sensor: {1.12/8/G:.3f} kWh a year")

print("R. Scenarios, kg CO2e per device; module share 20%; gateway life 10 years (ASSUMED)")
LG = 10
print(f"  {'scenario':34s} exist   new | s.mod s.full | m.mod m.full")
for name, i, Rs, Rm, N in (("Central", G, 8, 8, 20), ("Low-carbon grid, 110 g", .110, 8, 8, 20), ("High-carbon grid, 670 g", .670, 8, 8, 20),
                          ("Short remaining life, 2 years", G, 2, 2, 20), ("Long remaining life, 10 years", G, 10, 10, 20),
                          ("Low utilization, 3 devices", G, 8, 8, 3), ("High utilization, 100 devices", G, 8, 8, 100)):
    n = math.ceil(Rs/LG)
    print(f"  {name:34s} {gw(Cg=0,P=.1,i=i,R=Rs)/N:5.2f} {gw(i=i,R=Rs,n=n)/N:6.2f} | {F*1.4:.2f} {1.4*Rs/10:.2f} | {F*82:.1f} {82*Rm/18:.1f}")

print("S. Contours of N* for the sensor: gateway power (W) at which N* takes the given value")
for Nn in (20, 40, 66, 100, 150, 200):
    print(f"  N*={Nn:3d}: " + ", ".join(f"R={r}: {(Nn*.14*r-6.5)/(r*G*8.76):.2f}" for r in (2, 4, 6, 8, 10)))
print("   Map for metering, R = 8: N at which a new gateway equals full replacement and a 20% module")
for r, i in I.items(): print(f"  {r}: {gw(i=i)/(82*8/18):.2f}, {gw(i=i)/16.4:.2f}")
