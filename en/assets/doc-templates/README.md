# Design Document Templates

The four standard documents share the style library in `base-style.html` to keep the whole set visually consistent. When generating, copy its `<style>` block and pull the components for the document type. Data comes from the confirmed netlist/datasheet — **never fabricate parameters**; annotate key values to a traceable source.

## Which document, when

| Document | When | Main components |
|---|---|---|
| **Wiring diagram** | A group of parts (e.g. reference + buffer) needs pin-by-pin wiring | Pin-by-pin table + ASCII topology + a wire-up checklist |
| **Signal-chain spec** | A chain's (e.g. power domain) parameter basis needs archiving | Change notes + per-stage netlist table + rationale/source + layout checklist |
| **System block diagram** | Explaining the whole architecture (e.g. a review) | `.chain` horizontal flow + `.isobar` isolation boundary + power tree + legend/parameter table |
| **PCB layout checklist** | Entering the layout phase, to follow | `ul.check` checkboxes + `.badge` tiers + a "why" per block |

## Skeletons per type

### Wiring diagram
```
H1 title + date/scheme
H2 0. current-state diagnosis (table: current state vs. should-be)   ← if it's a modification
H2 1. core principle (why wired this way, 1-2 sentences)
H2 2. wiring diagram (<pre> ASCII topology)
H2 3. pin-by-pin table per part (pin/name/connects-to/periphery)
H2 4. configuration/notes (capacitive load, polarity, etc.)
H2 5. wire-up checklist (ul.check)
```

### Signal-chain spec
```
H2 0. change notes (vs. prior rev: what changed/why)
H2 1. topology overview (<pre>)
H2 2. BOM (table)
H2 3. per-stage netlist (connection table per stage)
H2 4. key selection rationale (archived, with datasheet sources)
H2 5. layout checklist
H2 6. open items
```

### System block diagram
```
H2 1. main signal chain (.chain: input→TIA→ADC→[isobar]→MCU→host, key params per block)
H2 2. reference/VMID subsystem (.card + tree, explain "why lift the mid-point")
H2 3. power tree (12V one-in-many-out, digital/analog branches)
H2 4. legend + key-metrics table + presentation talking points
```
Put talking points at the bottom to help the user explain "why this design" when presenting (e.g. why Guard / why lift the mid-point / why isolate).

### PCB layout checklist
```
top: tier legend (showstopper/important/general)
per block: H2 block name + badge tier + .why "why" + ul.check items
showstopper items use li.k (red ☐) + .hot to highlight key words
bottom: pre-fab final check
```

## Naming & storage
File name `<doc-type>_<project>_<YYYY-MM-DD>.html` (date in local time — `date` to confirm first), stored in the project directory. Keep dated versions; note superseded ones in conversation.
