# PCB Layout Rules

After the schematic is finalized, move to layout. This file splits into **general layout** (every board) and a **precision front-end track** (extra for fA/microcurrent/high-resolution boards).

> For JLCPCB fab limits, 4-layer controlled-impedance stackups (`JLC04161H-7628` / `3313`), IPC-2221 ampacity, annular rings / thermal-via wicking prevention, reflow tombstoning & copper balance, ENIG vs HASL trade-offs, and SMT BOM/CPL parity checks, pair this with `references/jlcpcb-process-dfm.md`.

# General Layout

## Power & decoupling
- Decoupling caps **hug** the power pins; smallest HF value closest to the pin (smaller loop is better); bulk storage can sit a bit further
- Regulators: input/output caps close-in; switcher inductor/catch-diode/feedback layout below
- Size trace widths to current (ampacity + drop); avoid necking on high-current paths

## Switching power (buck/boost)
- Minimize the high-di/dt loop area (input cap—switch—diode/inductor) — this is the main EMI source
- Keep feedback traces **away from the inductor and switch node (SW/PH)** to avoid coupling noise into feedback
- SW copper large enough to carry current but not oversized (reduces radiation); no sensitive signals under the inductor
- Output cap close-in, short ground return

## Grounding & planes
- Prefer a continuous ground plane for nearby high-speed return
- For split grounds (AGND/DGND), bridge at a single point only; don't chop the plane into long returns
- Keep high-speed digital and clocks away from sensitive analog/interfaces

## Clock & high-speed
- Crystal hugs the IC, load caps close-in, ground/slotting around the crystal, away from aggressors
- USB/diff pairs length-matched, impedance per spec (e.g. USB ~90Ω diff), intra-pair matched
- High-speed lines: few vias, few split crossings

## Interfaces & protection
- ESD/TVS right at the external interface — protection before the IC
- Connectors mechanically secure (stress relief); generous pads on high-current interfaces

## Thermal & mechanical
- Heat sources (regulators/power transistors) get copper pour, thermal-via arrays to inner/bottom layers as needed
- Mounting holes, height-restricted zones, connector positions aligned to the enclosure

## Pre-fab (general)
- [ ] DRC fully passes (shorts/clearance/width), all zones refilled with no dead copper islands
- [ ] All decoupling caps land on their power pins; no 0402/0201 thermal-imbalance tombstoning risks
- [ ] Switching loop compact, feedback away from SW; high-speed/diff traces never cross plane splits
- [ ] Polarized-part orientation, connector silkscreen, and board name/rev legible with no silk on pads
- [ ] Fab limits, stackup/impedance, board-edge clearance (≥0.5mm), and BOM/CPL parity verified against `references/jlcpcb-process-dfm.md`

---

# Precision Front-End Track (fA / microcurrent / high-resolution)

Beyond general layout, a precision front-end's success lives in these — leakage, ground noise, and isolation clearance are all decided in layout. Get a showstopper wrong and there's no result.

## Guard Ring (showstopper)
- A **complete** guard ring on top + bottom, wrapping: connector center trace, op-amp -IN pin, Rf pads, Cf pads — the input node end to end
- Top/bottom guards stitched with **dense vias** (≤2mm spacing)
- **No GND/power pour and no other net may cross inside the ring**
- Ring ≥0.5mm wide, ≥0.3mm from adjacent traces
- Guard ties to the op-amp Guard pin (potential ≈VMID), extends to the connector inner-shield pad

## Input node / Rf / Cf (showstopper)
- **Slot (mill slot) under the Rf and Cf pads** to physically cut the FR4 leakage path
- Rf, Cf wholly inside the guard ring, Cf hugging Rf
- Input-node total trace **≤15mm**; use a PTFE/Teflon standoff to further cut leakage if needed

## Precision grounding & isolation (showstopper)
- AGND, DGND each on their own pour, digital current not through AGND; single soft-join (1MΩ‖1nF or 0Ω) at the isolation boundary
- PCB **cutout/creepage gap** between the isolated DC-DC primary and secondary (per isolation rating, often ≥3mm)
- Cutout under the digital isolator barrier, ground copper not overlapping on the two sides; only the isolated signals cross the boundary

## Post-solder processing (showstopper)
- After soldering, clean the input-node area with **IPA + soft brush**, blow dry with hot air
- Conformal coating **avoids** the input node/Rf/Cf area (keep it bare and dry)
- No bare-finger contact on the input area during test (gloves/insulated tweezers)

## Precision important items
- Symmetric op-amp supply decoupling (V+/V- each 0.1µF close-in + bulk)
- TIA OUT → ADC AIN trace ≤30mm (avoid large trace capacitance slowing the response)
- Reference/VMID well decoupled; VMID routed in a Y to each point, lengths as equal as possible
- ADC AVDD/DVDD each decoupled, DVDD via bead; differential AIN traces length-matched and symmetric

## Pre-fab (precision additions)
- [ ] Guard ring top+bottom continuous, no breaks, no foreign nets inside, sufficient via density
- [ ] Slots under Rf/Cf pads in place
- [ ] AGND/DGND single soft-join, digital current not crossing analog ground
- [ ] Isolation gap meets creepage
- [ ] Input node ≤15mm, OUT→AIN ≤30mm
