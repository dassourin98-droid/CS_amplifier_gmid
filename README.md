# Common-source amplifier with gm/ID (gpdk180, ideal current-source load)

Sourin Das · December 2026

A single NMOS common-source stage in gpdk180 meets both specs in simulation: about 39.4 V/V of gain and a 99.87 MHz unity-gain frequency into 1 pF. The device is L = 180 nm, W = 2.2 µm, biased at 62.8 µA with Vgs = 662.4 mV. The load is an ideal current source; a version with a PMOS current-source load is in [pmos_load/](pmos_load/).

## Repository layout

| Folder | Contents |
| --- | --- |
| `images/` | Testbench schematics, lookup curves and simulation screenshots used below |
| `data/` | Virtuoso `.vcsv` exports of the four lookup sweeps (x, y pairs for L = 180n, 1u, 360n, 540n) |
| `script/` | `plot_lookup_curves.py`, which redraws `images/lookup_curves.png` from `data/` |
| `netlist/` | Spectre netlists of the final run (cs_amp_final.scs) |
| `pmos_load/` | Second version with a PMOS current-source load: its own README, lookup data, images, netlist and PDF |

## 1. Specifications and what they imply

| Spec | Value |
| --- | --- |
| Gain-bandwidth product (GBW) | 100 MHz |
| Load capacitance C\_L | 1 pF |
| DC gain A0 | 30 V/V (29.5 dB) |
| Supply | 1.8 V (gpdk180) |
| Load | Ideal current source |

**Gain in decibels.** Voltage gain in dB is 20 times the log of the voltage ratio, so “≈ 30 dB” is a rounding of 29.5 dB.

```math
A_{0,\mathrm{dB}} = 20\log_{10}(30) = 29.5\ \mathrm{dB}
```

**Required gm.** At high frequency the small-signal current gm·vin flows entirely into C\_L. The gain falls to 1 where gm times C\_L’s impedance, 1/(2πf·C\_L), equals 1, and that frequency is the GBW.

```math
\mathrm{GBW} = \frac{g_m}{2\pi C_L} \;\Rightarrow\; g_m = 2\pi \cdot \mathrm{GBW} \cdot C_L = 2\pi \cdot 10^{8} \cdot 10^{-12} \approx 628\ \mu\mathrm{S}
```

This gm is a minimum. The transistor’s own drain capacitance adds to C\_L, so the real load is slightly larger than 1 pF.

**Required output resistance.** The input creates a current gm·vin, and that current flows into the total resistance at the output node. The output voltage is that current times Rout, so the gain is gm·Rout.

```math
A_0 = g_m R_{out} \;\Rightarrow\; R_{out} = \frac{30}{628\ \mu\mathrm{S}} \approx 47.7\ \mathrm{k\Omega}
```

**Intrinsic-gain target.** The NMOS conductance and the load conductance both connect the output node to AC ground, so they add. An ideal current source carries no small-signal current, so its conductance is zero.

```math
R_{out} = \frac{1}{g_{ds,N} + g_{load}}, \qquad g_{load} = 0 \;\Rightarrow\; \frac{g_m}{g_{ds,N}} \ge 30
```

The transistor’s own intrinsic gain, gm/gds, must therefore supply the whole 30 V/V. The gm/ID method targets gm/gds rather than Rout, because ro scales with 1/ID while gm·ro barely depends on current at fixed gm/ID and L. That makes gm/gds something a lookup curve can give.

**Bandwidth.** For a single-pole amplifier, gain × bandwidth is constant, so the −3 dB corner is GBW divided by the DC gain.

```math
f_{-3\mathrm{dB}} = \frac{\mathrm{GBW}}{A_0} = \frac{100\ \mathrm{MHz}}{30} \approx 3.3\ \mathrm{MHz}
```

This holds for exactly 30 V/V. The final design has about 39.4 V/V, so its corner sits near 2.5 MHz.

## 2. Characterisation testbench (lookup curves)

The lookup curves come from a DC sweep of one NMOS, with its operating point saved at every sweep step.

![DC characterisation testbench](images/tb_characterisation.png)

