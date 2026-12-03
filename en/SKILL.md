---
name: precision-afe-review
description: Methodology for reviewing schematics, EDA netlists, PCB layout/routing decisions, and JLCPCB DFM/PCBA readiness — verify pin-level connections net by net, guide power/grounding/interface/protection/clock-reset and part choices, and check 4-layer controlled-impedance stackups (7628/3313), trace ampacity, annular rings, reflow DFM, and BOM/CPL parity. Use this skill whenever the user provides a .net netlist or schematic/PCB screenshot, asks to review a circuit, triage DRC warnings, pick parts/stackups/trace widths, prepare JLCPCB fab or SMT orders, or check a BOM/CPL — even if the word "review" never appears. Includes a precision analog front-end deep-dive (microcurrent TIA, ΣΔ ADC, precision references, guarding, analog isolation). Use easyeda-api or easyeda-agent instead when executing direct JLCEDA editing or API/CLI actions.
---

# Schematic Review & Hardware Design

## What this skill is

It captures the engineering discipline that *should* go into reviewing a board's schematic and making hardware design decisions: auditing connections **net by net**, guiding design decisions, verifying key parameters against datasheets, and producing standard design documents. The goal is that every review follows the same defensible method, instead of eyeballing it once.

Works for any schematic / PCB: MCU boards, power boards, interface boards, sensor front-ends. **Precision analog front-ends (microcurrent TIA, high-resolution ΣΔ ADC, guarding, analog isolation) have an extra deep-dive track** — see the file map below.

## Three disciplines (more important than any checklist)

1. **Evidence-driven, never from memory.** Pin definitions, supply ranges, register addresses, special module wiring, capacitive-load capability — any fact that gets soldered onto the board must trace to the datasheet text or vendor FAQ. Better to admit "I need to check" than to give a pin number from memory. Cite the source (page / table / link).

2. **Verify net by net.** The authoritative source is the netlist or a parseable schematic source file — lay out every net's name, designator and pins before concluding. With only a screenshot or PDF, report what the drawing itself proves and mark which connections require the netlist or source file.

3. **Explain the why, not a pile of MUSTs.** State the physical reason behind every conclusion. The user is an engineer; understanding the reason lets them judge variant scenarios themselves, and lets them trust your conclusion.

## Let the script enumerate, then judge yourself

`scripts/netlist_review.py` (standard library only, read-only) handles the mechanical part:

```bash
S=~/.gemini/config/skills/precision-afe-review/scripts/netlist_review.py
python3 "$S" board.net                    # devices / pin records / nets / largest nets
python3 "$S" board.net --nets             # every net name + member count
python3 "$S" board.net --net GUARD        # members of matching nets (substring)
python3 "$S" board.net --ref U2           # which net each pin of a part lands on
python3 "$S" board.net --dangling         # nets with fewer than 2 members
python3 "$S" board.net --power            # power/ground net members
python3 "$S" new.net --diff old.net       # nets added/removed + per-net member changes
```

Run `--diff` first on a revision review: it separates "the wiring actually changed" from "the auto-named `$` nets merely got renumbered." Measured on a 346-device / 941-pin / 201-net electrometer board, two revisions showed 92 net-name changes but **zero** member changes on named nets — pure renumbering, nothing to read line by line.

**A netlist cannot prove a pin is unconnected** — a pin on no net does not appear in the file at all. For missing connections, use the EDA tool's unconnected-pin report (KiCad: DRC; JLCEDA: design rule check), and say whether a conclusion comes from the netlist or from the DRC report.

## Five capabilities

