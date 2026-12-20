# Common-source amplifier with gm/ID (gpdk180, PMOS current-source load)

Sourin Das · December 2026

This is the second version of the common-source stage in this repository. The ideal current-source load of the first version is replaced by a real PMOS current source, biased from a current mirror. The design uses the exact gm/ID relations throughout, with no assumption that the PMOS and NMOS output conductances are equal.

In simulation the stage gives **45.1 V/V (33.08 dB)** of gain and a **99.5 MHz** unity-gain frequency into 1 pF, with a clean single-pole response. Both transistors are 360 nm long and biased at gm/ID ≈ 10. NM0 is 4.55 µm wide and PM0 is 23 µm, they carry 65.2 µA, and the input is biased at Vgs = 653.443 mV.

## Repository layout

| Folder | Contents |
| --- | --- |
| `data/` | Virtuoso `.vcsv` exports of the NMOS and PMOS lookup sweeps (W = 10 µm, six lengths) |
| `images/` | Testbench schematics, lookup curves and simulation screenshots used below |
| `netlist/` | Spectre netlist of the final run (`cs_amp_pmos_load.scs`) |
| `script/` | `figures.py`, which redraws the lookup figure and the two schematics from `data/` |

## 1. Specifications

| Spec | Value |
| --- | --- |
| Gain-bandwidth product (GBW) | 100 MHz |
| Load capacitance C\_L | 1 pF |
| DC gain A0 | at least 30 V/V (29.5 dB) |
| Supply | 1.8 V (gpdk180) |
| Load | PMOS current source, biased by a current mirror |

## 2. What changes with a real load

With an ideal current source the only conductance at the output was the NMOS’s own gds. A real PMOS load adds its gds in parallel. The NMOS still converts the input into a current gm,N·vin, and that current now flows into both output conductances.

```math
A_0 = \frac{g_{m,N}}{g_{ds,N} + g_{ds,P}}
```

Both transistors are stacked in series, so the same current ID flows through each. Dividing the top and bottom by ID changes nothing, but it turns every term into a per-amp quantity, which is the form the lookup tables give.

```math
A_0 = \frac{(g_m/I_D)_N}{(g_{ds}/I_D)_N + (g_{ds}/I_D)_P}
```

Each gds/ID comes from two lookup quantities, because gds/ID can be written as (gm/ID) × (gds/gm).

```math
\left(\frac{g_{ds}}{I_D}\right) = \frac{(g_m/I_D)}{(g_m/g_{ds})}
```

The gain therefore depends only on the two lengths and the two gm/ID values. Widths and current cancel out. The PMOS’s gm does not appear, because its gate is held at a fixed bias and never sees the signal.

When both devices run at the same gm/ID, the formula reduces to the two intrinsic gains combined like resistors in parallel, so the result is always smaller than either one.

```math
A_0 = \frac{1}{\dfrac{1}{(g_m/g_{ds})_N} + \dfrac{1}{(g_m/g_{ds})_P}}
```

Two roughly equal devices must therefore each reach gm/gds ≥ 60 to give 30 V/V.

## 3. Characterisation (lookup data)

![Characterisation testbenches](images/tb_characterisation_nmos_pmos.png)

Each device type was swept on its own testbench, one run per device so that every exported quantity shares the same sweep points.

| Setting | NMOS | PMOS |
| --- | --- | --- |
| Device | nmos1, W = 10 µm, Fingers = 1, Multiplier = 1 | pmos1, W = 10 µm, Fingers = 1, Multiplier = 1 |
| Terminals | source and bulk at 0 V, drain at 0.9 V | source and bulk at 1.8 V, drain at 0.9 V |
| Gate sweep | 0 to 1.8 V in 10 mV steps | 0 to 1.8 V in 10 mV steps |
| Lengths | 180 nm, 360 nm, 540 nm, 720 nm, 1 µm, 2 µm | same |
| Models | gpdk180 v3.3, `section=stat`, 27 °C | same |

So |VDS| = 0.9 V and VSB = 0 for both. Save DC Operating Point was turned on, and the raw quantities id, gm, gds, gmoverid, cgg and cdd were exported against the gate voltage. Every ratio used below (gm/gds, fT = gm/(2π·Cgg), ID/W, Cdd/gm) is computed from those raw files on the same points.

**Checks on the data.**

