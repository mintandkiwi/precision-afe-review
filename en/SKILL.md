---
name: precision-afe-review
description: General methodology for schematic / circuit netlist review and hardware design decisions. Reads EDA netlists (JLCEDA / Protel .net, etc.) to verify pin-level connections net by net and catch design errors, guides power / grounding / interface / protection / clock-reset decisions, verifies key parameters against datasheets, and produces standard design documents (wiring diagrams, signal-chain specs, system block diagrams, PCB layout checklists). **Use this skill whenever the user is reviewing a schematic, checking a netlist, designing hardware circuits, or making PCB design decisions** — applies when given a .net/schematic to audit, when weighing power topology / grounding strategy / part selection / protection, or when producing a review report or design doc. Includes a dedicated deep-dive track for precision analog front-ends (TIA microcurrent, ΣΔ ADC acquisition, sensor signal chains, precision references, guarding, analog isolation). Even if the user only says "take a look at this circuit" / "review my schematic" / "is there anything wrong with this board" without specifics, use this skill proactively.
---

# Schematic Review & Hardware Design

## What this skill is

It captures the engineering discipline that *should* go into reviewing a board's schematic and making hardware design decisions: auditing connections net by net, guiding design decisions, verifying key parameters against datasheets, and producing standard design documents. The goal is that every review follows the same defensible method, instead of eyeballing it once.

Works for any schematic / PCB: MCU boards, power boards, interface boards, sensor front-ends, etc. **Precision analog front-ends (microcurrent TIA, high-resolution ΣΔ ADC, guarding, analog isolation) have an extra deep-dive track** — see `references/precision-afe-deep-dive.md`.

## Three disciplines that run through everything (most important)

These matter more than any specific checklist. Internalize them first:

1. **Evidence-driven, never from memory.** Pin definitions, supply ranges, register addresses, special module wiring, part capacitive-load capability — any fact that gets soldered onto the board must trace to the datasheet text or vendor FAQ. **Better to admit "I need to check" than to give a pin number from memory.** Cite the source (page/table/link) after checking.

2. **Verify net by net, not from the rendered drawing.** The authoritative source for review is the **netlist (.net)**, not the PDF render — PDF-to-text loses connections and tempts you to invent one that isn't there. Lay out every net's members and check each against "where should this pin go." Method in `references/netlist-parsing.md`.

3. **Explain the why, not a pile of MUSTs.** State the physical reason behind every conclusion. The user is an engineer; understanding the reason lets them judge variant scenarios themselves, and lets them trust your conclusion.

## Four capabilities + which reference to read

### ① Netlist review
When the user gives a `.net` to audit: parse it per `references/netlist-parsing.md`, then check module by module (power / ground / interface / clock-reset / protection / comms / cleanup) against `references/review-checklist.md`. **For precision analog front-ends, additionally run the precision-specific checks in the deep-dive file.** Produce a tiered report: 🔴 must-fix (no result if wrong) / ⚠️ suggested / ✅ verified, each stating the physical consequence.

### ② Design decision guidance
When the user is choosing (how to supply power, how to split grounds, whether to add protection, how to pick parts): read the principles in `references/design-decision-framework.md`. **Precision-specific decisions (level-shifting to a mid-point virtual ground, guarding, precision references, analog isolation) live in the deep-dive file.**

### ③ Datasheet verification
Runs through ① and ②. Read the user's provided datasheet PDF first; otherwise WebSearch/WebFetch the vendor's original. See discipline 1.

### ④ Design document output
When the user wants a wiring diagram / signal-chain spec / system block diagram / PCB checklist: generate with the unified styling in `assets/doc-templates/` so the whole document set stays visually consistent. For PCB layout, read `references/pcb-layout-rules.md`.

## When to pull in the "precision AFE deep-dive"

These signals mean you should additionally read `references/precision-afe-deep-dive.md`:
- fA/pA/nA microcurrent, high-impedance nodes, TIA / transimpedance
- virtual ground, mid-point biasing, bipolar ΣΔ ADC acquisition, ratiometric
- Guard rings, triaxial / Triax connectors
- precision references (ADR etc.), zero-drift op-amp buffers
- digital/analog galvanic isolation (isolated DC-DC + digital isolator), nV-level noise budgets

Ordinary digital / power / interface boards don't need this track — the general checklist is enough.

## Typical workflows

**Reviewing a netlist:**
1. `wc -l` + list net names (`awk '/^\(/{getline;print}'`) to grasp scale and the net inventory
2. Read the NET section in chunks (skip component defs), check net by net: power distribution → grounding strategy → interface/pull-ups → clock/reset → protection → comms → (precision boards: run the deep-dive)
3. Verify any uncertain pin/wiring against the datasheet before concluding
4. Output a tiered report, ending with a "fix these N spots and it's good to finalize" verdict

**Guiding a decision:** Get the constraints clear → read the matching framework entry for options + principle + recommendation → verify key parameters on the spot → make the conclusion something the user can repeat to someone else.

**Producing a doc:** Pick the right type → use the `assets/doc-templates/` style skeleton → data comes from the confirmed netlist/datasheet, never fabricated, with parameters annotated to a traceable source.

## One-line reminder

The mark of success: **every conclusion has a basis, the review catches real errors rather than rubber-stamping, and the user won't get caught out reporting your findings to someone else.** If you catch yourself giving a pin number from memory, or treating a PDF render as the review source, stop and return to disciplines 1 and 2.
