#!/usr/bin/env python3
"""Protel/嘉立创 .net 网表速查工具（只读）。

把"列网络名 / 追一条通路 / 比两版差异"这类机械活从 awk+grep 里解放出来，
审查时的判断留给人，枚举留给脚本。

用法:
  python3 netlist_review.py FILE                 总览：器件数/引脚数/网络数/最大网络
  python3 netlist_review.py FILE --nets          所有网络名 + 成员数
  python3 netlist_review.py FILE --net GUARD     看匹配的网络成员（子串匹配，忽略大小写）
  python3 netlist_review.py FILE --ref U2        看某器件每个引脚落在哪个网络
  python3 netlist_review.py FILE --dangling      成员 < 2 的网络（只连一个器件/零成员）
  python3 netlist_review.py FILE --power         电源/地类网络的成员清单
  python3 netlist_review.py FILE --diff OLD.net  与旧版比：新增/消失的网络、成员变化
  python3 netlist_review.py --selftest           自检

注意：网表只能证明"有这条连接"，证明不了"某个脚没连"——没有出现在任何网络的
引脚根本不在文件里。要查漏接，得用 EDA 的未连接引脚报告（KiCad: DRC；嘉立创: 设计规则检查）。
"""

import re
import sys
import tempfile

POWER = re.compile(
    r"^(GND|AGND|DGND|PGND|SGND|VCC|VDD|VBUS|VIN|VREF|VMID|GUARD|AVDD|DVDD|3V3|5V|1V8|2V5|12V)",
    re.I,
)
COMP_KEYS = {
    "DESIGNATOR", "FOOTPRINT", "PARTTYPE", "DESCRIPTION",
    "Component Kind", "Add into BOM", "Convert to PCB", "Symbol", "Designator",
    "Device", "Unique ID", "Name",
}


def parse(path):
    """返回 (comps, nets)。comps: [{KEY: value}]；nets: [(name, [(ref, pin)])]。"""
    comps, nets = [], []
    mode = cur = key = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            s = line.strip()
            if s == "[":
                mode, cur, key = "comp", {}, None
            elif s == "(":
                mode, cur = "net", []
            elif s == "]":
                if cur and cur.get("DESIGNATOR"):
                    comps.append(cur)
                mode = cur = None
            elif s == ")":
                if cur:
                    nets.append((cur[0], cur[1:]))
                mode = cur = None
            elif mode == "comp":
                if s in COMP_KEYS:
                    key = s
                elif key:
                    cur[key] = s
            elif mode == "net" and s:
                tok = s.split()[0]
                if not cur:
                    cur.append(s)  # 第一行是网络名
                elif "-" in tok:
                    ref, pin = tok.split("-", 1)
                    cur.append((ref, pin))
    return comps, nets


def ref_pins(nets):
    """ref -> {pin: [net, ...]}"""
    out = {}
    for name, members in nets:
        for ref, pin in members:
            out.setdefault(ref, {}).setdefault(pin, []).append(name)
    return out


def fmt_members(members, nets_of):
    return "\n".join("    %-10s pin %-12s" % (r, p) for r, p in sorted(members)) or "    (空网络)"


def cmd_summary(comps, nets, path):
    print("文件: %s" % path)
    print("器件: %d   引脚连接记录: %d   网络: %d"
          % (len(comps), sum(len(m) for _, m in nets), len(nets)))
    big = sorted(nets, key=lambda x: -len(x[1]))[:5]
    print("最大的 5 个网络:")
    for name, m in big:
        print("  %-24s %d 个成员" % (name, len(m)))
    d = [n for n, m in nets if len(m) < 2]
    if d:
        print("可疑网络（成员 < 2）: %d 个 —— 用 --dangling 看详情" % len(d))


def cmd_nets(comps, nets, path):
    for name, m in nets:
        print("%-32s %d" % (name, len(m)))