- The derived plots exported from Virtuoso (gm/gds and fT against gm/ID) agree with the same ratios built from the raw files to machine precision.
- The NMOS ID/W export matches gm ÷ (gm/ID) ÷ 10 µm to 1 part in 10⁷.
- Lengths repeated from earlier runs (180 nm, 360 nm, 1 µm, 2 µm) give the same gm/gds and fT to every digit.
- For the PMOS, gm/|id| matches Spectre’s gmoverid everywhere in the design range. It differs by up to 1% only with the device fully off, where id is a few pA.
- The PMOS drain current is negative everywhere. That is Spectre’s sign convention: current into the drain counts as positive. |ID| is used for sizing.

**File names in `data/`.** One PMOS export came from the wrong ADE output row. It holds gds against gm/ID, so it is named `PMOS_gmoverid_gds_10u.vcsv`. PMOS ID/W is computed from gm ÷ (gm/ID) ÷ 10 µm instead.

## 4. Lookup data

![Lookup curves](images/lookup_curves.png)

The figure shows four of the six lengths; the tables give all of them. Values are at gm/ID = 10, the operating point chosen in section 5.

NMOS

| L | gm/gds | gds/ID (1/V) | ID/W (µA/µm) | Cdd/gm (ps) | fT (GHz) | VGS (V) |
| --- | --- | --- | --- | --- | --- | --- |
| 180 nm | 40.4 | 0.248 | 28.3 | 4.36 | 24.4 | 0.677 |
| **360 nm** | **93.7** | **0.107** | **14.3** | **8.62** | **7.43** | **0.656** |
| 540 nm | 160 | 0.062 | 8.85 | 13.9 | 3.32 | 0.652 |
| 720 nm | 204 | 0.049 | 6.82 | 18.1 | 2.02 | 0.647 |
| 1 µm | 265 | 0.038 | 5.08 | 24.4 | 1.14 | 0.644 |
| 2 µm | 462 | 0.022 | 2.84 | 43.6 | 0.34 | 0.620 |

PMOS

| L | gm/gds | gds/ID (1/V) | ID/W (µA/µm) | Cdd/gm (ps) | fT (GHz) | VSG (V) |
| --- | --- | --- | --- | --- | --- | --- |
| 180 nm | 47.7 | 0.210 | 7.67 | 17.7 | 6.73 | 0.677 |
| **360 nm** | **94.8** | **0.106** | **2.83** | **47.8** | **1.48** | **0.628** |
| 540 nm | 133 | 0.075 | 1.78 | 76.2 | 0.66 | 0.624 |
| 720 nm | 172 | 0.058 | 1.32 | 103 | 0.38 | 0.621 |
| 1 µm | 226 | 0.044 | 0.94 | 144 | 0.20 | 0.619 |
| 2 µm | 410 | 0.024 | 0.45 | 299 | 0.05 | 0.598 |

**NMOS against PMOS at the same length.**

- **Width.** The PMOS carries 4–6 times less current per µm of width, so for the same current it is 4–6 times wider.
- **Drain capacitance.** Cdd per µm is similar for the two devices, so the wider PMOS has a 4–7 times larger Cdd/gm. Its drain capacitance is what costs bandwidth.
- **Speed.** PMOS fT is 3.6 times lower at 180 nm, and the gap grows to 6–7 times at 1–2 µm. Hole mobility is lower, and at short L velocity saturation narrows the NMOS’s advantage.
- **Intrinsic gain.** The PMOS is slightly better at short L (47.7 against 40.4 at 180 nm) and worse at long L. The two are about equal at 360 nm.

## 5. Choice of L and gm/ID

**180 nm for both devices fails.** At gm/ID = 10:

```math
A_0 = \frac{10}{10/40.4 + 10/47.7} = \frac{10}{0.248 + 0.210} \approx 21.9\ \mathrm{V/V}
```

With an ideal load the gain was the NMOS’s intrinsic gain, 10/0.248 = 40.4. The PMOS adds 0.210 to a denominator of 0.248, nearly doubling it, so the gain almost halves. Raising gm/ID does not rescue 180 nm: even at gm/ID = 20 the pair reaches only about 27.5 V/V.

**360 nm for both, at gm/ID = 10.** This is the shortest length in the data set where two identical devices clear 30 V/V, with margin:

```math
A_0 = \frac{10}{10/93.7 + 10/94.8} = \frac{10}{0.107 + 0.106} \approx 47.1\ \mathrm{V/V}\ (33.5\ \mathrm{dB})
```

Longer lengths give more gain but cost bandwidth through the PMOS’s drain capacitance (section 6), so the shortest length that meets the spec with margin is the right choice.

## 6. Sizing

**gm from the GBW, including the transistors’ own drain capacitance.** At high frequency the NMOS’s signal current charges everything on the output node: C\_L plus both drain capacitances.