Figure 1. DC characterisation testbench. V0 sweeps Vgs from 0 to 1.8 V in 10 mV steps while V1 holds the drain at 0.9 V. L is swept parametrically, and the operating point is saved at every step.

| Item | Setting |
| --- | --- |
| Device | gpdk180 nmos1, instance NM0 |
| W, fingers, multiplier | 10 µm, 1, 1 (plain numbers) |
| L (parametric sweep) | 180 nm, 360 nm, 540 nm, 1 µm |
| VDS | 0.9 V fixed (VDD/2, near the planned output level) |
| VGS | DC sweep 0 to 1.8 V in 10 mV steps |
| DC analysis option | Save DC Operating Point on (oppoint=rawfile) |
| Temperature | 27 °C |

Calculator expressions, all plotted against gm/ID. OS() reads an operating-point parameter at every step of the DC sweep.

| Curve | Expression | Used for |
| --- | --- | --- |
| gm/gds vs gm/ID | `waveVsWave(?x OS("/NM0" "gmoverid") ?y (OS("/NM0" "gm") / OS("/NM0" "gds")))` | Choosing L for the gain |
| ID/W vs gm/ID | `waveVsWave(?x OS("/NM0" "gmoverid") ?y (OS("/NM0" "id") / 1e-5))` | Width from current |
| fT vs gm/ID | `waveVsWave(?x OS("/NM0" "gmoverid") ?y (OS("/NM0" "gm") / (2 * 3.1416 * OS("/NM0" "cgg"))))` | Speed and self-loading check |
| gm/ID vs VGS | `OS("/NM0" "gmoverid")` | First estimate of the gate bias |

- **Why gm/ID on the x-axis.** gm/ID does not depend on the device size; it only describes how strongly the channel is inverted. Curves against gm/ID therefore hold for any W.
- **ID/W units.** Dividing ID by the 10 µm width (1e-5 m) gives A/m, which is the same as µA/µm. The plot’s y-axis says “A”, but the unit is A/m.
- **fT.** fT = gm/(2π·Cgg) is the frequency where the transistor’s current gain falls to 1.
- **Sanity check.** gm/ID tops out at 28–31 V⁻¹ in weak inversion. That is close to the theoretical ceiling 1/(n·kT/q) for n ≈ 1.2–1.3.

## 3. Problems during characterisation and how they were solved

Six problems came up before the lookup curves plotted. The one that blocked everything was a netlist syntax error caused by a variable in the Fingers field (3.4).

### 3.1 “10e-4” in the gm calculation

**Symptom.** gm was written as 2π × 10e-4.

**Cause.** In Python, MATLAB and the Cadence calculator, “10e-4” means 10 × 10⁻⁴ = 10⁻³. Typed that way, gm would come out 10× too large.

**Fix.** Write 1e-4, or 2\*pi\*1e-4. The correct value is gm = 2π × 10⁻⁴ S ≈ 628 µS.

### 3.2 waveVsWave did not plot

**Symptom.** The waveVsWave expression returned nothing.

**Causes and fixes.**

- **OP() instead of OS().** OP() returns one number from the single DC operating point. waveVsWave needs two waveforms. OS() returns the operating-point value at every sweep step, so it produces a waveform.
- **Instance name.** gpdk180 names the transistor NM0 by default, not M0. The expression must use the name on the schematic.
- **Saving the operating points.** The DC analysis needs Save DC Operating Point ticked. Otherwise there is no swept operating-point data for OS() to read.
- **Keyword syntax.** The form is `waveVsWave(?x <x-expression> ?y <y-expression>)`. Without ?x and ?y it fails or swaps the axes.

The simulation was also failing at this point (3.4). With no simulation data, no expression can plot.

### 3.3 Wrong x-axis

**Symptom.** The first working expression plotted gm/gds against gm.

**Cause.** gm grows with the transistor’s width and current, so that curve only describes the 10 µm test device.

**Fix.** Plot against gm/ID. Spectre’s BSIM model provides it directly as the operating-point parameter gmoverid, so `OS("/NM0" "gmoverid")` is the x-axis.

### 3.4 Spectre error SFE-874: “Unexpected equals” at netlist line 9, column 11

**Symptom.** spectre.out reported a syntax error in the file “netlist” at line 9, column 11, and the simulation stopped. ADE then showed “no waveform data” errors, which were only a side effect.

