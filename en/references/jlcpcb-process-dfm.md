# JLCPCB Process, Controlled-Impedance Stackup & DFM / PCBA Reference

This reference translates schematics and PCB layouts into **JLCPCB's real fabrication and assembly capabilities**. Read it when reviewing PCB layout/routing, choosing a 4-layer impedance stackup, triaging DRC warnings, or preparing Gerber / BOM / CPL release packages.

> Process limits and fees evolve over time. Before ordering controlled-impedance traces, specialty stackups, or PCBA extended parts, **verify final numbers against JLCPCB's live capabilities page and impedance calculator** (Discipline 1: evidence-driven).

## Table of Contents

1. [PCB Fabrication Capabilities & DFM Tiers](#1-pcb-fabrication-capabilities--dfm-tiers)
2. [Standard 4-Layer Controlled-Impedance Stackups (7628 vs 3313)](#2-standard-4-layer-controlled-impedance-stackups-7628-vs-3313)
3. [Ampacity, Annular Ring & Thermal Via Guidelines](#3-ampacity-annular-ring--thermal-via-guidelines)
4. [Common DFM & Reflow Defects Missed by Electrical DRC](#4-common-dfm--reflow-defects-missed-by-electrical-drc)
5. [Surface Finish & Precision Analog Trade-Offs](#5-surface-finish--precision-analog-trade-offs)
6. [JLCPCB SMT / PCBA & 3-Step Upload Parity Workflow](#6-jlcpcb-smt--pcba--3-step-upload-parity-workflow)
7. [Pre-Fab DFM Quick Checklist](#7-pre-fab-dfm-quick-checklist)

---

## 1. PCB Fabrication Capabilities & DFM Tiers

Classify board geometry into **Standard (no surcharge) / Advanced (tighter tolerance / surcharge) / Challenging (beyond standard process or yield risk)** so engineers know which DRC findings are true blockers vs. margin warnings:

### 1.1 Trace, Clearance, Drill & Outline Limits

| Parameter | 1–2 Layer Standard | 4+ Layer Standard | Recommended Margin (Why) |
|---|---|---|---|
| Min trace width / spacing | `0.127 mm` (5 mil) | `0.09 mm` (3.5 mil); `0.10 mm` (4 mil) for comfortable yield | `≥ 0.15–0.20 mm` (6–8 mil) for general signals to avoid over-etch opens/shorts |
| Min PTH via drill | `0.20 mm` | `0.15 mm` (`0.20 mm` safer) | `Ø0.30 / 0.60 mm` general; `Ø0.20 / 0.45 mm` in dense breakout areas |
| Min via pad diameter | `0.45 mm` | `0.25–0.35 mm` (drill-dependent) | Pad ≥ drill + `0.25 mm` to absorb mechanical drill wander |
| Min annular ring | `0.125 mm` | `0.100 mm` (limit) / `0.125 mm` (safe) | `(pad_dia - drill_dia) / 2`; undersized rings risk breakout opens |
| Min NPTH drill | `0.50 mm` | `0.50 mm` | Leave mechanical clearance around mounting holes |
| Min milled slot width | **`1.0 mm`** (NPTH) / **`0.50 mm`** (PTH) | Same | Use **`1.0–1.5 mm`** on outline/mechanical layer (marked NPTH) for precision guard slots — below `1.0 mm` hits router-bit limits |
| Min solder mask bridge (dam) | Green **`≥ 0.10 mm`** (1 oz); black/white/matte **`≥ 0.13 mm`** | Same | Keep `0.5 mm`-pitch QFN pads ~`0.25–0.28 mm` wide so inter-pin dams survive development without bridging |
| Copper-to-board-edge clearance | `≥ 0.30 mm` (`≥ 0.40 mm` on V-cut edges) | Same | **`≥ 0.50 mm` recommended** to avoid exposed copper or burrs after routing/depaneling |
| Silkscreen height / line width | `≥ 0.80 mm` / `0.15 mm` | Same | Smaller text blurs after baking; never print silk over exposed SMD pads |
| Thickness & pricing tier | `0.4–2.4 mm` (1.6 mm std); `≤ 100×100 mm` promo tier | `0.6–2.4 mm` (1.6 mm std); `≤ 100×100 mm` promo tier | Larger boards fab cleanly, but flag the `100×100 mm` threshold in cost estimates |

### 1.2 DFM Tier Classification

- **Standard**: Trace/space `≥ 0.127 mm` (4L `≥ 0.10 mm` with margin), via drill `≥ 0.20 mm`, annular ring `≥ 0.125 mm`, edge clearance `≥ 0.30 mm`, no blind/buried vias or unplugged via-in-pad. Best yield, fastest turnaround, zero process surcharge.
- **Advanced**: Uses `0.09–0.12 mm` traces, `< 0.20 mm` drills (e.g. `0.15 mm`), `0.10–0.125 mm` annular rings, or 6+ layers. Manufacturable, but call out surcharges and tighter yield margin.
- **Challenging**: Violates the limits above, places unplugged vias inside SMD pads, or loses solder-mask slivers between fine-pitch pins. Flag as **🔴 must-fix** or confirm a specialty fab order explicitly.

---

## 2. Standard 4-Layer Controlled-Impedance Stackups (7628 vs 3313)

The canonical 1.6 mm 4-layer stackup is **`L1 Top (Signal) — L2 Inner1 (Solid GND) — L3 Inner2 (Power/GND) — L4 Bottom (Signal)`** (1 oz / `0.035 mm` outer copper, 0.5 oz / `0.0152 mm` inner copper). The key difference between JLCPCB's two standard 1.6 mm impedance stackups is the **outer prepreg dielectric thickness**:

| Parameter | `JLC04161H-7628` (Default) | `JLC04161H-3313` (Dense / Fine-Pitch Preferred) | Physical Reason |
|---|---|---|---|
| Outer prepreg (L1↔L2, L3↔L4) | `1 × 7628 PP`: **`0.2104 mm`** (≈8.28 mil), $\varepsilon_r \approx 4.4$ | `1 × 3313 PP`: **`0.0994 mm`** (≈3.91 mil), $\varepsilon_r \approx 4.1$ | Thinner dielectric $h$ yields narrower impedance-matched traces and tighter plane coupling (lower crosstalk) |
| Inner core (L2↔L3) | `1.065 mm` FR-4, $\varepsilon_r \approx 4.6$ | `1.265 mm` FR-4, $\varepsilon_r \approx 4.6$ | Large L2–L3 spacing means high-speed lines on L1/L4 should reference their immediately adjacent plane |
| Soldermask parameters | $\varepsilon_{r,\text{mask}} \approx 3.8$, `0.015 mm` over copper, `0.030 mm` over laminate | Same | Soldermask raises effective $\varepsilon_{\text{eff}}$ and lowers microstrip $Z_0$ by ~2–4 Ω vs bare copper |
| **50 Ω single-ended ballpark** (outer ref L2) | Wider (~`0.28–0.33 mm` / 11–13 mil) | Narrower (~`0.13–0.16 mm` / 5–6 mil) | Choose **3313** for dense QFN/BGA/RF breakouts so 50 Ω traces enter pads cleanly |
| **90 Ω USB 2.0 diff ballpark** (outer ref L2) | Wider (~`W≈0.28–0.30 mm, S≈0.15 mm`) | Compact (~`W≈0.18–0.20 mm, S≈0.15 mm`) | Enable impedance control at order time and lock the stackup code in order notes so fab does not substitute a different PP |

> **Critical notes**:
> 1. Ballpark numbers above are for sanity checks only; compute final `W / S` in **JLCPCB's official Impedance Calculator** for the exact stackup code, copper weight, and reference layer, and record it in the design doc.
> 2. **Same-layer 3W pour clearance for microstrips**: Standard microstrip models assume no adjacent coplanar copper. Keep controlled-impedance traces (90 Ω / 50 Ω) at least **`≥ 3W` (~`0.45–0.50 mm`)** from same-layer pours or traces, or switch to a **Coplanar Waveguide (CPW)** model in the calculator if tightly guarded on the same layer.
> 3. **When controlled impedance is required**: traces longer than $\lambda / 10$ (or $L > \frac{t_r \cdot v_p}{6}$ where $v_p \approx 150\text{ mm/ns}$ in FR-4), plus USB 2.0 (90 Ω diff), USB 3.0 (85 Ω diff), Ethernet / HDMI / LVDS (100 Ω diff), and RF / 2.4 GHz feeds (50 Ω single-ended).
> 4. **Return-path continuity**: never route high-speed or differential pairs across a split in L2 GND. When changing layers between different reference nets (e.g., GND to VCC), place a `100 nF` stitching capacitor adjacent to the signal via; when staying on GND reference, place a nearby GND stitching via.

---

## 3. Ampacity, Annular Ring & Thermal Via Guidelines

### 3.1 Trace Width vs. Current (IPC-2221 External 1 oz / 35 µm, ΔT = 10°C)

| Current Range | Typical Nets | Min External 1 oz Width | Engineering Notes |
|---|---|---|---|
| `< 100 mA` | Logic signals, ADC inputs, op-amp feedback | `0.15–0.20 mm` | **Review trap**: verify net function from the schematic first — a resistor-divider or Kelvin sense net named `BAT_SNS` carries µA, not amps |
| `100 mA – 1 A` | Logic rails, small LDO outputs, LED drivers | `0.30–0.50 mm` | Do not leave power rails in the `Default` thin-trace netclass |
| `1 A – 3 A` | Main digital rails, medium-power bucks | `0.50–1.50 mm` (`1.0 mm` ≈ `2.4 A`) | Prefer polygons/pours or dual layers; watch for neck-downs at pad entries |
| `3 A – 5 A` | USB-PD `VBUS`, battery charge/discharge, power bridges | `2.0–3.5 mm` (or copper pour) | **Internal 0.5 oz layers carry ~30%–40% of external 1 oz current** — widen generously or parallel across layers |
| `> 5 A` | Motor phases, high-current battery buses | Wide pours + via arrays + 2 oz copper / solder-mask openings | Check connector pin ratings and thermal dissipation area |

### 3.2 Via Ampacity & Paralleling

- Single plated through-via (25 µm wall plating, 10°C rise): `Ø0.30 mm` drill carries ~**`0.8–1.0 A`**; `Ø0.20 mm` carries ~**`0.5–0.6 A`**.
- **Power layer transitions**: at least **2×** `Ø0.30/0.60 mm` vias for medium power rails (redundancy + lower inductance); **≥ 4–8×** `Ø0.35/0.70 mm` via arrays for 3–5 A paths.

### 3.3 QFN / DFN / Power Exposed Thermal Pads

- **Via density**: rule of thumb is ~1 via per `1–2 mm²` (`Ø0.25–0.30 mm` drill) tied straight to inner/bottom copper planes.
- **Preventing solder wicking**: open vias inside an exposed pad pull molten solder out the backside, causing voids or tilted QFNs. On 4+ layer JLCPCB boards use **via-in-pad epoxy fill + cap plating (POFV)**, or **backside tenting + segmented paste aperture (50%–70% coverage)** to control paste volume.

---

## 4. Common DFM & Reflow Defects Missed by Electrical DRC

1. **Tombstoning on 0402 / 0201 passives**: One pad solid-connected to a massive GND/power pour while the other meets a `0.15 mm` signal trace creates thermal imbalance during reflow, lifting one end. Fix with **thermal-relief spokes** or a short thin neck on the pour side.
2. **Layer copper imbalance causing board warp**: Heavily asymmetric copper between L1↔L4 or L2↔L3 causes bowing during reflow, breaking QFN/BGA coplanarity on boards >100 mm. Balance copper across paired layers (while respecting precision guard/isolation keepouts).
3. **Stale zone fills**: Moving parts or tracks without re-pouring leaves dead islands, broken grounds, or unintended shorts in exported Gerbers. Always refill all zones, remove dead copper, and re-run DRC right before export.
4. **Unplugged via-in-pad**: Vias placed inside normal SMD pads without POFV wick solder away. Keep vias outside pads with a short dog-bone, or specify POFV explicitly at order time.
5. **Silkscreen on pads & missing markings**: Factories clip silk over pads, leaving unreadable designators. Keep polarity markers (diode cathode, cap `+`, IC pin-1 dot, connector pin 1) visible *after* assembly, and stamp board name + revision on the silk layer.
6. **Capacitor voltage derating**: Derate electrolytics to ≤ 80% of rated voltage; derate Class-II MLCCs (X5R/X7R) to **≥ 1.5–2× rail voltage** because DC bias sharply collapses effective capacitance.
7. **MLCC flex-crack clearance on large boards**: On boards > 100 mm, depaneling, enclosure screws, or connector insertion flex the PCB edge and crack brittle ceramic capacitors (causing leakage or dead shorts). Keep 0402/0603/0805 MLCCs **`≥ 3.0 mm`** from board edges and **`≥ 5.0 mm`** from mounting holes/high-stress connectors, oriented perpendicular to expected bend axes.

---

## 5. Surface Finish & Precision Analog Trade-Offs

| Option | Characteristics | When to Choose & Precision Notes |
|---|---|---|
| **HASL / Lead-Free HASL** | Lowest cost, slightly domed pad surface | Fine for coarse-pitch 2-layer / THT boards; poor coplanarity on ≤0.5 mm QFN, BGA, or large castellated modules |
| **ENIG (Immersion Gold)** | Very flat pads, oxidation-resistant | **Strongly preferred for precision AFE / fine-pitch QFN / wireless modules**: ensures flat coplanar soldering and prevents high-Z pad oxidation drift |
| **Soldermask color** | Green offers a **`0.10 mm`** min solder-mask dam (1 oz); black/white/matte need **`≥ 0.13 mm`** | Prefer **green** for 0.4–0.5 mm pitch ICs; black/white masks wash out inter-pin dams earlier and bridge more easily |
| **Conformal coating & cleaning** | Protects ordinary boards in humid environments | **Never coat fA/pA high-impedance nodes** — flux residue or coating introduces pA leakage. Keep bare, wash with **anhydrous IPA + soft brush**, and bake/blow dry |

---

## 6. JLCPCB SMT / PCBA & 3-Step Upload Parity Workflow

### 6.1 Economic vs. Standard Assembly & Part Library

| Feature | Economic SMT | Standard SMT | Cost & Reliability Tips |
|---|---|---|---|
| Assembly sides | Top only | Top + Bottom | Keep all SMD on Top for prototypes to avoid double-sided setup charges |
| Component types | SMD only | SMD + THT | Leave specialty high-Z resistors, shields, and coax/triax connectors DNP for hand solder |
| Min package / pitch | `0201`; `≥ 0.5 mm` pitch | `01005`; `≥ 0.4 mm` pitch | Prefer `0603`/`0805` for lab rework; `0402` where space is tight |
| **Basic vs. Extended** | Basic = $0 feeder fee; Extended ≈ $3 per unique part | Same | Standardize passives/common ICs on **Basic parts** and lock every row with an **LCSC Part # (`Cxxxxx`)** |

### 6.2 3-Step BOM / CPL Parity Check (Avoids Silent Rejection)

JLCPCB's PCBA upload rejects CPL files containing designators absent from the BOM (mounting holes, fiducials, test points, shields, DNP parts), and KiCad/Altium footprints often differ in zero-degree orientation:

1. **Lock the authoritative BOM first**: Columns `Comment`, `Designator`, `Footprint`, `LCSC Part #` (exact header spelling), DNP and hand-soldered rows removed, grouped refs clean.
2. **Filter and verify CPL (units, origin & edge rails)**:
   - Confirm coordinates are in **`mm`** (note `kicad-cli pcb export pos` defaults to inches unless `--units mm` is passed) and **align CPL origin with the Gerber drill/auxiliary origin** so parts do not float off-board in preview;
   - Intersect CPL designators with BOM designators, and review every dropped orphan to confirm it is truly a mechanical/DNP item rather than a missing component;
   - If SMD parts sit **`< 3 mm`** from the board edge, enable/add **`5 mm` edge rails with fiducial marks** so conveyor clamps do not knock components off.
3. **Check Pin-1, rotation offsets & polarity traps**:
   - Typical KiCad → JLCPCB offsets are `+180°` for SOT-23 / SOT-223 / SMA–SMC diodes and `+90°` or `+270°` for SOIC / QFN (JLCEDA native LCSC library footprints are usually pre-aligned, but **always visually verify every IC, diode, and polarized cap in JLCPCB's 3D PCBA preview**).
   - **High-risk polarity reminder**: **Tantalum cap stripe marks positive (`+`)**, whereas **aluminum electrolytic dark half-circle/chamfer marks negative (`-`)**, and diode band marks cathode (`K`).
4. **Mixed-assembly stencil protection & consigned-parts accounting**:
   - **Keep paste off hand-soldered high-Z pads**: Ensure JLCPCB omits solder paste on unpopulated hand-solder precision pads (e.g., `ADA4530`, `10 GΩ`) so reflow does not leave domed solder balls and flux residue on high-Z nodes;
   - **Itemize consigned / lab-sourced parts separately**: JLCPCB quotes omit user-supplied parts; list PCB fab + stencil + SMT/extended fees + consigned-part subtotal separately so unit cost is never understated.

---

## 7. Pre-Fab DFM Quick Checklist

- [ ] **Process tier verified**: Trace/space, drill, and annular ring fit the target tier (prefer `≥ 0.15 mm` traces, `Ø0.30/0.60 mm` vias, `≥ 0.125 mm` annular ring)
- [ ] **Stackup & impedance locked**: 4-layer board specifies `JLC04161H-7628` or `JLC04161H-3313`, diff/RF widths confirmed in JLCPCB's calculator with `≥ 3W` same-layer pour clearance (or CPW recalculation), stackup noted on order
- [ ] **Edge & mechanical clearance**: Copper `≥ 0.50 mm` from board edge (`≥ 0.30 mm` hard min); MLCCs `≥ 3 mm` from edges / `≥ 5 mm` from mounting holes; NPTH guard slots `≥ 1.0 mm` wide
- [ ] **Reflow hazards cleared**: No 0402/0201 tombstoning asymmetry; QFN thermal vias tented or POFV; layer copper balanced
- [ ] **Zone fill & DRC closed**: All zones refilled, dead copper removed, native DRC clean (any waived INFO items documented)
- [ ] **Silkscreen & markings**: Board name, revision, polarity dots/bars, and connector pinouts legible (`≥ 0.8 mm` height), no silk on pads
- [ ] **Fab package parity**: Gerbers (copper, mask, paste, silk, outline + merged drill), BOM (`Cxxxxx`, DNP/hand-solder excluded), and CPL (`mm`, origin aligned with Gerber, 1:1 with BOM) match; `5 mm` rails + fiducials added if SMDs `< 3 mm` from edge; 3D PCBA preview checked for pin-1 and polarity (tantalum `+` vs electrolytic `-`)