```math
\mathrm{GBW} = \frac{g_{m,N}}{2\pi\,(C_L + C_{dd,N} + C_{dd,P})}
```

Each drain capacitance is written as its device’s gm times the width-independent ratio Cdd/gm from the tables. Both devices carry the same current, so the PMOS’s gm is the NMOS’s gm scaled by the ratio of their gm/ID values. Solving for gm,N gives

```math
g_{m,N} = \frac{2\pi\cdot\mathrm{GBW}\cdot C_L}{1 - 2\pi\cdot\mathrm{GBW}\left[(C_{dd}/g_m)_N + \dfrac{(g_m/I_D)_P}{(g_m/I_D)_N}(C_{dd}/g_m)_P\right]}
```

The numerator is the ideal-load value, 628.3 µS. The bracket is the fraction of gm,N spent charging drain capacitance instead of C\_L, so gm,N must grow by that much to still deliver 100 MHz into 1 pF. Here the bracket is 8.62 ps + 47.8 ps = 56.4 ps, which costs 3.55%.

**Current and widths.** gm/ID is the transconductance per amp of bias current, and ID/W is the current per µm of width at that operating point.

```math
I_D = \frac{g_{m,N}}{(g_m/I_D)_N}, \qquad W = \frac{I_D}{(I_D/W)}
```

| Quantity | Value |
| --- | --- |
| gm,N | 628.3 µS / (1 − 0.0355) = 651.4 µS |
| ID | 651.4 / 10 = 65.1 µA |
| W\_N | 65.1 / 14.32 = 4.55 µm |
| W\_P | 65.1 / 2.83 = 23.0 µm |
| VGS,N / VSG,P (lookup) | 0.656 V / 0.628 V |
| Predicted gain | 47.1 V/V (33.5 dB) |

These values hold with the output near 0.9 V, because the lookup data was taken at |VDS| = 0.9 V.

## 7. Amplifier testbench

![Amplifier testbench](images/tb_pmos_load.png)

PM1 is diode-connected: its gate and drain are joined at Vbp. The reference current I5 pulls 65.1 µA out of that node, and PM1 settles at whatever VSG carries it. PM0 shares PM1’s gate and source, so it copies that current to the output. NM0 is driven by V0, whose DC value is the design variable Vgs and whose AC magnitude is 1.

Because the gain is about 45, the output’s DC level is extremely sensitive to Vgs: 1 mV of Vgs moves Vout by about 45 mV. Vgs is therefore found with a fine DC sweep, as the value where Vout crosses 0.9 V:

`cross(VDC("/Vout") 0.9 1 "either")`

Analyses: DC sweep of Vgs from 0 to 1.8 V in 0.1 mV steps with the operating point saved, and AC from 1 Hz to 100 GHz. The final netlist is in `netlist/cs_amp_pmos_load.scs`. PM1’s width (23.8 µm) is typed as a number there; the reason is in section 8.4.

## 8. Problems during simulation and how they were solved

### 8.1 PM0 wired as a diode instead of a current source

**Symptom.** The DC sweep showed Vout falling almost linearly from about 1.8 V to 0.5 V across the whole Vgs range, a slope of only about 1 V/V. Vout crossed 0.9 V at Vgs ≈ 0.965 V, far from the expected 0.656 V. PM0’s current followed the NMOS up to 1.3 mA instead of staying near 65 µA.

![Diode-connected load: DC sweep](images/p1_diode_load_dc.png)

**Cause.** PM0’s gate was wired to its own drain, the output. The operating point showed it directly: vgs = vds = −637 mV for PM0, with gate and output both at 1.1629 V. A diode-connected PMOS behaves like a resistor of about 1/gm,P, so the gain is gm,N/gm,P = 696/720 ≈ 0.97 V/V.

![Diode-connected load: schematic](images/p1_diode_load_schematic.png)

**Fix.** The wire from PM0’s gate to the output was removed, and the bias mirror was added: PM1 as a diode with a reference current I5 = 65.1 µA, and PM0’s gate on the shared node Vbp.

### 8.2 DC sweep too coarse to find the bias point

**Symptom.** Zooming the DC plot into 600–700 mV showed both curves made of straight segments with corners every 10 mV. The Vout = 0.9 V marker (656.7523 mV) was a straight-line interpolation between two simulated points.

![Coarse 10 mV sweep](images/p2_coarse_sweep.png)

