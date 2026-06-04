# Design Decision Framework (General)

The recurring judgment calls in hardware design. Each gives "how to think" and a principle, not a fixed answer — change the constraints and the judgment changes, so the principle is the point. **Precision-AFE-specific decisions (mid-point virtual ground, guarding, precision references, analog isolation) live in `precision-afe-deep-dive.md`.**

## 1. Power topology selection
First sort into three classes, then pick by need:
- **LDO**: low noise, simple periphery, small dropout; downside is dropout × current all becomes heat — bad for large drop/current. **Prefer LDO for analog supplies and noise-sensitive rails.**
- **Switcher (buck/boost)**: high efficiency, handles large drop/current; downside is switching ripple/EMI. **Use for high current, large drop, digital supplies.**
- **Isolated DC-DC module**: when you need primary-secondary galvanic isolation; usually unregulated, so often followed by an LDO for regulation + filtering.

**LDO dropout principle (general):** input must exceed output by dropout + margin to regulate. An unregulated source (isolated module/battery) sags under load, so the **lowest instantaneous value** of the intermediate rail must still suffice. Mnemonic: **feeding the LDO "a hair" above the target is most efficient; way above is using the LDO as a resistive heater.** For multi-stage (switcher pre-regulation + LDO post-regulation), balance efficiency and noise.

**Computing margin:** sum the total load current on the rail, compare to the regulator rating, leave 1.5–2× headroom; mind peak currents (MCU WiFi, motors).

## 2. Grounding strategy
- **Single ground** vs. **split (AGND/DGND)**: split only when digital switching current would corrupt the analog measurement; splitting blindly instead creates ground loops.
- If split, **join at a single point only** (0Ω/ferrite/bridge at a plane gap) so digital return doesn't pass through analog ground.
- For high-speed digital, prefer a **continuous ground plane** for nearby return; don't chop the plane just to split.
- Keep the return path of analog-sensitive signals short and controlled.

## 3. Part selection
- Start from the **datasheet key parameters** matching the need (accuracy/speed/voltage/current/tempco/noise); don't go by brand name alone.
- Weigh **footprint, availability, cost**: for domestic prototyping prefer in-stock parts (JLCPCB basic/extended library); obscure imports stall procurement.
- **Margin principle**: derate voltage, current, power; confirm orientation of polarized parts (electrolytics/diodes/tantalums).
- Use one P/N for multiple of the same (BOM consolidation, consistent lots).

## 4. Protection design
Size to the **operating environment**, not "more is better":
- **Input power**: reverse-polarity (Schottky/PMOS), overvoltage (TVS), overcurrent (fuse/PTC). Industrial/automotive need the full set; desktop-USB can be minimal.
- **External interfaces/connectors**: ESD diodes right at the port, especially USB and external IO.
- **Hot-plug/large-cap loads**: inrush limiting (NTC/soft-start).
- Leave DNP pads for "might-need, not-yet-fitted" protection parts to avoid respins.

## 5. Interfaces & levels
- Across voltage domains (5V↔3.3V↔1.8V) confirm level compatibility; add level shifting if not; never feed a high-voltage signal into a low-voltage pin.
- Don't miss pins needing pull-up/down (I2C, chip-select, mode, reset, interrupt); pull to the right level with the right value.
- For high-speed/long interfaces (USB, Ethernet, fast SPI) mind impedance matching, length matching, termination.
- For interfaces needing isolation (cross-ground, cross-high-voltage, common-mode rejection) use a digital isolator — see the deep-dive.

## 6. Clock & reset strategy
- Internal RC vs. external crystal: use a crystal when accuracy matters (ADC sampling, comms baud rate); otherwise save the part with internal.
- Crystal load caps computed from the crystal's CL (`CL = (C1·C2)/(C1+C2) + Cstray`).
- Reset: is power-on reset enough (look at supply rise time), or do you need a dedicated reset IC / watchdog.
- Auto-download/flash circuit (e.g. MCU's DTR/RTS→reset/boot) — needed or not.

---
**Power/reference/isolation/interface decisions for precision front-ends** → see `precision-afe-deep-dive.md`, which has dedicated principles for low-noise supplies, generating a negative rail by reversing an isolated module, mid-point virtual ground, precision reference + buffer, and true digital/analog isolation.
