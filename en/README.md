# precision-afe-review (English)

> A [Claude Code](https://claude.com/claude-code) skill: **a general methodology for schematic / circuit netlist review and hardware design decisions.**

> 🌐 [简体中文](../README.md) · **English**

Distilled from the full design review of a femtoampere (fA) electrometer custom board. It captures the engineering discipline that should go into reviewing a board — auditing connections net by net, guiding design decisions, verifying against datasheets, and producing standard design documents. Works for any schematic / PCB (MCU, power, interface, sensor front-end boards), with a dedicated deep-dive for **precision analog front-ends** (microcurrent TIA, high-resolution ΣΔ ADC, guarding, analog isolation).

## What it does

| Capability | Description |
|---|---|
| **Netlist review** | Reads EDA netlists (JLCEDA / Protel `.net`), verifies pin-level connections net by net, catches wrong rails, broken signals, floating enables, swapped SPI, etc., and produces a 🔴/⚠️/✅ tiered report |
| **Design decision guidance** | Power topology, grounding strategy, part selection, protection, interface levels, clock/reset — principles, not fixed answers |
| **Datasheet verification** | Key parameters (pin definitions / supply ranges / special wiring) checked against the datasheet, never from memory |
| **Design document output** | Unified-style HTML templates for wiring diagrams / signal-chain specs / system block diagrams / PCB layout checklists |
| **JLCPCB process & DFM review** | 2/4-layer process tiers, 7628/3313 controlled-impedance stackups, ampacity/annular-ring/thermal-via rules, tombstoning & copper balance, ENIG vs HASL, and 3-step SMT BOM↔CPL parity checks |

## Three core disciplines

1. **Evidence-driven, never from memory** — any fact that gets soldered onto the board traces to the datasheet text
2. **Verify net by net, not from the rendered drawing** — the source of truth is the netlist; PDF renders lose connections
3. **Explain the why, not a pile of MUSTs** — state the physical reason so engineers can judge variant cases themselves

## Install

```bash
cp -r en ~/.claude/skills/precision-afe-review
```

(Or copy this `en/` folder's contents into a `~/.claude/skills/precision-afe-review/` directory.) Claude Code then invokes it automatically during schematic review / hardware design.

## Structure

```
en/
├── SKILL.md                         # workflow nav + three disciplines
├── references/
│   ├── review-checklist.md          # general module checks + typical mistakes + field-tested traps
│   ├── design-decision-framework.md # power/ground/selection/protection/interface/clock decisions
│   ├── netlist-parsing.md           # reading .net, grep, path tracing, tiered reports
│   ├── precision-afe-deep-dive.md   # TIA / virtual-ground VMID / Guard / precision reference / isolation
│   ├── pcb-layout-rules.md          # general layout + fA precision track
│   └── jlcpcb-process-dfm.md        # JLCPCB tiers / 7628 & 3313 impedance stackups / ampacity / reflow DFM / SMT parity
└── assets/doc-templates/            # unified-style HTML document templates
```

Ordinary boards use the general checklist; microcurrent / high-resolution boards additionally read the precision deep-dive.

The `scripts/netlist_review.py` referenced by both versions lives at the skill root (`../scripts/`) and is shared by the Chinese and English docs — copy it alongside `en/` if you install from here.

## Example uses

- "Review this netlist, check the connections"
- "How should I design this TIA / ADC acquisition circuit?"
- "LDO or DCDC for power? How do I pick the intermediate rail voltage?"
- "Generate a system block diagram / PCB layout checklist for me"

## Origin

This skill was distilled while co-designing an ADA4530-1 + AD7190 + ESP32-S3 electrometer board with Claude Code — power isolation, mid-point virtual ground, Guard rings, precision references, revision-by-revision netlist review, and the real pitfalls and corrections along the way are all baked into the methodology.

## License

[MIT](../LICENSE) © YancyChan
