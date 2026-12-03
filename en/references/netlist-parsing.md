# Netlist Parsing Method

The authoritative source for review is the **netlist (.net)**, not the PDF render — PDF-to-text loses connections and tempts you to invent one that doesn't exist. Have the user export the netlist from the EDA tool (JLCEDA/Protel both export Protel 2.0 format) and verify net by net.

## Protel/JLCEDA netlist format

Two sections:
1. **Component definitions** (`[ ... ]` blocks): each part's designator, footprint, P/N, parameters. **Skippable** when auditing connections; revisit when you need a specific part's P/N/footprint.
2. **Net section** (`( ... )` blocks): this is the focus. Each block's first line is the net name, then one line per `Designator-Pin Device-PinName Type`.

Example:
```
(
AVDD_5V
U5-1 LT1763CS8-5#PBF-OUT Passive
U2-20 AD7190BRUZ-REEL-AVDD Passive
...
)
```
means the AVDD_5V net connects U5's OUT pin, U2's AVDD pin, etc.

## Run the script first, don't hand-roll awk

`scripts/netlist_review.py` already does the parsing, pin tracing and version diffing (standard library, read-only):

```bash
S=~/.gemini/config/skills/precision-afe-review/scripts/netlist_review.py
python3 "$S" xxx.net                # scale, largest nets, suspicious nets
python3 "$S" xxx.net --nets         # net names + member counts (replaces the awk listing)
python3 "$S" xxx.net --net GUARD    # members of matching nets (replaces grep)
python3 "$S" xxx.net --ref U2       # which net each pin of a part lands on
python3 "$S" xxx.net --diff old.net # cross-revision comparison
```

`--diff` is the workhorse for revision review: it reports auto-named `$` net renumbering separately from real connection changes.

## Manual fallback (no Python available)

**Step 1: grasp scale and the net inventory**
```bash
f="xxx.net"
wc -l "$f"                                    # total lines, to plan how many reads
grep -n "^(" "$f" | head -1                   # NET section start line
awk '/^\(/{getline; print NR": "$0}' "$f"     # list all net names + line numbers
```
The net-name list alone reveals: whether expected nets exist (VMID, GUARD, VREF, AGND, DGND…), suspicious naming, and which nets were added/removed vs. the previous revision.

**Step 2: targeted lookup of key parts/nets**
```bash
grep -nE "GUARD|GRD|VMID|RF1-[0-9]" "$f"      # which nets a class of connection lands on
```

**Step 3: read the NET section in chunks**
Read net blocks by line number (skip component defs). Split into chunks if needed, each covering a related group of nets. As you read, mentally check each against "where should this pin go."

**Which net a line belongs to**: a net spans from `(NetName` to the next `(NetName`. If a part's pin appears on line 7660, and the GND net starts at 7625 with the next net at 7673, that pin belongs to GND.

## Tracing a signal path

Many errors hide in paths "through intermediate nets" (ferrite beads/resistors/anti-alias splits cut one path into several named nets). To trace:
1. Find the source pin's net (e.g. ADA4530 OUT)
2. See what else is on that net (e.g. one end of series bead L4)
3. The bead's other end is on which net (`grep L4-2`), continue downstream
4. Until you reach the endpoint (e.g. AD7190 AIN1)

e.g. `ADA4530 OUT → [AIN1 net: has L4-1] → L4 → [$2N27: has R12-1] → R12 → [$2N38: has AD7190 AIN1]` confirms "OUT really reaches AIN1."

## Review output format

After net-by-net verification, produce a **tiered report**:
- 🔴 **Must-fix**: no result, or damaged parts, if wrong (wrong/reversed power rail, broken signal, floating enable, swapped SPI; on precision boards, Guard tied to ground, isolation bridged). State the physical consequence + correct fix for each.
- ⚠️ **Suggested**: doesn't break function but affects accuracy/convention/maintainability (reversed differential polarity, missing pull-up, weak decoupling, missing protection).
- ✅ **Verified**: list the items confirmed correct, to reassure the user.

End with a closing verdict: "fix these N spots and it's good to finalize" — so the user knows how far is left.

## Cross-revision review

When the user re-exports after edits:
- First `awk`-list net names and diff against the prior version (which nets added/removed) to quickly locate changes
- Re-check the previously flagged spots specifically
- Don't assume untouched-looking parts didn't move — sweep the core paths every revision