| Capability | What the user wants | How to do it |
|---|---|---|
| **① Netlist review** | A `.net` to audit | Run the script for structure, then check module by module against `references/review-checklist.md` (power / ground / interface / clock-reset / protection / comms / cleanup). Produce a 🔴 must-fix / ⚠️ suggested / ✅ verified report, each with its physical consequence |
| **② Design decision guidance** | Power topology, ground split, protection, part selection | Read `references/design-decision-framework.md` for the principles; give options + principle + recommendation, verify key parameters on the spot |
| **③ Datasheet verification** | Runs through ①②⑤ | Read the user's datasheet PDF first, else the vendor's original text. Cite full P/N + page / table. If the datasheet is unreachable, the suffix unconfirmed, or the connection unverifiable from the input, record it as pending — never guess |
| **④ Design document output** | Wiring diagram / spec / block diagram / PCB checklist | Generate with the unified styling in `assets/doc-templates/` so the whole set stays visually consistent; for layout questions read `references/pcb-layout-rules.md` |
| **⑤ PCB rules & JLCPCB DFM / PCBA check** | 4-layer stackup & impedance, DRC triage, ampacity/reflow/SMT risks, Gerber/BOM/CPL review | Read `references/pcb-layout-rules.md` and `references/jlcpcb-process-dfm.md`; classify against Standard / Advanced / Challenging tiers, verify 7628/3313 stackups, annular rings, thermal vias, tombstoning/copper balance, and BOM↔CPL parity |

## File map

| File | When to read it |
|---|---|
| `references/netlist-parsing.md` | First time auditing a netlist, or when the script's output structure isn't obvious (format, path tracing, report format) |
| `references/review-checklist.md` | Every module-by-module check |
| `references/design-decision-framework.md` | When the user is weighing a design trade-off |
| `references/pcb-layout-rules.md` | Layout, ground planes, routing, decoupling placement, precision guard/isolation layout |
| `references/jlcpcb-process-dfm.md` | JLCPCB fab limits, 4-layer controlled-impedance stackups (7628/3313), ampacity/annular rings, reflow DFM, ENIG/HASL finish, or SMT/BOM/CPL release checks |
| `references/precision-afe-deep-dive.md` | When any signal below appears |
| `assets/doc-templates/` | When producing a document |

## When to pull in the precision deep-dive

Read `references/precision-afe-deep-dive.md` additionally when these appear:

- fA / pA / nA microcurrent, high-impedance nodes, TIA transimpedance
- virtual ground, mid-point biasing, bipolar ΣΔ ADC acquisition, ratiometric
- Guard rings, triaxial / Triax connectors
- precision references (ADR etc.), zero-drift op-amp buffers
- true digital/analog isolation (isolated DC-DC + digital isolator), nV-level noise budgets

Ordinary digital / power / interface boards don't need this track — the general checklist is enough.

## Typical workflows

**Reviewing a netlist:** script summary → `--dangling` and `--power` → read the net section in chunks, checking power distribution → grounding strategy → interface/pull-ups → clock/reset → protection → comms → (precision boards: the deep-dive) → verify uncertain pins against the datasheet → output a tiered report (net or part, evidence location, physical consequence, how to verify), then sum up pending items and review coverage to judge whether it can be finalized.

**Guiding a decision:** Get the constraints clear → read the matching framework entry for options + principle + recommendation → verify key parameters on the spot → make the conclusion something the user can repeat to someone else.

**Producing a doc:** Pick the right type → use the `assets/doc-templates/` style skeleton → data comes from the confirmed netlist/datasheet, never fabricated, with parameters annotated to a traceable source.

**PCB rules & fab DFM review:** Clarify layer count and target fab (JLCPCB default) → read `references/pcb-layout-rules.md` and `references/jlcpcb-process-dfm.md` → lock the controlled-impedance stackup (`JLC04161H-7628` / `3313`) and net classes first, then audit ampacity, annular rings, tombstoning, thermal-pad wicking, edge clearances, surface finish, and the 3-step BOM↔CPL parity check for SMT. Hand finalized rules off to `easyeda-api` or `easyeda-agent` when executing direct edits and DRC readback in JLCEDA.

## One-line reminder

The mark of success: **every conclusion has a basis, the review catches real errors rather than rubber-stamping, and the user won't get caught out reporting your findings to someone else.** If you catch yourself giving a pin number from memory, or treating a PDF render as the review source, stop and return to disciplines 1 and 2.
