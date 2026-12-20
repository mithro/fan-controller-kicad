#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Draw the LF5390B fan controller schematic (revision B) from tools/netlist_data.py.

The connections come only from netlist_data.py. This script decides where
every symbol, wire, label and power symbol goes, then checks that the
drawing connects exactly the nets listed there before it writes anything.

Output (KiCad 9 format):
  fan-controller.kicad_sch   root sheet: overview, legend, two sheet symbols
  power.kicad_sch            power board (mains, supply, relay, buzzer, sensor)
  display.kicad_sch          display board (MCU, LCD, buttons, ISP header)
  fan-controller.kicad_sym   project library with the two custom symbols
  docs/netlist.md            net and part tables

Usage: python3 -I tools/gen_schematic.py <kicad-symbols-dir> <repo-dir>
"""
import math
import os
import re
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp import parse, dump, find, unq  # noqa: E402
import netlist_data as D  # noqa: E402

LIBDIR, OUT = sys.argv[1], sys.argv[2]
PROJECT = "fan-controller"
G = 2.54
EPS = 1e-3


def uid(tag):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "fan-controller/" + tag))


_un = [0]


def nuid():
    _un[0] += 1
    return uid(f"item-{_un[0]}")


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def f(v):
    v = round(v, 4)
    return ("%.4f" % v).rstrip("0").rstrip(".") if v != 0 else "0"


def r3(v):
    return round(v, 3)


ROOT_UUID = uid("root")
PARTS = {p["ref"]: p for p in D.P}

import pcb_data  # noqa: E402
FOOTPRINTS = {p["ref"]: pcb_data.footprint_id(p["ref"]) for p in D.P}
missing_fp = [r for r, v in FOOTPRINTS.items() if not v]
if missing_fp:
    raise SystemExit(f"no footprint for {missing_fp}")

# ---------------------------------------------------------------------------
# Symbol libraries
# ---------------------------------------------------------------------------
_libcache = {}


def custom_symbol(name, ref, left, right, width, desc, hide_numbers=False):
    """Box symbol on the 2.54 mm grid. left/right: list of (number, name, type) or None for a gap."""
    n = max(len(left), len(right))
    top = G * math.ceil((n + 1) / 2)
    bot = top - G * (n + 1)
    lines = [f'(symbol {q(name)} {"(pin_numbers (hide yes)) " if hide_numbers else ""}(pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)',
             f'(property "Reference" {q(ref)} (at 0 {f(top + 1.27)} 0) (effects (font (size 1.27 1.27))))',
             f'(property "Value" {q(name)} (at 0 {f(bot - 1.27)} 0) (effects (font (size 1.27 1.27))))',
             '(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
             '(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
             f'(property "Description" {q(desc)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
             f'(symbol {q(name + "_0_1")} (rectangle (start {f(-width / 2)} {f(top)}) (end {f(width / 2)} {f(bot)}) (stroke (width 0.254) (type default)) (fill (type background))))',
             f'(symbol {q(name + "_1_1")}']
    for side, items in (("L", left), ("R", right)):
        for i, it in enumerate(items):
            if it is None:
                continue
            num, nm, typ = it
            y = top - G * (i + 1)
            x, ang = (-width / 2 - G, 0) if side == "L" else (width / 2 + G, 180)
            lines.append(f'(pin {typ} line (at {f(x)} {f(y)} {ang}) (length 2.54) (name {q(nm)} (effects (font (size 1.27 1.27)))) (number {q(num)} (effects (font (size 1.27 1.27)))))')
    lines.append(')')
    lines.append('(embedded_fonts no))')
    return parse("\n".join(lines))[0]


LEFT_ROWS = ["12", "8", "18", "9", "10", "14", "17", "16", "15", "4", "31", "6", "5", "32", "33", "28", "27", "29", "30", "34", "35", "7"]
RIGHT_ROWS = ["2", "1", "11", "36", "3", "13", "37"] + [n for n, _ in D.LCD_TRACE]
assert sorted(LEFT_ROWS + RIGHT_ROWS, key=int) == [str(n) for n in range(1, 45)]


def _mcu_pin(n):
    name, net, basis = D.U101_PINS[n]
    if net is None:
        typ = "no_connect"
    elif net in ("VDD", "GND"):
        typ = "power_in"
    elif net.startswith("LCD") or net in ("RELAY", "BL_CTRL", "BUZZER"):
        typ = "output"
    elif net.startswith("KEY") or net == "ADC_NTC":
        typ = "input"
    else:
        typ = "bidirectional"
    return (n, name, typ)


MCU_LEFT = [_mcu_pin(n) for n in LEFT_ROWS]
MCU_RIGHT = [_mcu_pin(n) for n in RIGHT_ROWS]
U_NUM = {v[1]: n for n, v in D.U101_PINS.items() if v[1]}   # net -> pin number

CUSTOM = {
    "MCU_LCD_44_Unmarked": custom_symbol(
        "MCU_LCD_44_Unmarked", "U", MCU_LEFT, MCU_RIGHT, 35.56,
        "Unmarked 44-lead QFP microcontroller with segment LCD driver. Numbered as a Sino Wealth SH79F3283 (LQFP-44), the best guess.",
        hide_numbers=False),
    "LCD_Segment_15pin": custom_symbol(
        "LCD_Segment_15pin", "DS", [(str(i), f"P{i}", "passive") for i in range(1, 16)], [], 10.16,
        "Segment LCD glass, 15 metal pins, segment map unknown"),
}


def libsym(lib, name):
    if lib == "fan-controller":
        return CUSTOM[name]
    if lib not in _libcache:
        _libcache[lib] = parse(open(os.path.join(LIBDIR, lib + ".kicad_sym")).read())[0]
    for s in find(_libcache[lib], "symbol"):
        if unq(s[1]) == name:
            if find(s, "extends"):
                raise SystemExit(f"{lib}:{name} uses extends; pick the base symbol")
            return s
    raise SystemExit(f"missing {lib}:{name}")


def lib_pins(sym):
    out = {}

    def walk(x):
        for e in x:
            if isinstance(e, list):
                if e and e[0] == "pin":
                    at = find(e, "at")[0]
                    out[unq(find(e, "number")[0][1])] = (float(at[1]), float(at[2]), float(at[3]))
                else:
                    walk(e)
    walk(sym)
    return out


def xform(px, py, ang, rot, mirror):
    """Library pin -> offset in schematic coordinates (y down) and outward unit vector.
    mirror: True or "y" flips left-right, "x" flips top-bottom."""
    if mirror is True or mirror == "y":
        px, ang = -px, 180 - ang
    elif mirror == "x":
        py, ang = -py, -ang
    c, s = round(math.cos(math.radians(rot))), round(math.sin(math.radians(rot)))
    lx, ly = px * c - py * s, px * s + py * c
    out = (ang + rot + 180) % 360
    d = {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}[round(out) % 360]
    return lx, -ly, d


# ---------------------------------------------------------------------------
# Sheets
# ---------------------------------------------------------------------------
class Sheet:
    def __init__(self, key, fname, title, page, comments):
        self.key, self.fname, self.title, self.page, self.comments = key, fname, title, page, comments
        self.uuid = uid("sheet-" + key)
        self.body = []
        self.used = {}
        self.wires = []      # (x1,y1,x2,y2)
        self.conn = []       # (x, y, kind, name)  kind: pin/label/glabel/power
        self.pinpos = {}     # (ref,num) -> (x,y,dir)
        self.npwr = 0

    # --- placement ---------------------------------------------------------
    def place(self, ref, x, y, rot=0, mirror=False, fld=("R", 2.54, -2.54), show_value=True):
        p = PARTS[ref]
        lib_id = f'{p["lib"]}:{p["name"]}'
        sym = libsym(p["lib"], p["name"])
        self.used[lib_id] = sym
        lp = lib_pins(sym)
        missing = set(lp) - set(p["pins"])
        extra = set(p["pins"]) - set(lp)
        if missing or extra:
            raise SystemExit(f"{ref}: pin mismatch, missing {sorted(missing)} extra {sorted(extra)}")
        for num, (px, py, ang) in lp.items():
            dx, dy, d = xform(px, py, ang, rot, mirror)
            pos = (r3(x + dx), r3(y + dy))
            self.pinpos[(ref, num)] = (pos[0], pos[1], d)
            if p["pins"][num] is None:
                self.body.append(f'(no_connect (at {f(pos[0])} {f(pos[1])}) (uuid {q(nuid())}))')
                continue
            self.conn.append((pos[0], pos[1], "pin", (ref, num)))
        src = p["source"].lower()
        tag = " ".join(t for t, k in (("R", ("read",)), ("T", ("traced",)), ("I", ("inferred", "not followed", "unknown", "not read")))
                       if any(w in src for w in k))
        p["tag"] = tag
        side, fx, fy = fld
        if rot == 90 and side in "RL":
            side = "L" if side == "R" else "R"   # KiCad flips justification of fields on 90-degree symbols
        just = {"R": "left", "L": "right", "C": ""}[side]
        lines = [("Reference", ref, 1.27, False), ("Value", p["value"], 1.27, False), ("Evidence", f"[{tag}]", 1.0, True)]
        props = []
        fang = 90 if rot in (90, 270) else 0
        yy = y + fy
        for k, v, sz, it in lines:
            ej = f" (justify {just})" if just else ""
            if k == "Value" and not show_value:
                props.append(f'(property {q(k)} {q(v)} (at {f(x + fx)} {f(yy)} {fang}) (effects (font (size {sz} {sz})){ej} (hide yes)))')
                continue
            props.append(f'(property {q(k)} {q(v)} (at {f(x + fx)} {f(yy)} {fang}) (effects (font (size {sz} {sz}){" (italic yes)" if it else ""}){ej}))')
            yy += G
        hidden = [("Footprint", FOOTPRINTS.get(ref, "")), ("Datasheet", ""), ("Silkscreen", p["silk"]), ("Source", p["source"]),
                  ("Board", p["board"]), ("Photos", p["photos"]), ("Notes", p["notes"])]
        for k, v in hidden:
            props.append(f'(property {q(k)} {q(v)} (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
        pin_lines = " ".join(f'(pin {q(n)} (uuid {q(nuid())}))' for n in lp)
        mir = {True: " (mirror y)", "y": " (mirror y)", "x": " (mirror x)"}.get(mirror, "")
        self.body.append(
            f'(symbol (lib_id {q(lib_id)}) (at {f(x)} {f(y)} {rot}){mir} (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid {q(uid("sym-" + ref))}) '
            + " ".join(props) + " " + pin_lines +
            f' (instances (project {q(PROJECT)} (path {q("/" + ROOT_UUID + "/" + self.uuid)} (reference {q(ref)}) (unit 1)))))')

    def P(self, ref, num):
        x, y, _ = self.pinpos[(ref, num)]
        return (x, y)

    # --- wiring ------------------------------------------------------------
    def w(self, *pts):
        pts = [p if isinstance(p, tuple) and len(p) == 2 and not isinstance(p[0], str) else self.P(*p) for p in pts]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if abs(x1 - x2) > EPS and abs(y1 - y2) > EPS:
                raise SystemExit(f"{self.key}: diagonal wire {(x1, y1)}->{(x2, y2)}")
            if abs(x1 - x2) < EPS and abs(y1 - y2) < EPS:
                continue
            self.wires.append((r3(x1), r3(y1), r3(x2), r3(y2)))
        return pts[-1]

    def label(self, name, x, y, side="R"):
        ang, just = (0, "left bottom") if side == "R" else (180, "right bottom")
        self.body.append(f'(label {q(name)} (at {f(x)} {f(y)} {ang}) (effects (font (size 1.27 1.27)) (justify {just})) (uuid {q(nuid())}))')
        self.conn.append((r3(x), r3(y), "label", name))

    def glabel(self, name, x, y, side="R", shape="bidirectional"):
        ang, just = (0, "left") if side == "R" else (180, "right")
        self.body.append(f'(global_label {q(name)} (shape {shape}) (at {f(x)} {f(y)} {ang}) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {just})) (uuid {q(nuid())}) '
                         f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))))')
        self.conn.append((r3(x), r3(y), "glabel", name))

    def power(self, net, x, y):
        """GND hangs below the point, VDD/+5V stand above it."""
        lib, name = D.POWER_SYMS[net]
        self.used[f"{lib}:{name}"] = libsym(lib, name)
        self.npwr += 1
        ref = f"#PWR{self.page}{self.npwr:02d}"
        vy = y + 3.81 if net == "GND" else y - 3.81
        self.body.append(
            f'(symbol (lib_id {q(lib + ":" + name)}) (at {f(x)} {f(y)} 0) (unit 1) (exclude_from_sim no) (in_bom no) (on_board no) (dnp no) (uuid {q(nuid())}) '
            f'(property "Reference" {q(ref)} (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
            f'(property "Value" {q(net)} (at {f(x)} {f(vy)} 0) (effects (font (size 1.27 1.27)))) '
            f'(property "Footprint" "" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
            f'(property "Datasheet" "" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
            f'(pin "1" (uuid {q(nuid())})) (instances (project {q(PROJECT)} (path {q("/" + ROOT_UUID + "/" + self.uuid)} (reference {q(ref)}) (unit 1)))))')
        self.conn.append((r3(x), r3(y), "power", net))

    def flag(self, x, y, down=False, net=None):
        self.used["power:PWR_FLAG"] = libsym("power", "PWR_FLAG")
        self.npwr += 1
        ref = f"#FLG{self.page}{self.npwr:02d}"
        self.body.append(
            f'(symbol (lib_id "power:PWR_FLAG") (at {f(x)} {f(y)} {180 if down else 0}) (unit 1) (exclude_from_sim no) (in_bom no) (on_board no) (dnp no) (uuid {q(nuid())}) '
            f'(property "Reference" {q(ref)} (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
            f'(property "Value" "PWR_FLAG" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
            f'(property "Footprint" "" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
            f'(property "Datasheet" "" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
            f'(pin "1" (uuid {q(nuid())})) (instances (project {q(PROJECT)} (path {q("/" + ROOT_UUID + "/" + self.uuid)} (reference {q(ref)}) (unit 1)))))')
        self.conn.append((r3(x), r3(y), "flag", net))

    # --- graphics ------------------------------------------------------------
    def text(self, s, x, y, size=1.27, bold=False, just="left top", italic=False):
        st = (" (bold yes)" if bold else "") + (" (italic yes)" if italic else "")
        self.body.append(f'(text {q(s)} (exclude_from_sim no) (at {f(x)} {f(y)} 0) (effects (font (size {size} {size}){st}) (justify {just})) (uuid {q(nuid())}))')

    def box(self, x1, y1, x2, y2, title=None, sub=None):
        self.body.append(f'(rectangle (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) (stroke (width 0.254) (type dash) (color 72 72 72 1)) (fill (type none)) (uuid {q(nuid())}))')
        if title:
            self.text(title, x1 + 1.27, y1 + 1.27, 1.778, True)
        if sub:
            self.text(sub, x1 + 1.27, y1 + 4.064, 1.27, False, italic=True)

    # --- finish ----------------------------------------------------------------
    def finish(self):
        """Split wires at every connection point on them, add junctions, return KiCad body."""
        pts = {(x, y) for x, y, _, _ in self.conn}
        for x1, y1, x2, y2 in self.wires:
            pts.add((x1, y1))
            pts.add((x2, y2))
        segs = []
        for x1, y1, x2, y2 in self.wires:
            on = sorted({(x, y) for (x, y) in pts if on_seg(x, y, x1, y1, x2, y2)}, key=lambda p: (p[0] - x1) ** 2 + (p[1] - y1) ** 2)
            for a, b in zip(on, on[1:]):
                segs.append((a[0], a[1], b[0], b[1]))
        # collinear overlap check
        for i, a in enumerate(segs):
            for b in segs[i + 1:]:
                if overlap(a, b):
                    raise SystemExit(f"{self.key}: overlapping wires {a} {b}")
        self.segs = segs
        deg = {}
        for x1, y1, x2, y2 in segs:
            deg[(x1, y1)] = deg.get((x1, y1), 0) + 1
            deg[(x2, y2)] = deg.get((x2, y2), 0) + 1
        pinpts = {(x, y) for x, y, k, _ in self.conn if k == "pin"}
        out = list(self.body)
        for x1, y1, x2, y2 in segs:
            out.append(f'(wire (pts (xy {f(x1)} {f(y1)}) (xy {f(x2)} {f(y2)})) (stroke (width 0) (type default)) (uuid {q(nuid())}))')
        for p, n in deg.items():
            if n >= 3 or (n >= 2 and p in pinpts):
                out.append(f'(junction (at {f(p[0])} {f(p[1])}) (diameter 0) (color 0 0 0 0) (uuid {q(nuid())}))')
        # dangling wire ends
        connpts = {(x, y) for x, y, _, _ in self.conn}
        for p, n in deg.items():
            if n == 1 and p not in connpts:
                raise SystemExit(f"{self.key}: dangling wire end at {p}")
        return out


def on_seg(x, y, x1, y1, x2, y2):
    if abs(x1 - x2) < EPS:
        return abs(x - x1) < EPS and min(y1, y2) - EPS <= y <= max(y1, y2) + EPS
    return abs(y - y1) < EPS and min(x1, x2) - EPS <= x <= max(x1, x2) + EPS


def overlap(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    if abs(ax1 - ax2) < EPS and abs(bx1 - bx2) < EPS and abs(ax1 - bx1) < EPS:
        lo, hi = max(min(ay1, ay2), min(by1, by2)), min(max(ay1, ay2), max(by1, by2))
        return hi - lo > EPS
    if abs(ay1 - ay2) < EPS and abs(by1 - by2) < EPS and abs(ay1 - by1) < EPS:
        lo, hi = max(min(ax1, ax2), min(bx1, bx2)), min(max(ax1, ax2), max(bx1, bx2))
        return hi - lo > EPS
    return False


TB_COMMON = "Reverse-engineered from photos (20-21 Dec 2026). Not checked with a meter."
LEGEND = ("Tag under each part: [R] read off the board (marking, label or silkscreen), [T] copper traced in a photo, [I] inferred.\n"
          "Hidden symbol fields Silkscreen, Source, Photos and Notes hold the detail; docs/netlist.md gives every net's confidence.")

# ===========================================================================
# POWER BOARD
# ===========================================================================
S = Sheet("power", "power.kicad_sch", "LF5390B fan controller: power board", 2,
          ["Mains is 110 VAC; the transformer is rated 110-130 VAC.", "Tags: [R] read off the board, [T] traced in a photo, [I] inferred.", TB_COMMON])

# --- A: mains input and transformer ---------------------------------------------
S.box(15.24, 22.86, 83.82, 86.36, "MAINS INPUT 110 VAC", "P5 from the mains cable; feeds T1 and the relay contact")
S.place("P5", 25.4, 50.8, mirror=True, fld=("C", -1.27, 6.35))
S.place("T1", 68.58, 55.88, fld=("C", 0, 12.7))
S.w(("P5", "1"), ("T1", "1"))
S.w(("P5", "2"), (38.1, 53.34), (38.1, 60.96), ("T1", "2"))
S.w((45.72, 50.8), (45.72, 40.64), (55.88, 40.64))
S.label("MAINS_L", 55.88, 40.64)
S.w((38.1, 60.96), (38.1, 78.74), (45.72, 78.74))
S.label("MAINS_N", 45.72, 78.74)

# --- B: low-voltage supply --------------------------------------------------------
S.box(86.36, 22.86, 226.06, 86.36, "LOW-VOLTAGE SUPPLY",
      "12 VAC  >  bridge  >  V_RAW (relay, buzzer)  >  78L05  >  +5V  >  diode  >  VDD, with a Ni-MH backup cell")
S.place("BD1", 99.06, 55.88, fld=("R", 3.81, -8.89))
S.w(("T1", "4"), (88.9, 50.8), (88.9, 43.18), (99.06, 43.18), ("BD1", "3"))
S.w(("T1", "3"), (88.9, 60.96), (88.9, 68.58), (99.06, 68.58), ("BD1", "4"))
S.w(("BD1", "2"), (91.44, 55.88), (91.44, 58.42))
S.power("GND", 91.44, 58.42)
S.w(("BD1", "1"), (124.46, 55.88))
S.place("R7", 114.3, 63.5, rot=180, fld=("R", 2.54, 0), show_value=False)
S.w((114.3, 55.88), ("R7", "2"))
S.power("GND", *S.P("R7", "1"))
S.place("E3", 124.46, 63.5, fld=("R", 2.54, -1.27), show_value=False)
S.w((124.46, 55.88), ("E3", "1"))
S.power("GND", *S.P("E3", "2"))
S.w((124.46, 55.88), (124.46, 45.72), (129.54, 45.72))
S.flag(124.46, 45.72, net="V_RAW")
S.label("V_RAW", 129.54, 45.72)
S.place("U2", 142.24, 55.88, fld=("C", 0, -10.16))
S.w((124.46, 55.88), ("U2", "3"))
S.power("GND", *S.P("U2", "2"))
S.place("C1", 132.08, 63.5, fld=("R", 2.54, -1.27), show_value=False)
S.w((132.08, 55.88), ("C1", "1"))
S.power("GND", *S.P("C1", "2"))
S.w(("U2", "1"), (157.48, 55.88))
S.w((157.48, 55.88), (157.48, 50.8))
S.power("+5V", 157.48, 50.8)
S.place("D4", 167.64, 55.88, rot=180, fld=("C", 0, -7.62))
S.w((157.48, 55.88), ("D4", "2"))
S.place("E5", 177.8, 63.5, fld=("R", 2.54, -1.27))
S.w(("D4", "1"), (177.8, 55.88), ("E5", "1"))
S.power("GND", *S.P("E5", "2"))
S.w((177.8, 55.88), (177.8, 50.8))
S.power("VDD", 177.8, 50.8)
S.place("R1", 190.5, 55.88, rot=90, fld=("C", 0, -7.62))
S.w((177.8, 55.88), ("R1", "1"))
S.place("BT1", 203.2, 63.5, fld=("R", 2.54, -1.27))
S.w(("R1", "2"), (203.2, 55.88), ("BT1", "1"))
S.power("GND", *S.P("BT1", "2"))
S.label("BAT+", 196.85, 55.88)

# --- C: board-to-board joint --------------------------------------------------------
S.box(228.6, 22.86, 405.13, 86.36, "TO THE DISPLAY BOARD",
      "J10: 7-pin right-angle header to the display board. P1, P2: unfitted 3-pin footprints (P1 on V_RAW copper, P2 on VDD)")
S.place("J10", 259.08, 55.88, fld=("R", 13.97, -7.62))
for num, net, shape in [("2", "RELAY", "input"), ("3", "NTC_SENSE", "output"), ("4", "BUZZER", "input"), ("5", "HDR5", "bidirectional"), ("6", "HDR6", "bidirectional")]:
    x, y = S.P("J10", num)
    S.w((x, y), (241.3, y))
    S.glabel(net, 241.3, y, "L", shape)
S.w(("J10", "1"), (246.38, 48.26), (246.38, 40.64))
S.power("VDD", 246.38, 40.64)
S.flag(251.46, 48.26, net="VDD")
S.w(("J10", "7"), (246.38, 63.5), (246.38, 68.58))
S.power("GND", 246.38, 68.58)
S.flag(251.46, 63.5, down=True, net="GND")
for i, s in enumerate(["+", "R", "N", "B", "(no label)", "(no label)", "G"]):
    S.text(s, 262.89, 48.26 + G * i, 1.27, just="left")
S.text("silkscreen", 262.89, 44.45, 1.0, italic=True, just="left")
for ref, x in (("P1", 299.72), ("P2", 337.82)):
    S.place(ref, x, 55.88, fld=("R", 3.81, -2.54))
    jx = x - 10.16
    for n in ("1", "2", "3"):
        S.w((ref, n), (jx, S.P(ref, n)[1]))
    S.w((jx, 53.34), (jx, 58.42))
    S.w((jx, 53.34), (jx, 45.72))
    if ref == "P1":
        S.w((jx, 45.72), (jx + 5.08, 45.72))
        S.label("V_RAW", jx + 5.08, 45.72)
    else:
        S.power("VDD", jx, 45.72)

# --- D: relay driver and fan output ------------------------------------------------
S.box(15.24, 93.98, 152.4, 180.34, "RELAY DRIVER AND FAN OUTPUT",
      "MCU RELAY pin > Q3 > K1 coil (12 V). K1 switches the live to P4: four 110 VAC fans in parallel, about 0.8 A")
S.place("K1", 68.58, 129.54, mirror="x", fld=("R", 10.16, -2.54))
S.place("Q3", 60.96, 157.48, fld=("R", 6.35, -2.54))
S.place("R4", 45.72, 157.48, rot=90, fld=("C", 0, -7.62))
S.place("D5", 50.8, 129.54, rot=270, fld=("L", -2.54, -1.27))
S.w(("R4", "1"), (30.48, 157.48))
S.glabel("RELAY", 30.48, 157.48, "L", "input")
S.w(("R4", "2"), ("Q3", "1"))
S.power("GND", *S.P("Q3", "2"))
S.w(("Q3", "3"), ("K1", "5"))
S.w(("D5", "2"), (50.8, 144.78), (63.5, 144.78))
S.place("JP3", 57.15, 116.84, fld=("C", 0, -3.81))
S.w(("D5", "1"), (50.8, 116.84), ("JP3", "1"))
S.w(("JP3", "2"), (63.5, 116.84), ("K1", "2"))
S.place("JP2", 35.56, 109.22, fld=("C", 0, -3.81))
S.w(("JP2", "2"), (63.5, 109.22), (63.5, 116.84))
S.w((63.5, 109.22), (71.12, 109.22))
S.label("V_RAW", 71.12, 109.22)
S.w((50.8, 116.84), (45.72, 116.84))
S.label("V_RAW", 45.72, 116.84, "L")
S.w(("JP2", "1"), (25.4, 109.22))
S.label("V_RAW", 25.4, 109.22, "L")
S.text("JP2, JP3: wire links on the\ncomponent side (photos 9, 10)", 20.32, 121.92, 1.27, just="left")
S.w(("K1", "3"), (73.66, 142.24), (88.9, 142.24))
S.label("MAINS_L", 88.9, 142.24)
S.place("P4", 116.84, 114.3, fld=("R", 2.54, -3.81))
S.w(("K1", "1"), (73.66, 116.84), ("P4", "2"))
S.w(("P4", "1"), (101.6, 114.3))
S.label("MAINS_N", 101.6, 114.3, "L")
S.text("Contact 10 A 250 VAC.\nCOM sits inside a routed\nisolation slot (photo 9).", 78.74, 160.02, 1.27)

# --- E: buzzer driver -------------------------------------------------------------
S.box(157.48, 93.98, 243.84, 180.34, "BUZZER DRIVER", "MCU BUZZER pin > Q4 > buzzer from V_RAW")
S.place("BZ1", 205.74, 121.92, rot=90, fld=("R", 7.62, -3.81))
S.place("Q4", 205.74, 142.24, fld=("R", 6.35, -2.54))
S.place("R5", 187.96, 142.24, rot=90, fld=("C", 0, -7.62))
S.w(("BZ1", "2"), ("Q4", "3"))
S.power("GND", *S.P("Q4", "2"))
S.w(("R5", "2"), ("Q4", "1"))
S.w(("R5", "1"), (172.72, 142.24))
S.glabel("BUZZER", 172.72, 142.24, "L", "input")
S.w(("BZ1", "1"), (203.2, 129.54), (193.04, 129.54))
S.label("V_RAW", 193.04, 129.54, "L")

# --- F: temperature sensor input ---------------------------------------------------
S.box(248.92, 93.98, 405.13, 180.34, "TEMPERATURE SENSOR INPUT",
      "P3: probe on red/blue wires. The R103/R104 divider into the ADC is on the display board")
S.place("P3", 264.16, 124.46, mirror=True, fld=("C", 0, 7.62))
S.place("R6", 281.94, 124.46, rot=90, fld=("C", 0, -7.62))
S.place("JP1", 297.18, 124.46, fld=("C", 0, -7.62))
S.place("C4", 299.72, 147.32, fld=("R", 2.54, -1.27))
S.w(("P3", "1"), ("R6", "1"))
S.w(("R6", "2"), ("JP1", "1"))
S.w((288.29, 124.46), (288.29, 116.84))
S.power("VDD", 288.29, 116.84)
S.w(("JP1", "2"), (314.96, 124.46), (314.96, 116.84))
S.power("VDD", 314.96, 116.84)
S.w((276.86, 124.46), (276.86, 139.7), (332.74, 139.7))
S.glabel("NTC_SENSE", 332.74, 139.7, "R", "output")
S.w((299.72, 139.7), ("C4", "1"))
S.w(("P3", "2"), (274.32, 127.0), (274.32, 132.08))
S.power("GND", 274.32, 132.08)
S.power("GND", *S.P("C4", "2"))
S.text("Traced on photo 9: R6 (marked 101, 100 ohm) feeds the probe from\nVDD through wire link JP1. That is low for a 10k NTC, so the\nmarking or the probe type may differ: check with a meter.\nA GND track loops round the P3 sensor pad and under R6.", 254.0, 162.56, 1.27, just="left")

# --- notes ------------------------------------------------------------------------
S.text("NOTES", 15.24, 189.23, 1.778, True)
S.text("1. Board: LF5390B 1405 V1.0 20150302 (\"Laifa ELECTRON\"). Photos are numbered in album order, oldest first.\n"
       "2. P5 is the mains input: T1's primary is wired across it (photo 9).\n"
       "3. Which P5 wire is live is not marked; L and N names are inferred. The supply is 110 VAC.\n"
       "4. BD1 sits directly on T1's secondary pins. Which BD1 DC lead is + was not read.\n"
       "5. The clear part at the board corner sealed with blue glue is BT1's top lead, not an LED.\n"
       "6. Footprints: pad positions measured on photo 9 (see tools/pcb_data.py); custom ones are named fan-controller:LF5390B_*.\n"
       "7. " + LEGEND.split("\n")[0], 15.24, 193.04, 1.27)

# ===========================================================================
# DISPLAY BOARD
# ===========================================================================
Dd = Sheet("display", "display.kicad_sch", "LF5390B fan controller: display board", 3,
           ["Only the top side can be photographed (the boards are soldered together); nets not traced on photos 27, 28 and 32 are inferred.",
            "U101 is unmarked; best guess Sino Wealth SH79F3283 (see README).", TB_COMMON])
Dd.box(15.24, 58.42, 405.13, 200.66, "DISPLAY BOARD (FRONT PANEL)",
       "Underside can't be photographed (soldered to the power board): LCD, backlight and probe nets traced on top; the rest inferred")
MX, MY = 200.66, 127.0
Dd.place("U101", MX, MY, fld=("C", 0, -38.1))
# supply
Dd.w(("U101", U_NUM["VDD"]), (172.72, 99.06), (172.72, 93.98))
Dd.power("VDD", 172.72, 93.98)
Dd.w(("U101", U_NUM["GND"]), (172.72, 152.4), (172.72, 157.48))
Dd.power("GND", 172.72, 157.48)
# NTC divider into the ADC
Dd.place("R103", 139.7, 104.14, rot=90, fld=("C", 0, -7.62))
Dd.place("R104", 149.86, 107.95, fld=("R", 2.54, 0))
Dd.w(("R103", "2"), (149.86, 104.14), ("U101", U_NUM["ADC_NTC"]))
Dd.power("GND", *Dd.P("R104", "2"))
Dd.w(("R103", "1"), (127.0, 104.14))
Dd.glabel("NTC_SENSE", 127.0, 104.14, "L", "input")
Dd.text("Probe divider: R103 from NTC_SENSE and R104 to GND\nmeet at the ADC pin (pads traced on photos 27, 28).", 116.84, 83.82, 1.27)
# keys
for i in range(4):
    x, y = Dd.P("U101", U_NUM[f"KEY{i + 1}"])
    Dd.w((x, y), (172.72, y))
    Dd.label(f"KEY{i + 1}", 172.72, y, "L")
for i in range(4):
    ref = f"SW10{i + 1}"
    y = 116.84 + 15.24 * i
    Dd.place(ref, 93.98, y, mirror=True, fld=("C", 0, -8.89))
    Dd.w((ref, "1"), (109.22, y))
    Dd.label(f"KEY{i + 1}", 109.22, y)
    Dd.w((ref, "2"), (83.82, y), (83.82, y + 2.54))
    Dd.power("GND", 83.82, y + 2.54)
Dd.text("FRONT-PANEL BUTTONS", 78.74, 99.06, 1.524, True)
# ISP header
Dd.place("J101", 157.48, 139.7, mirror=True, fld=("L", -8.89, -12.7))
for n, k in (("2", "ISP_S"), ("3", "ISP_O"), ("4", "ISP_I"), ("5", "ISP_K")):
    Dd.w(("J101", n), ("U101", U_NUM[k]))
Dd.w(("J101", "1"), (167.64, 134.62), (167.64, 129.54))
Dd.power("VDD", 167.64, 129.54)
Dd.w(("J101", "6"), (167.64, 147.32), (167.64, 149.86))
Dd.power("GND", 167.64, 149.86)
for i, s in enumerate(["V", "S", "O", "I", "K", "G"]):
    Dd.text(s, 153.67, 134.62 + G * i, 1.27, just="right")
Dd.text("ISP / debug header: silkscreen G K I O S V,\nV is the square pad. Matches Sino Wealth's\n4-wire debug port (TCK, TDI, TDO, TMS).", 116.84, 160.02, 1.27)
# outputs to the power board
for net in ("RELAY", "BUZZER", "HDR5", "HDR6"):
    x, y = Dd.P("U101", U_NUM[net])
    Dd.w((x, y), (233.68, y))
    Dd.glabel(net, 233.68, y, "R", "output" if net in ("RELAY", "BUZZER") else "bidirectional")
# backlight
Dd.place("R101", 259.08, 99.06, rot=270, fld=("C", 0, -7.62))
Dd.place("Q101", 274.32, 99.06, fld=("R", 6.35, 2.54))
Dd.place("D101", 276.86, 74.93, rot=90, fld=("R", 3.81, -2.54))
Dd.place("R102", 276.86, 86.36, fld=("R", 2.54, -2.54))
Dd.w(("U101", U_NUM["BL_CTRL"]), ("R101", "2"))
Dd.w(("R101", "1"), ("Q101", "1"))
Dd.power("GND", *Dd.P("Q101", "2"))
Dd.w(("Q101", "3"), ("R102", "2"))
Dd.w(("R102", "1"), ("D101", "1"))
Dd.power("VDD", *Dd.P("D101", "2"))
Dd.text("LCD BACKLIGHT (traced on photo 27)", 289.56, 71.12, 1.524, True)
# LCD
Dd.place("DS101", 256.54, 134.62, fld=("R", 7.62, -17.78))
for i in range(1, 16):
    Dd.w(("U101", U_NUM[f"LCD{i}"]), ("DS101", str(i)))
Dd.text("15 direct lines, each traced on the top copper\n(photo 32): COM1-4, P3.4-P3.7 (COM5-8 or SEG25-28)\nand SEG12-18. Glass silkscreen shows JET, CLOCK\nand digit outlines (photo 44).", 264.16, 157.48, 1.27)
# decoupling
Dd.text("SUPPLY DECOUPLING", 297.18, 116.84, 1.524, True)
for ref, x in (("C102", 307.34), ("C101", 332.74)):
    Dd.place(ref, x, 134.62, fld=("R", 2.54, -1.27))
    Dd.power("VDD", *Dd.P(ref, "1"))
    Dd.power("GND", *Dd.P(ref, "2"))
# 32 kHz crystal and the C3 pair (inferred: two plated holes beside C3, photo 31)
for net in ("XTALX1", "XTALX2"):
    x, y = Dd.P("U101", U_NUM[net])
    Dd.w((x, y), (180.34, y))
    Dd.label(net, 180.34, y, "L")
Dd.text("WATCH CRYSTAL (INFERRED)", 355.6, 106.68, 1.524, True)
Dd.place("Y101", 370.84, 124.46, fld=("C", 0, -8.89))
Dd.place("C103", 360.68, 132.08, fld=("L", -8.89, 0))
Dd.place("C104", 381.0, 132.08, fld=("R", 2.54, 0))
Dd.w(("Y101", "1"), (360.68, 124.46), ("C103", "1"))
Dd.w(("Y101", "2"), (381.0, 124.46), ("C104", "1"))
Dd.label("XTALX1", 360.68, 124.46)
Dd.label("XTALX2", 381.0, 124.46)
for ref in ("C103", "C104"):
    Dd.power("GND", *Dd.P(ref, "2"))
Dd.text("C103 and C104 are the two parts in the C3\noutline; Y101's two holes sit beside them with\nno part on top, so the crystal is assumed to\nbe on the underside (photo 31).", 355.6, 144.78, 1.27)
Dd.text("U101: unmarked 44-lead QFP. Best guess Sino Wealth SH79F3283 (8051 with LCD driver), moderate confidence:\n"
        "the ISP header letters match its 4-wire debug port (TCK P1.3, TDI P1.2, TDO P1.0, TMS P1.1), it comes in LQFP-44,\n"
        "drives segment LCDs directly and has a 12-bit ADC. Pin 1 is at the corner with the package dimple (photo 32); the traced LCD and via pins fit its LQFP-44\npinout; the ports for the relay, backlight, keys, ADC and J10 pads 5 and 6 are placeholders (see tools/netlist_data.py).",
        116.84, 176.53, 1.27)

# --- net names on the drawn wires (so KiCad's netlist uses the documented names) ---
for name, x, y in (("AC1", 91.44, 43.18), ("AC2", 91.44, 68.58), ("FAN_L_SW", 78.74, 116.84),
                   ("RLY_DRV", 52.07, 144.78), ("BUZ_N", 208.28, 130.81)):
    S.label(name, x, y)
Dd.label("BL_CTRL", 240.03, 99.06)
for k in ("ISP_S", "ISP_O", "ISP_I", "ISP_K"):
    Dd.label(k, 165.1, Dd.P("U101", U_NUM[k])[1])
for i in range(1, 16):
    Dd.label(f"LCD{i}", 227.33, Dd.P("U101", U_NUM[f"LCD{i}"])[1])

# ===========================================================================
# connectivity check against netlist_data
# ===========================================================================
SHEETS = [S, Dd]


def check():
    parent = {}

    def find_(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent.setdefault(parent[a], parent[a])
            a = parent[a]
        return a

    def union(a, b):
        parent[find_(a)] = find_(b)

    for sh in SHEETS:
        segs = sh.segs
        for x1, y1, x2, y2 in segs:
            union((sh.key, x1, y1), (sh.key, x2, y2))
        for x, y, kind, name in sh.conn:
            node = (sh.key, x, y)
            find_(node)
            if kind == "pin":
                union(("pin",) + name, node)
            elif kind == "label":
                union(("label", sh.key, name), node)
            elif kind in ("glabel", "power"):
                union(("net", name), node)
            # flags: just attach to point
        for x, y, kind, name in sh.conn:
            touched = any(on_seg(x, y, *s) for s in segs) or sum(1 for c in sh.conn if (c[0], c[1]) == (x, y)) > 1
            if not touched and kind != "pin":
                raise SystemExit(f"{sh.key}: {kind} {name} at {(x, y)} touches nothing")
    placed = {k[0] for sh in SHEETS for k in sh.pinpos}
    if placed != set(PARTS):
        raise SystemExit(f"parts not placed: {sorted(set(PARTS) - placed)}")
    groups = {}
    for p in D.P:
        for num, net in p["pins"].items():
            if net is not None:
                groups.setdefault(net, set()).add(find_(("pin", p["ref"], num)))
    root_of = {}
    for net, roots in groups.items():
        if len(roots) != 1:
            raise SystemExit(f"net {net} is split into {len(roots)} pieces")
        r = next(iter(roots))
        if r in root_of:
            raise SystemExit(f"nets {net} and {root_of[r]} are shorted")
        root_of[r] = net
    # every label / power symbol / flag must sit on the net it names
    for sh in SHEETS:
        for x, y, kind, name in sh.conn:
            if kind in ("label", "glabel", "power", "flag"):
                r = find_((sh.key, x, y))
                if root_of.get(r) != name:
                    raise SystemExit(f"{sh.key}: {kind} {name} at {(x, y)} is on net {root_of.get(r)}")
    # unconnected pins
    for p in D.P:
        for num in p["pins"]:
            if p["pins"][num] is None:
                continue
            r = find_(("pin", p["ref"], num))
            members = [k for k, v in parent.items() if find_(k) == r and k[0] == "pin"]
            if len(members) < 2 and p["pins"][num] not in ("GND", "VDD", "+5V"):
                raise SystemExit(f"{p['ref']}.{num} is the only pin on {p['pins'][num]}")


for sh in SHEETS:
    sh.final = sh.finish()
check()

# ===========================================================================
# write files
# ===========================================================================


def lib_block(used):
    out = []
    for lib_id, sym in sorted(used.items()):
        s = list(sym)
        s[1] = q(lib_id)
        out.append(dump(s, 2))
    return out


def title_block(title, rev, comments):
    c = " ".join(f"(comment {i + 1} {q(t)})" for i, t in enumerate(comments))
    return f'(title_block (title {q(title)}) (date "2026-12-21") (rev {q(rev)}) (company "Tim \'mithro\' Ansell") {c})'


HEADER = ["(kicad_sch", "(version 20250114)", '(generator "eeschema")', '(generator_version "9.0")']
for sh in SHEETS:
    doc = HEADER + [f"(uuid {q(sh.uuid)})", '(paper "A3")', title_block(sh.title, "F", sh.comments),
                    "(lib_symbols", *lib_block(sh.used), ")", *sh.final, "(embedded_fonts no)", ")"]
    open(os.path.join(OUT, sh.fname), "w").write("\n".join(doc) + "\n")

# root sheet
R = Sheet("root", PROJECT + ".kicad_sch", "LF5390B temperature-controlled fan controller", 1, [])
R.text("LF5390B TEMPERATURE-CONTROLLED FAN CONTROLLER", 25.4, 25.4, 3.0, True)
R.text("Reverse-engineered from photos of the board, 20 Dec 2026. Runs from 110 VAC mains.", 25.4, 31.75, 1.524)


def sheet_sym(sh, x, y, w, h, blurb):
    R.body.append(
        f'(sheet (at {f(x)} {f(y)}) (size {f(w)} {f(h)}) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) '
        f'(stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000)) (uuid {q(sh.uuid)}) '
        f'(property "Sheetname" {q(sh.title.split(": ")[1].capitalize())} (at {f(x)} {f(y - 0.7)} 0) (effects (font (size 1.524 1.524)) (justify left bottom))) '
        f'(property "Sheetfile" {q(sh.fname)} (at {f(x)} {f(y + h + 0.6)} 0) (effects (font (size 1.27 1.27)) (justify left top))) '
        f'(instances (project {q(PROJECT)} (path {q("/" + ROOT_UUID)} (page {q(str(sh.page))})))))')
    R.text(blurb, x + 2.54, y + 2.54, 1.524)


sheet_sym(S, 25.4, 50.8, 127.0, 38.1,
          "Mains in (P5, 110 VAC) and fan output (P4) switched by relay K1.\nTransformer T1 12 VAC, bridge BD1, V_RAW for the relay and buzzer,\n78L05 regulator U2, diode D4, VDD with a Ni-MH backup cell BT1.\nRelay driver Q3, buzzer driver Q4, temperature probe input P3.\n\n"
          "Traced from photo 9 (solder side) and photo 10 (component side).")
sheet_sym(Dd, 177.8, 50.8, 127.0, 38.1,
          "Microcontroller U101 (unmarked LQFP-44,\nprobably Sino Wealth SH79F3283), 15-pin segment LCD DS101,\nfour buttons (CLOCK SET, TEMP SET, UP, DOWN), ISP header J101\n(G K I O S V), probe divider R103/R104, backlight D101/R102/Q101.\n\n"
          "Only the top side was photographed: nets not traced on photo 27 are inferred.")
R.text("The boards are joined by J10, a 7-pad right-angle solder joint (silkscreen + R N B _ _ G),\n"
       "and stands on spacers; P1 and P2 are unfitted. The signals between the sheets use global labels:\n"
       "RELAY, BUZZER, NTC_SENSE, HDR5, HDR6, plus the VDD and GND power nets.", 25.4, 106.68, 1.524)
R.text("HOW IT WORKS", 25.4, 125.73, 1.778, True)
R.text("The MCU reads the probe through the NTC_SENSE divider and compares it with the set temperature.\n"
       "When it is too warm it drives RELAY high: Q3 pulls the 12 V relay coil low and K1 connects the live\n"
       "to the fan terminal P4. BUZZER sounds the beeper through Q4. The clock keeps time on the backup cell.", 25.4, 129.54, 1.524)
R.text("LEGEND", 25.4, 148.59, 1.778, True)
R.text(LEGEND + "\nSee README.md for the MCU identification, the header pin tables and the photos that would settle open questions.",
       25.4, 152.4, 1.524)
root = HEADER + [f"(uuid {q(ROOT_UUID)})", '(paper "A3")',
                 title_block("LF5390B fan controller: overview", "F",
                             ["Sheet 2: power board. Sheet 3: display board.", TB_COMMON]),
                 "(lib_symbols)", *R.body, '(sheet_instances (path "/" (page "1")))', "(embedded_fonts no)", ")"]
open(os.path.join(OUT, PROJECT + ".kicad_sch"), "w").write("\n".join(root) + "\n")

# project symbol library
lib = ['(kicad_symbol_lib (version 20241209) (generator "fan-controller-gen") (generator_version "9.0")']
for nm, s in CUSTOM.items():
    lib.append(dump(s, 1))
lib.append(")")
open(os.path.join(OUT, f"{PROJECT}.kicad_sym"), "w").write("\n".join(lib) + "\n")

# ---------------------------------------------------------------------------
# docs/netlist.md
# ---------------------------------------------------------------------------
members = {}
for p in D.P:
    for num, net in p["pins"].items():
        if net is not None:
            members.setdefault(net, []).append(f'{p["ref"]}.{num}')


def natkey(n):
    return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', n)]


md = ["# Netlist and parts (generated by tools/gen_schematic.py)", "",
      "Confidence: **Traced** = copper followed in a photo; **Partly traced** = some members followed, the rest inferred; "
      "**Inferred** = from layout, part type or common practice; **Unknown** = seen but not followed.", "",
      "Transistor pins: 1 = base, 2 = emitter, 3 = collector (SOT-23 order).", "",
      "## Nets", "", "| Net | Confidence | Members | How it was established |", "|---|---|---|---|"]
for net in sorted(members, key=natkey):
    conf, how = D.NETS.get(net, ("?", ""))
    md.append(f"| {net} | {conf} | {', '.join(sorted(set(members[net]), key=natkey))} | {how} |")
md += ["", "## Parts", "", "| Ref | Board | Silkscreen | Value / marking | Footprint (best match) | Evidence | Source | Photos | Notes |",
       "|---|---|---|---|---|---|---|---|---|"]
for p in D.P:
    md.append(f'| {p["ref"]} | {p["board"]} | {p["silk"]} | {p["value"]} | {FOOTPRINTS.get(p["ref"], "").split(":")[-1]} | {p.get("tag", "")} | {p["source"]} | {p["photos"]} | {p["notes"]} |')
os.makedirs(os.path.join(OUT, "docs"), exist_ok=True)
open(os.path.join(OUT, "docs", "netlist.md"), "w").write("\n".join(md) + "\n")
undeclared = set(members) - set(D.NETS) - set(D.POWER_SYMS)
if undeclared:
    raise SystemExit(f"nets without a confidence entry: {sorted(undeclared)}")
print("ok", len(D.P), "parts", len(members), "nets")