**Cause.** The DC analysis still used 10 mV steps. With a gain of about 45, one 10 mV step moves Vout by roughly 450 mV, across the steepest and most curved part of the transfer curve.

**Fix.** The DC analysis step was set to 0.1 mV. The real crossing came out at 656.7623 mV. The interpolation was only 10 µV off, because the curve happens to be almost straight right at 0.9 V, but the bias point is now measured rather than lucky.

### 8.3 NMOS width set to WP instead of WN

**Symptom.** In one run the output sat at 15 mV at the design Vgs, and the AC gain was only about 0.09 V/V. The DC transition had moved from about 0.657 V to about 0.5 V. (The reference current had also been changed to 55 µA in that run.)

![WP instead of WN: plots](images/p3_wn_wp_plots.png)

**Cause.** NM0’s width field held the design variable WP (23 µm) instead of WN (4.55 µm). The operating point gave it away. NM0 carried 62.6 µA with only 15 mV across it, in deep triode. In triode, gm ≈ µCox·(W/L)·VDS, so 364.5 µS at 15 mV implies a W/L of roughly 65–80, against 12.6 for 4.55 µm/360 nm. 23 µm/360 nm gives 64.

![WP instead of WN: operating point](images/p3_wn_wp_schematic.png)

**Fix.** NM0’s width was set back to WN and I5 back to 65.1 µA. The design variables were not the problem; the instance property was.

### 8.4 PM0 carrying 3.5% more current than the reference

**Symptom.** With the circuit correct and Vout = 0.9 V (Vgs = 656.76 mV), PM1 carried exactly 65.1 µA but PM0 and NM0 carried 67.36 µA. NM0 ran at gm/ID = 664.2/67.36 = 9.86 instead of 10, and the unity-gain frequency was about 101 MHz (+0.09 dB at 100 MHz).

![Mirror ratio before the fix](images/p4_mirror_before_fix.png)

**Cause.** Channel-length modulation. PM1, as a diode, has VSD = VSG = 0.626 V, while PM0 sits at VSD = 0.9 V. The device with the larger VSD carries more current at the same VSG. The measured ratio, 67.36/65.1 = 1.035, is close to what the lookup predicts: gds/ID × ΔVSD = 0.106 × 0.27 ≈ 3%.

**Fix.** PM1 was widened by the measured ratio, keeping Iref at 65.1 µA. A wider PM1 carries the same current at a slightly smaller VSG, and PM0 shares that VSG, so its current drops in proportion.

```math
W_{PM1} = W_{PM0}\cdot\frac{I_{PM0}}{I_{PM1}} = 23\ \mu\mathrm{m}\times\frac{67.36}{65.1} \approx 23.8\ \mu\mathrm{m}
```

PM0 was left at 23 µm, because it is in the signal path and its width sets the gds/ID and Cdd the design relies on. Trimming Iref down to 65.1 × 65.1/67.36 = 62.92 µA would have worked equally well.

After the change, the old Vgs no longer gave Vout = 0.9 V: NM0 now sank slightly more than PM0 supplied, and Vout fell to 0.752 V.

![After widening PM1, old Vgs](images/p4_after_widening_old_vgs.png)

Raising Vout by 0.148 V at a gain of 45 needs about 3.3 mV less Vgs. The fine sweep found the new crossing at 653.443 mV, matching that estimate.

## 9. Final results

**Operating point at Vgs = 653.443 mV**

![Final operating point](images/final_operating_point.png)

| Quantity | Measured | Design |
| --- | --- | --- |
| Vout | 900.005 mV | 0.9 V |
| ID (PM0 = NM0) | 65.17 µA | 65.1 µA |
| NM0 gm, gm/ID | 652.7 µS, 10.02 | 651.4 µS, 10 |
| PM0 gm, gm/ID | 680.8 µS, 10.45 | gm/ID = 10 |
| PM1 | 65.1 µA at VSG = 622.7 mV | |
| Vbp | 1.17729 V | |
| Supply current, power | 130.3 µA, 234.5 µW | |

Once the current was right, NM0’s gm/ID came back to 10.02. The 9.86 seen before the mirror fix was caused entirely by the extra current pushing NM0 further into strong inversion.

**DC transfer curve**

![Final DC sweep](images/final_dc_sweep.png)

Below about 0.6 V the NMOS is barely on, PM0 is in triode and Vout sits near 1.8 V. Between about 0.63 V and 0.68 V both transistors are saturated; this is where the gain lives, and the bias point sits in the middle of it. Above about 0.7 V the NMOS is in triode and Vout falls toward ground.

**AC response**

![Final AC response](images/final_ac.png)