**Finding the line.** Simulation → Netlist → Display shows input.scs, the top-level file. That file pulls in the circuit through `include "netlist"`. The circuit file itself was opened from the run’s netlist folder with `cat -n netlist`, which prints line numbers.

**Cause.** The transistor’s Fingers field held the design variable M. gpdk180 computes the diffusion areas and perimeters (as, ad, ps, pd) from the number of fingers. With a variable there, the PDK wrote them out as long formulas in M.

The ps and pd lines (lines 8 and 9) ended in `/ \` with the final M missing, while the as and ad lines ended correctly in `/ M \`. The backslash joins the next line, so Spectre read `… / pd` as a division by “pd”. It then met the `=` after pd, which cannot appear inside an expression.

**Fix.** Fingers = 1 and Multiplier = 1 as plain numbers, and M removed from the design variables. A single 10 µm finger is enough here, because gm/ID and gm/gds hardly depend on the width or how it is split.

**Lesson.** Keep PDK geometry fields as plain numbers or simple variables like W and L. When Spectre reports a line number in “netlist”, read the circuit file, not input.scs.

### 3.5 Short between V\_out and V\_ds

**Symptom.** The schematic check reported SCH-7003: “Short between ‘V\_out’ and ‘V\_ds’”.

**Cause.** Two different net labels sat on the same wire, the drain.

**Fix.** One label per net. The next check passed.

### 3.6 Drain current not saved

**Symptom.** The save line in input.scs listed only `NM0:gm` and `NM0:gds`.

**Cause.** ADE saves the operating-point parameters that the output expressions use. No expression used id yet.

**Fix.** The x-axis switched to the gmoverid parameter, which needs no id. Adding the ID/W expression to the Outputs then saved `NM0:id` as well.

## 4. Lookup data and the choice of L and gm/ID

L = 180 nm at gm/ID = 10 V⁻¹ was chosen. It gives gm/gds ≈ 40, so the gain lands near 40 V/V with the ideal load, and fT ≈ 24 GHz.

![Lookup curves for L = 180 nm, 360 nm, 540 nm and 1 µm](images/lookup_curves.png)

Figure 2. Lookup curves for the four lengths, plotted from the exported sweep data. The circles mark the chosen point, L = 180 nm at gm/ID = 10. The dashed lines are the gm/gds target of 30 and the 100 MHz GBW.

| L | gm/ID (V⁻¹) | gm/gds | ID/W (µA/µm) | fT (GHz) | VGS (V) |
| --- | --- | --- | --- | --- | --- |
| 180 nm | 10 | 40 | 28.3 | 24.4 | 0.677 |
| 180 nm | 15 | 46 | 10.0 | 14.1 | 0.593 |
| 180 nm | 20 | 47 | 2.2 | 5.5 | 0.508 |
| 360 nm | 10 | 94 | 14.3 | 7.4 | 0.656 |
| 360 nm | 15 | 105 | 4.9 | 4.1 | 0.568 |
| 360 nm | 20 | 104 | 1.1 | 1.8 | 0.485 |
| 540 nm | 10 | 160 | 8.9 | 3.3 | 0.652 |
| 540 nm | 15 | 184 | 2.9 | 1.8 | 0.563 |
| 540 nm | 20 | 182 | 0.7 | 0.8 | 0.480 |
| 1 µm | 10 | 265 | 5.1 | 1.1 | 0.644 |
| 1 µm | 15 | 300 | 1.6 | 0.6 | 0.551 |
| 1 µm | 20 | 289 | 0.3 | 0.25 | 0.458 |

Values interpolated from the four DC sweeps (nmos1, W = 10 µm, VDS = 0.9 V, 27 °C).

**How to read the table.** gm is fixed at 628 µS by the GBW spec, so the choice is a trade-off:

- **Longer L** gives more intrinsic gain (gm/gds) but lower fT, and a lower ID/W, so a wider device for the same current.
- **Higher gm/ID** needs less current for the same gm, but lowers ID/W and fT, so the device is wider and slower.
- **fT should stay well above the 100 MHz GBW**, ideally 10× or more. Otherwise the transistor’s own capacitance competes with the 1 pF load. L = 1 µm at gm/ID = 20 gives only 250 MHz, so that corner is out.

**Decision trail.**

1. **First choice: L = 360 nm, gm/ID = 10.** gm/gds ≈ 94 and fT ≈ 7.4 GHz. With an ideal load the gain would be about 94 V/V, three times the spec, and the corner would drop to about 1 MHz.
2. **Final choice: L = 180 nm, gm/ID = 10.** gm/gds ≈ 40 puts the gain closest to 30 V/V with about 30% margin. fT ≈ 24 GHz is about 240× the GBW, so self-loading is negligible, and it is the smallest device.
3. **Trade-off accepted.** With a PMOS current-source load of similar gds, the gain would halve to about 20 V/V, below spec. The PMOS-load version therefore needs L ≥ 360 nm; [pmos_load/](pmos_load/) confirms this, reaching 45.1 V/V with both devices at L = 360 nm.

## 5. Sizing

The hand design is W = 2.22 µm, L = 180 nm, ID = 62.8 µA, with a first estimate of VGS ≈ 0.677 V.

**Drain current.** gm/ID is the transconductance obtained per ampere of bias current. Dividing the required gm by it gives the current.

```math
I_D = \frac{g_m}{g_m/I_D} = \frac{628\ \mu\mathrm{S}}{10\ \mathrm{V^{-1}}} = 62.8\ \mu\mathrm{A}
```

**Width.** ID/W is the current each micrometre of width carries at this inversion level. Dividing the current by it gives the width.

```math
W = \frac{I_D}{I_D/W} = \frac{62.8\ \mu\mathrm{A}}{28.3\ \mu\mathrm{A}/\mu\mathrm{m}} \approx 2.22\ \mu\mathrm{m}
```

**Gate voltage.** VGS ≈ 0.677 V was read from the gm/ID vs VGS curve at gm/ID = 10. It is only a starting point: the simulated value turned out 15 mV lower (7.2).

**Power.** The bias draws 62.8 µA from 1.8 V, about 113 µW.

## 6. Amplifier testbench

The stage is the sized NMOS with an ideal current source above it and 1 pF on the drain.

![Amplifier testbench for the DC and AC analyses](images/tb_amplifier.png)

Figure 3. Amplifier testbench. The same circuit serves the DC operating point, the DC sweep of Vgs and the AC analysis; only the analysis settings change. For the AC run, V0 carries AC magnitude 1 on top of its DC value, so the drain voltage reads the gain directly. The supply net is labelled V\_ds in the Virtuoso schematic and VDD here.

| Element | Setting |
| --- | --- |
| NMOS (NM0) | gpdk180 nmos1, W = 2.2 µm, L = 180 nm, fingers 1, multiplier 1 |
| Load (I4) | analogLib idc, 62.8 µA, + at the supply, − at the drain |
| Supply (V1) | 1.8 V (net labelled V\_ds in the schematic) |
| Gate source (V0) | vsource, DC = design variable Vgs, AC magnitude 1 |
| Load capacitor (C0) | 1 pF, drain to ground |
| Output node | Drain, net1 |
| Analyses | DC operating point, DC sweep of Vgs, AC from 1 Hz to 100 GHz |

![Amplifier testbench with the final DC operating point](images/schematic_final.png)

Figure 4. The same testbench in Virtuoso, with the final DC operating point annotated: Vgs = 662.4 mV, vds = 892 mV, id = 62.8 µA, gm = 629.7 µS.

With AC magnitude 1 at the gate, the AC voltage at the drain equals the voltage gain. So `mag(VF("/net1"))` reads the gain directly, in V/V.

Useful calculator measurements on the AC result:

- DC gain: `value(mag(VF("/net1")) 1)`
- −3 dB bandwidth: `bandwidth(VF("/net1") 3 "low")`
- Unity-gain frequency: `cross(mag(VF("/net1")) 1 1 "falling")`

## 7. Problems during amplifier simulation and how they were solved

The main problem was the bias point: the hand-estimated Vgs was 15 mV too high, which pushed Vout down to 0.43 V.

### 7.1 AC response flat at −6 dB up to 100 GHz

**Symptom.** The first AC plot showed the magnitude flat at −6.2 dB and the phase flat at 44.8°, from 1 Hz to 100 GHz.

![First AC plot, flat at −6.2 dB](images/ac_flat_wrong_expression.png)

Figure 5. The first AC plot: magnitude and phase flat across 1 Hz to 100 GHz, so the expression was not Vout/Vin.

**Cause.** A CS stage driving 1 pF must roll off with frequency. A flat response means the plotted expression was not this amplifier’s output over its input.

**Fix.** Plotting `mag(VF("/net1"))`, the drain node, with AC magnitude 1 at the gate. This gave the expected single-pole response.

### 7.2 VDS = 0.43 V instead of 0.9 V

**Symptom.** With Vgs = 0.677 V, the DC operating point showed vds = 430 mV, id = 62.8 µA and gm = 605 µS. The AC run gave a gain of 22.8 V/V and a unity-gain frequency of 96.17 MHz.

![Testbench at Vgs = 0.677 V](images/schematic_wrong_bias.png)

Figure 6. The testbench at Vgs = 0.677 V: vds = 430 mV and gm = 605 µS instead of 0.9 V and 628 µS.

![AC magnitude at the wrong bias](images/ac_wrong_bias.png)

Figure 7. AC magnitude at that bias: gain 22.8 V/V and a unity-gain crossing at 96.17 MHz.

**Cause.** The ideal current source forces exactly 62.8 µA through the transistor. At Vgs = 0.677 V and VDS = 0.9 V, the NMOS wanted to carry more than that. The drain voltage was the only free variable, so it fell until channel-length modulation cut the NMOS current to 62.8 µA, at 0.43 V.

**Size of the error.** The output fell 0.47 V across the transistor’s ro. That drop times gds is the extra current the transistor wanted, and dividing it by gm gives how far Vgs was too high.

```math
\Delta I \approx \Delta V_{out}\, g_{ds} \approx 0.47\ \mathrm{V} \times 15\ \mu\mathrm{S} \approx 7\ \mu\mathrm{A}, \qquad \Delta V_{GS} \approx \frac{\Delta I}{g_m} \approx \frac{7\ \mu\mathrm{A}}{0.6\ \mathrm{mS}} \approx 12\ \mathrm{mV}
```

**Why Vout is so sensitive.** Any change in Vgs is multiplied by the stage gain on its way to the output. With a gain of about 40, every 1 mV of Vgs moves Vout by about 40 mV.

```math
\Delta V_{out} = -\,g_m R_{out}\, \Delta V_{GS} \approx -40\, \Delta V_{GS}
```

**Why Vgs was off.** 0.677 V was interpolated from curves of a 10 µm device. The 2.2 µm device behaves slightly differently, and a 15 mV difference is enough to move Vout by half a volt.

**Why gain and GBW dropped.** At 0.43 V the device sits closer to the edge of saturation (VDsat ≈ 0.2 V). Its ro fell to about 38 kΩ (22.8 V/V ÷ 605 µS), and gm/ID fell to 9.6. The lower gm gives 605 µS / (2π × 1 pF) ≈ 96.3 MHz, matching the measured 96.17 MHz.

**Fix.** A DC sweep of Vgs from 0 to 1.8 V, with a marker where Vout = 0.9 V, gave **Vgs = 662.4 mV**. A DC operating point at that value confirmed vds = 892 mV and gm = 629.7 µS. On a fine sweep (0.1 mV steps), `cross(VS("/net1") 0.9 1 "either")` returns the same value directly.

0.9 V is the target because the lookup curves were taken at VDS = 0.9 V. At any other drain voltage, gm/gds and ID/W shift.

![DC sweep of Vgs](images/dc_sweep_vgs.png)

Figure 8. DC sweep of Vgs: Vout (net1, yellow) crosses 0.9 V at Vgs = 662.4 mV. At Vgs = 0 it climbs to about 70 V (7.3).

### 7.3 Observation: Vout reaches 70 V in the Vgs sweep

In the DC sweep (Figure 8), Vout climbs to about 70 V at Vgs = 0. With the NMOS off, nothing absorbs the 62.8 µA, and an ideal current source has no voltage limit. A real PMOS load cannot pull its drain above VDD, so it would stop at 1.8 V. This is why the ideal source is only a test fixture.

## 8. Final results

Both specs are met: the gain is about 39.4 V/V (31.9 dB) against 30 V/V, and the unity-gain frequency is 99.87 MHz against 100 MHz.

| Quantity | Hand design | Simulation |
| --- | --- | --- |
| Vgs | 0.677 V (interpolated) | 0.6624 V |
| VDS | 0.9 V | 0.892 V |
| ID | 62.8 µA | 62.8 µA |
| gm | 628 µS | 629.7 µS |
| gm/ID | 10 V⁻¹ | 10.0 V⁻¹ |
| DC gain | ≈ 40 V/V | ≈ 39.4 V/V (31.9 dB) |
| Unity-gain frequency | 100 MHz | 99.87 MHz |
| −3 dB bandwidth | 100 MHz / 40 ≈ 2.5 MHz | ≈ 2.5 MHz (99.87 MHz / 39.4) |
| Bias power | 113 µW | 113 µW |

The simulated gain was read from the AC plot; `value(mag(VF("/net1")) 1)` gives the exact figure. The simulated bandwidth is derived from the measured gain and unity-gain frequency.

**Gain check.** 39.4 V/V matches the gm/gds ≈ 40 read from the lookup curve at L = 180 nm, gm/ID = 10. With an ideal load, the stage gain is exactly the transistor’s intrinsic gain.

**GBW check.** The predicted GBW from the simulated gm is:

```math
\frac{g_m}{2\pi C_L} = \frac{629.7\ \mu\mathrm{S}}{2\pi \times 1\ \mathrm{pF}} \approx 100.2\ \mathrm{MHz}
```

The measured 99.87 MHz is 0.36% lower. The gap is the transistor’s own drain capacitance, about 3.6 fF on top of the 1 pF. That is negligible, as the high fT (about 24 GHz) predicted.

![Final AC magnitude](images/ac_final_magnitude.png)

Figure 9. Final AC magnitude: gain ≈ 39.4 V/V, unity-gain crossing at 99.87 MHz.

**Phase plot.**

- **180° at low frequency.** The stage inverts: vout = −gm·Rout·vin, and the minus sign shows as 180°.
- **Falls to about 90° above a few MHz.** The output pole, formed by Rout and C\_L, adds up to 90° of lag. At the unity-gain frequency the phase is 91.4°, so the pole has used about 88.6°.
- **Falls further above about 10 GHz.** Cgd couples the input straight to the output and creates a right-half-plane zero. Unlike a normal zero, it adds lag. Its frequency is set by gm over Cgd:

```math
f_z = \frac{g_m}{2\pi C_{gd}}
```

From the plot, this zero sits on the order of 100 GHz, far beyond the GBW, so it does not affect this design.

![Final AC phase](images/ac_final_phase.png)

Figure 10. Final phase: 180° at low frequency, 91.4° at the 99.87 MHz unity-gain frequency, and a further fall above about 10 GHz from the Cgd zero.

## 9. Limitations and next steps

The design holds only with an ideal load. The PMOS-load version is in [pmos_load/](pmos_load/).

- **Ideal load.** The gain equals the NMOS’s own gm/gds. With a PMOS load of similar gds, the gain would halve to about 20 V/V, below spec. The PMOS-load version needs L ≥ 360 nm (gm/gds ≈ 94 at gm/ID = 10).
- **Bias set by hand.** Vgs was tuned in simulation to put Vout at 0.9 V. A real circuit needs a bias network, such as a current mirror or feedback, because 1 mV of Vgs moves Vout by about 40 mV.
- **GBW margin.** 99.87 MHz is 0.13% under 100 MHz. If 100 MHz is a hard minimum, raise ID by about 1% (gm scales with ID at fixed gm/ID) and re-tune Vgs.
- **Schematic tidy-up.** Label the drain net V\_out (currently net1) and the supply net VDD (currently V\_ds).
- **Next (done).** The PMOS-load version is in [pmos_load/](pmos_load/): 45.1 V/V and 99.5 MHz into 1 pF, with both devices at L = 360 nm.
