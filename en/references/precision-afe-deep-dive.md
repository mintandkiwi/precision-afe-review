# Deep-Dive: Precision Analog Front-Ends (AFE)

Beyond the general checklist/decisions, microcurrent (fA/pA/nA), high-impedance, high-resolution acquisition boards have a set of checks **ordinary boards don't touch but which yield no result if done wrong**. Read this file when you see signals like TIA/transimpedance, virtual ground, mid-point biasing, guarding, precision references, analog isolation, nV noise budgets.

## Contents
- [1. Module-based vs. integrated custom board](#1)
- [2. Low-noise power (isolated reversal / LDO noise reduction / ferrite bead)](#2)
- [3. Mid-point virtual ground VMID (showstopper)](#3)
- [4. Precision reference and VMID: sourcing and buffer](#4)
- [5. Guard ring and the three connector layers (showstopper)](#5)
- [6. True digital/analog isolation](#6)
- [7. Feedback resistor Rf and range/bandwidth](#7)
- [8. Precision review checks (showstopper error list)](#8)

<a id="1"></a>
## 1. Module-based vs. integrated custom board
Module boards (off-the-shelf TIA module + ADC module wired together) suit fast validation; an integrated custom board is what gets you accuracy — the buffer stage a module adds for generality (a fast op-amp follower) injects Vos/tempco into the measurement chain, and inter-module long traces add parasitics. **Use modules to prove out the full chain during validation; on the production board strip every non-essential buffer and let the precision parts drive directly.**

<a id="2"></a>
## 2. Low-noise power
Supply ripple on a precision front-end directly modulates op-amp Vos into the measurement, so:
- **Generate the negative rail by reversing an isolated DC-DC**: standard isolated modules output positive — there's no "-9V P/N." Reversal relies on the floating output — **Method 1 (keeps isolation)**: tie the module's "output positive" terminal as system ground (to AGND); the original "output ground" terminal becomes the negative output, secondary still floating and isolated. **Method 2 (input ground tied to output positive) breaks isolation and raises noise — forbidden.** (Verify: Mornsun FAQ "for fixed-voltage products the output polarity is only relative, set by wiring.")
- **An isolated module / switcher must be followed by a low-noise LDO** — don't feed a module directly into the op-amp (switching ripple modulates Vos).
- **The low-noise LDO's noise-reduction pin (BYP/NR) cap is the showstopper for the noise spec** (e.g. LT1763/LT1964 BYP 0.01µF), tied to its own OUT — never omit it.
- **Isolate the ADC's AVDD/DVDD with a ferrite bead**: take DVDD from the analog supply through a bead, to keep internal digital noise from coupling back into the analog supply. Choose a **true bead** (rated as "impedance@frequency" like 1000Ω@100MHz), not one rated in µH. Naming trap: "1R0" in a bead means 1.0A rated, in an inductor means 1.0µH — tell them apart by what the spec table lists.
- **Intermediate-rail dropout**: see general decisions §1; in precision cases the negative chain is often 12V→isolated ±9V→LDO ±5V, a 4V drop that regulates cleanly without burning.

<a id="3"></a>
## 3. Mid-point virtual ground VMID (showstopper)
**A ΣΔ ADC's (e.g. AD719x) input pins cannot take a system-negative voltage** (datasheet-hard: buffered mode only AGND+250mV~AVDD-250mV; unbuffered only to -50mV). "Bipolar mode" ≠ "the pin can take negative" — they cooperate, they're not substitutes.

To measure bipolar current, lift the TIA's virtual ground from 0V to a **mid-point VMID (e.g. 2.5V)**: TIA output = VMID − Iin×Rf, swinging within VMID±swing, always inside the ADC's legal range; sign is recovered by the ADC's differential (AIN − reference). Pick the mid-point inside the op-amp's best Vos/CMRR region (away from the rails).

**This is the showstopper for bipolar precision measurement. In review, if you see the op-amp +IN tied straight to ground and the ADC reference pin to ground, that's usually this layer being missed → can't measure negative, or it clips.**

<a id="4"></a>
## 4. Precision reference and VMID: sourcing and buffer
Key clarification (easy to get wrong): **in the differential reading, VMID cancels because "VMID feeds both input terminals of the signal channel" (TIA virtual ground + the ADC's AIN reference), not because VMID and the reference share a source.** `(AIN1−AIN2)=(VMID−Iin·Rf)−VMID=−Iin·Rf`, VMID drops straight out.

- **The reference (VREF)** must be a precision part (e.g. ADR4525, 2ppm/°C) — it sets full-scale and enters the current conversion directly; **don't substitute a supply voltage.**
- **VMID source**: the same reference through a buffer, or a second independent reference.
- **Buffer's role**: isolate VMID from VREF, absorb the ADC reference/input's switched-cap sampling spikes, and give VMID a low-impedance quiet drive.
- **Buffer selection**: Vos cancels in the differential so it isn't critical; **what matters is low noise + supply compatibility + capacitive-load stability**. Zero-drift op-amps (ADA4528/OPA188 etc.) are low-noise. Mind the supply floor — some precision op-amps floor at 4.5V, leaving too little margin on a single 5V; switch to ±5V or pick a 2.2–5.5V zero-drift part (e.g. ADA4528).
- Don't hang a large ceramic cap straight on the VMID output (zero-drift op-amps oscillate); 0.1µF close-in; for bulk, series 10Ω first.

<a id="5"></a>
## 5. Guard ring and the three connector layers (showstopper)
**Guard is the lifeline of fA measurement**: the op-amp's guard buffer output follows the virtual-ground potential (=VMID), driving a ring that wraps the high-impedance input node at equal potential so leakage has nowhere to flow. **The Guard pin must never tie to ground** — grounding it shorts the guard buffer, clamps the ring to 0V, and the potential difference between the virtual ground and its surroundings drives leakage straight into the input, ruining the measurement. Always check this.

Three-layer connector mapping:
- **Center conductor = signal** → op-amp -IN (virtual ground)
- **Inner shield = Guard** → op-amp Guard pin + PCB guard ring
- **Outer shield = system ground (AGND)** → electrostatic shield (tie to **analog AGND**, not digital GND)

| Option | Assessment |
|---|---|
| True triaxial (Triax/TRB) | All three layers, best. Pick a **PCB-mount type** (e.g. HL-TRB-KHD) to skip panel mounting; impedance (e.g. 78Ω) is irrelevant at DC~kHz |
| Insulated BNC + metal enclosure | Compromise: shell to Guard, insulated flange to chassis ground — three layers equivalent, cheap and available |
| Plain BNC | Outer shield is either-or (to Guard loses ground shield / to ground loses Guard), can't win both |
| Banana jack | ❌ single conductor, no Guard no shield, not viable for fA |

<a id="6"></a>
## 6. True digital/analog isolation
When digital-side (MCU/USB/switcher) noise would corrupt the measurement, do true isolation:
- **Power isolation**: an isolated DC-DC supplies the analog side, primary/secondary grounds separate.
- **Signal isolation**: SPI/I2C crosses via a digital isolator (ADuM140x etc.); each side has its own supply (primary digital 3V3, secondary analog 5V), with automatic level translation.
- **A straddling part must sit entirely on one side**: an ADC has both AVDD and DVDD — in the isolated architecture, **DVDD ties to the analog-side supply, DGND to the analog ground**, the whole part on the isolated analog side, SPI leaving through the isolator. **If DVDD ties to the digital 3V3, the isolation is bridged and broken** — a high-frequency review error.
- The two isolated grounds may be soft-joined with 1MΩ‖1nF to bleed common mode (prevent a floating ground accumulating static), but for an extremely sensitive measurement ground weigh whether it injects digital noise — leave the pads as an option first.

<a id="7"></a>
## 7. Feedback resistor Rf and range/bandwidth
- Rf sets range: `I_fullscale ≈ VMID swing / Rf`. 10GΩ→±~225pA; 1GΩ→±~2.25nA. Changing Rf doesn't affect wiring (compatible footprint), only the firmware scale and range label, **so an undecided Rf value shouldn't block the schematic** — measure the true value with a high-resistance meter after fab and write it into firmware.
- Cf sets bandwidth: `τ=Rf×Cf`. 10G×10pF=0.1s (slow, acceptable for an electrometer). Pick NPO/C0G for Cf (low absorption, low drift).
- The real bottleneck of a high-impedance TIA is **PCB leakage** (Guard + slotting + low-leakage material + post-solder cleaning), far more than op-amp selection.

<a id="8"></a>
## 8. Precision review checks (showstopper error list)
After the general checklist, a precision board additionally checks these — each is "no result if wrong":
- [ ] 🔴 Op-amp Guard pin to an independent GUARD net, **not to AGND**
- [ ] 🔴 Connector outer shield to **AGND** (not digital GND); inner→Guard; center→-IN
- [ ] 🔴 TIA +IN to **VMID** (not ground); ADC reference (AIN-/AINCOM) also to VMID
- [ ] 🔴 VMID **feeds both** TIA +IN and the ADC AIN reference (the key to differential cancellation)
- [ ] 🔴 ADC entirely on the analog side: DVDD to analog supply (via bead), DGND to AGND, **not to digital 3V3**
- [ ] 🔴 SPI crosses via the digital isolator, isolation not bridged by any part
- [ ] 🔴 TIA OUT actually reaches the ADC AIN (trace the path, don't just see it tied to feedback)
- [ ] ⚠️ AIN polarity: `AIN1=OUT, AIN2=VMID` (`AIN1-AIN2=-Iin·Rf`); if reversed, invert in firmware or swap
- [ ] ⚠️ Precision reference VIN via bead, well decoupled; reference count matches BOM
- [ ] ⚠️ Low-noise LDO's BYP/NR cap fitted and tied to OUT