![Final measurements](images/final_measurements.png)

| | Spec | Lookup design | Simulation |
| --- | --- | --- | --- |
| Gain | ≥ 30 V/V | 47.1 V/V (33.5 dB) | 45.1 V/V (33.08 dB) |
| Unity-gain frequency | 100 MHz | 100 MHz | 99.5 MHz |
| Phase at 100 MHz | | | 91.23° |
| f−3dB | | | ≈ 2.2 MHz (99.5/45.1) |

**The phase confirms a single pole.** The low-frequency phase of 180° is the inversion. A single pole adds a lag of arctan(f/f−3dB), which at the unity-gain frequency is arctan(A0):

```math
\arctan(45.1) = 88.73^\circ
```

That puts the phase at 180° − 88.73° = 91.27° at unity gain. The measured 91.23° at 100 MHz differs by only 0.04°, so the RHP zero and any higher poles contribute almost nothing below 100 MHz.

## 10. Where the last 0.5% of GBW went

In a single-pole stage, unity gain occurs where the NMOS’s gm exactly charges the total output capacitance, so the measured unity-gain frequency gives that capacitance directly.

```math
C_{total} = \frac{g_{m,N}}{2\pi f_u} = \frac{652.7\ \mu\mathrm{S}}{2\pi\times 99.5\ \mathrm{MHz}} \approx 1.044\ \mathrm{pF}
```

The lookup Cdd values, scaled to the final widths, account for 36.7 fF of the 44 fF above C\_L. The remaining 7.5 fF comes from the mirror. In the characterisation bench, the PMOS gate sat on an ideal DC source, a perfect AC ground. In the amplifier, PM0’s gate sits on Vbp, which the diode PM1 holds only through an impedance of 1/gm,PM1 ≈ 1.5 kΩ. The output signal couples through PM0’s gate-drain capacitance onto Vbp, and PM0’s own gm turns that small Vbp swing back into output current. The added capacitance is

```math
C_{extra} \approx C_{gd,P}\cdot\frac{g_{m,PM0}}{g_{m,PM1}}
```

With gm,PM0 ≈ gm,PM1, the mirror makes Cgd,P count twice instead of once.

| Output capacitance | Value |
| --- | --- |
| C\_L | 1000 fF |
| NMOS Cdd (lookup, scaled to 4.55 µm) | 5.6 fF |
| PMOS Cdd (lookup, scaled to 23 µm) | 31.1 fF |
| Cgd,P through the mirror: 7.532 fF × (680.8/684.0) | 7.5 fF |
| Total | 1.0442 pF |

652.7 µS / (2π × 1.0442 pF) gives 99.5 MHz, the simulated value. Cgd of PM0 was read from the operating point (`OP("/PM0" "cgd")` = 7.532 fF).

An earlier guess, that part of the drain-junction perimeter does not scale with width, was ruled out by the netlist. gpdk180 writes the drain perimeter as PD = 2W + 1.2 µm, so only 1.2 µm fails to scale. That is far too small to matter, and for the 23 µm PMOS it would even push the other way.

## 11. Limitations and next steps

- **Gain is 4% below the lookup prediction** (45.1 against 47.1 V/V). The devices at their final widths do not follow the 10 µm data exactly. NM0 reaches the design current at 653.4 mV instead of the lookup’s 656 mV. PM0 runs at gm/ID = 10.45 instead of 10 at the design current density. Its gds/ID probably differs too. Splitting the 4% between the two devices would need gds of each from the operating point.
- **GBW is 99.5 MHz, 0.5% under 100 MHz.** It is fully explained by the mirror coupling in section 10. 100 MHz was not treated as a hard limit here. Including Cgd,P·(gm,PM0/gm,PM1) in the sizing formula, or raising Iref slightly, would close it.
- **The bias depends on an exact Vgs.** With an ideal voltage at the input, Vout sits at 0.9 V only for one value of Vgs, to within a fraction of a millivolt. A real stage would set the output level with feedback or a replica bias.
- **The mirror doubles the power.** The bias branch draws as much as the amplifier. A scaled-down mirror (for example PM1 a quarter of PM0’s width, with a quarter of the current) would save most of it. It would also make gm,PM1 four times smaller, so the Cgd coupling of section 10 would grow by the same factor and cost more GBW.
- **Nominal only.** No corners, temperature sweep or mismatch were run.
- **Lookup lengths.** The data covers 180 nm, 360 nm, 540 nm, 720 nm, 1 µm and 2 µm. Intermediate lengths such as 250 nm are not in this run.