def cmd_net(comps, nets, path, pat):
    hits = [(n, m) for n, m in nets if pat.lower() in n.lower()]
    if not hits:
        print("没有网络名包含 %r" % pat)
        return
    for name, m in hits:
        print("%s  (%d 个成员)" % (name, len(m)))
        print(fmt_members(m, None))


def cmd_ref(comps, nets, path, ref):
    pins = ref_pins(nets).get(ref)
    if not pins:
        print("网表里没有位号 %r（注意位号大小写）" % ref)
        return
    print("%s 共 %d 个引脚出现在网表中:" % (ref, len(pins)))
    for pin in sorted(pins):
        print("  pin %-12s -> %s" % (pin, ", ".join(pins[pin])))


def cmd_dangling(comps, nets, path):
    for name, m in nets:
        if len(m) < 2:
            print("%s  (%d 个成员)" % (name, len(m)))
            print(fmt_members(m, None))


def cmd_power(comps, nets, path):
    for name, m in nets:
        if POWER.match(name):
            print("%-24s %d 个成员" % (name, len(m)))


def cmd_diff(comps, nets, path, old_path):
    _, onets = parse(old_path)
    new = dict(nets)
    old = dict(onets)
    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    if added:
        print("新增网络 (%d):" % len(added), ", ".join(added))
    if removed:
        print("消失网络 (%d):" % len(removed), ", ".join(removed))
    auto = [n for n in added + removed if n.startswith("$")]
    if auto:
        print("（其中 %d 个是 EDA 自动命名的 $ 网络——改版后重排号属正常噪声，"
              "判断是否真改了,看下面具名网络的成员变化）" % len(auto))
    changed = 0
    for name in sorted(set(new) & set(old)):
        a, b = set(new[name]), set(old[name])
        if a != b:
            changed += 1
            print("\n网络 %s 成员变化:" % name)
            for r, p in sorted(b - a):
                print("  - %s-%s" % (r, p))
            for r, p in sorted(a - b):
                print("  + %s-%s" % (r, p))
    print("\n网络数 %d -> %d，成员有变化的网络 %d 个" % (len(old), len(new), changed))


SAMPLE = """PROTEL NETLIST 2.0
[
DESIGNATOR
U1
FOOTPRINT
SOIC-8
]
(
GND
U1-4 OPAMP-VSS Passive
R1-2 RES-2 Passive
)
(
N$1
U1-1 OPAMP-OUT Passive
R1-1 RES-1 Passive
)
(
DANGLING
U1-8 OPAMP-NC Passive
)
"""


def selftest():
    with tempfile.NamedTemporaryFile("w", suffix=".net", delete=False, encoding="utf-8") as fh:
        fh.write(SAMPLE)
        p = fh.name
    comps, nets = parse(p)
    assert len(comps) == 1 and comps[0]["DESIGNATOR"] == "U1", comps
    assert [n for n, _ in nets] == ["GND", "N$1", "DANGLING"], nets
    assert ("R1", "1") in dict(nets)["N$1"]
    pins = ref_pins(nets)
    assert pins["U1"]["1"] == ["N$1"] and pins["U1"]["4"] == ["GND"]
    assert [n for n, m in nets if len(m) < 2] == ["DANGLING"]
    assert POWER.match("GND") and not POWER.match("N$1")
    print("selftest OK")


def main(argv):
    if len(argv) == 1 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[1] == "--selftest":
        selftest()
        return 0
    path, args = argv[1], argv[2:]
    comps, nets = parse(path)
    if not args:
        cmd_summary(comps, nets, path)
    for i, a in enumerate(args):
        nxt = args[i + 1] if i + 1 < len(args) else None
        if a == "--nets":
            cmd_nets(comps, nets, path)
        elif a == "--net" and nxt:
            cmd_net(comps, nets, path, nxt)
        elif a == "--ref" and nxt:
            cmd_ref(comps, nets, path, nxt)
        elif a == "--dangling":
            cmd_dangling(comps, nets, path)
        elif a == "--power":
            cmd_power(comps, nets, path)
        elif a == "--diff" and nxt:
            cmd_diff(comps, nets, path, nxt)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
