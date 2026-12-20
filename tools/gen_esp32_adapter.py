# SPDX-License-Identifier: Apache-2.0
"""Draw adapter/esp32-adapter.kicad_sch: an ESP32 adapter for the fan controller's ISP header.

The adapter does three jobs (see docs/esp32-adapter.md):
  1. talks to U101's debug port through J101 (G K I O S V), as sinodude-serial or the gashtaan
     dumper do, but from an ESP32 at 3.3 V;
  2. switches and discharges the target's VDD for the power-up entry sequence;
  3. brings out a level-shifted UART for U101's free EUART0 leads (pins 35 and 36).
Nothing here has been built. Every connection is drawn with a short stub and a net label.

usage: python3 -I tools/gen_esp32_adapter.py <kicad symbol dir> <repo dir>
"""
import copy
import hashlib
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp import parse, dump, find, unq  # noqa: E402

LIBDIR, REPO = sys.argv[1], sys.argv[2]
OUT = os.path.join(REPO, "adapter")
PROJECT = "esp32-adapter"
_lib = {}
_n = [0]


def nuid():
    _n[0] += 1
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{PROJECT}/{_n[0]}"))


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def f(v):
    v = round(v, 4)
    return ("%.4f" % v).rstrip("0").rstrip(".") if v != 0 else "0"


def libsym(lib, name):
    if lib not in _lib:
        _lib[lib] = parse(open(os.path.join(LIBDIR, lib + ".kicad_sym")).read())[0]
    syms = {unq(s[1]): s for s in find(_lib[lib], "symbol")}
    s = syms[name]
    ext = find(s, "extends")
    if not ext:
        return s
    # flatten a derived symbol: the base's graphics and pins under the derived name and properties
    base = copy.deepcopy(libsym(lib, unq(ext[0][1])))
    bname = unq(base[1])
    props = {unq(p[1]): p for p in find(s, "property")}
    out = [base[0], q(name)]
    for e in base[2:]:
        if isinstance(e, list) and e[0] == "property" and unq(e[1]) in props:
            out.append(props[unq(e[1])])
        elif isinstance(e, list) and e[0] == "symbol":
            e = list(e)
            e[1] = q(unq(e[1]).replace(bname, name, 1))
            out.append(e)
        else:
            out.append(e)
    return out


def pins_of(sym):
    out = {}

    def walk(x):
        for e in x:
            if isinstance(e, list):
                if e and e[0] == "pin":
                    at = find(e, "at")[0]
                    out[unq(find(e, "number")[0][1])] = (unq(find(e, "name")[0][1]), float(at[1]), float(at[2]), float(at[3]), e[1])
                else:
                    walk(e)
    walk(sym)
    return out


USED, BODY, NPWR = {}, [], [0]
PINS = {}   # (ref, num) -> net


def place(ref, lib, name, x, y, value, nets, rot=0, fp="", fld=(2.54, -2.54), note=""):
    """Place a symbol and give every listed pin a 2.54 mm stub with a label or power symbol;
    unlisted pins get a no-connect flag."""
    sym = libsym(lib, name)
    USED[f"{lib}:{name}"] = sym
    pins = pins_of(sym)
    byname = {}
    for num, (pname, *_r) in pins.items():
        byname.setdefault(pname, []).append(num)
    want = {}
    for k, net in nets.items():
        for num in (byname.get(k) or [k]):
            if num not in pins:
                raise SystemExit(f"{ref}: no pin {k}")
            want[num] = net
    import math
    for num, (pname, px, py, ang, kind) in pins.items():
        c, s = round(math.cos(math.radians(rot))), round(math.sin(math.radians(rot)))
        lx, ly = px * c - py * s, px * s + py * c
        X, Y = x + lx, y - ly
        out = (ang + rot + 180) % 360
        dx, dy = {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}[round(out) % 360]
        net = want.get(num)
        if net is None:
            BODY.append(f'(no_connect (at {f(X)} {f(Y)}) (uuid {q(nuid())}))')
            continue
        bare = net.startswith("~")
        net = net.lstrip("~")
        PINS[(ref, num)] = net
        ex, ey = X + dx * 2.54, Y + dy * 2.54
        BODY.append(f'(wire (pts (xy {f(X)} {f(Y)}) (xy {f(ex)} {f(ey)})) (stroke (width 0) (type default)) (uuid {q(nuid())}))')
        if bare:
            continue
        if net in ("+3V3", "GND"):
            power(net, ex, ey, dx, dy)
        else:
            a = {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}[(dx, dy)]
            just = "left bottom" if a in (0, 90) else "right bottom"
            BODY.append(f'(label {q(net)} (at {f(ex)} {f(ey)} {a}) (effects (font (size 1.27 1.27)) (justify {just})) (uuid {q(nuid())}))')
    props = [("Reference", ref, False), ("Value", value, False), ("Footprint", fp, True), ("Datasheet", "", True), ("Notes", note, True)]
    pl = []
    yy = y + fld[1]
    for k, v, hide in props:
        h = " (hide yes)" if hide else ""
        pl.append(f'(property {q(k)} {q(v)} (at {f(x + fld[0])} {f(yy)} {rot % 180}) (effects (font (size 1.27 1.27)) (justify left){h}))')
        if not hide:
            yy += 2.54
    pin_lines = " ".join(f'(pin {q(n)} (uuid {q(nuid())}))' for n in pins)
    BODY.append(f'(symbol (lib_id {q(lib + ":" + name)}) (at {f(x)} {f(y)} {rot}) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid {q(nuid())}) '
                + " ".join(pl) + " " + pin_lines +
                f' (instances (project {q(PROJECT)} (path {q("/" + ROOT)} (reference {q(ref)}) (unit 1)))))')


def power(net, x, y, dx=0, dy=0):
    name = net
    USED[f"power:{name}"] = libsym("power", name)
    NPWR[0] += 1
    rot = 0
    if net == "GND":
        rot = {(0, 1): 0, (0, -1): 180, (1, 0): 90, (-1, 0): 270}.get((dx, dy), 0)
    else:
        rot = {(0, -1): 0, (0, 1): 180, (1, 0): 270, (-1, 0): 90}.get((dx, dy), 0)
    BODY.append(f'(symbol (lib_id {q("power:" + name)}) (at {f(x)} {f(y)} {rot}) (unit 1) (exclude_from_sim no) (in_bom no) (on_board no) (dnp no) (uuid {q(nuid())}) '
                f'(property "Reference" "#PWR{NPWR[0]:02d}" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
                f'(property "Value" {q(net)} (at {f(x)} {f(y + (3.81 if net == "GND" else -3.81))} 0) (effects (font (size 1.27 1.27)))) '
                f'(property "Footprint" "" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
                f'(property "Datasheet" "" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
                f'(pin "1" (uuid {q(nuid())})) (instances (project {q(PROJECT)} (path {q("/" + ROOT)} (reference "#PWR{NPWR[0]:02d}") (unit 1)))))')


def flag(net, x, y):
    USED["power:PWR_FLAG"] = libsym("power", "PWR_FLAG")
    NPWR[0] += 1
    BODY.append(f'(symbol (lib_id "power:PWR_FLAG") (at {f(x)} {f(y)} 0) (unit 1) (exclude_from_sim no) (in_bom no) (on_board no) (dnp no) (uuid {q(nuid())}) '
                f'(property "Reference" "#FLG{NPWR[0]:02d}" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
                f'(property "Value" "PWR_FLAG" (at {f(x)} {f(y - 3.81)} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
                f'(property "Footprint" "" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
                f'(property "Datasheet" "" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
                f'(pin "1" (uuid {q(nuid())})) (instances (project {q(PROJECT)} (path {q("/" + ROOT)} (reference "#FLG{NPWR[0]:02d}") (unit 1)))))')
    BODY.append(f'(wire (pts (xy {f(x)} {f(y)}) (xy {f(x)} {f(y + 2.54)})) (stroke (width 0) (type default)) (uuid {q(nuid())}))')
    if net in ("+3V3", "GND"):
        power(net, x, y + 2.54, 0, 1)
    else:
        BODY.append(f'(label {q(net)} (at {f(x)} {f(y + 2.54)} 0) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid {q(nuid())}))')


def text(s, x, y, size=1.27, bold=False):
    b = " (bold yes)" if bold else ""
    BODY.append(f'(text {q(s)} (exclude_from_sim no) (at {f(x)} {f(y)} 0) (effects (font (size {size} {size}){b}) (justify left top)) (uuid {q(nuid())}))')


def box(x1, y1, x2, y2, title, sub=""):
    BODY.append(f'(rectangle (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) (stroke (width 0.254) (type dash) (color 72 72 72 1)) (fill (type none)) (uuid {q(nuid())}))')
    text(title, x1 + 1.27, y1 + 1.27, 1.778, True)
    if sub:
        text(sub, x1 + 1.27, y1 + 4.064, 1.27)


ROOT = str(uuid.uuid5(uuid.NAMESPACE_URL, PROJECT + "/root"))
R_FP = "Resistor_SMD:R_0603_1608Metric"

# --- ESP32 -------------------------------------------------------------------------------
box(15.24, 15.24, 120.65, 160.02, "ESP32 (on a DevKitC-style board)",
    "USB, 3.3 V regulator, EN and BOOT circuits are on the dev board; only the pins used are wired")
place("U1", "RF_Module", "ESP32-WROOM-32E", 67.31, 88.9, "ESP32-WROOM-32E",
      {"VDD": "+3V3", "GND": "GND", "IO18": "TCK_E", "IO19": "TMS_E", "IO21": "TDI_E", "IO22": "TDO_E",
       "IO25": "VT_EN_N", "IO26": "VT_DISCH", "IO16": "U_RX", "IO17": "U_TX"},
      fp="RF_Module:ESP32-WROOM-32E", fld=(-22.86, -40.64),
      note="Pin choice avoids the strapping pins 2, 5, 12 and 15. IO22 has an internal pull-up for TDO.")
text("EN and IO0 (BOOT) are left to the dev board's own\nreset and boot circuits.", 20.32, 140.97)

# --- target power switch -----------------------------------------------------------------
box(127.0, 15.24, 279.4, 83.82, "TARGET POWER (for the debug entry sequence)",
    "IO25 low switches +3V3 to the target; IO26 high drains it so each power cycle resets U101")
place("Q1", "Transistor_FET", "AO3401A", 157.48, 43.18, "AO3401A", {"G": "VT_EN_N", "S": "+3V3", "D": "VT_SW"},
      rot=180, fld=(-15.24, -1.27), fp="Package_TO_SOT_SMD:SOT-23", note="P-channel high-side switch, as sinodude-serial uses")
place("R5", "Device", "R", 165.1, 36.83, "10k", {"1": "+3V3", "2": "~VT_EN_N"}, fp=R_FP, fld=(2.54, -1.27), note="Keeps the target off while the ESP32 boots")
place("Q2", "Transistor_FET", "2N7002", 213.36, 60.96, "2N7002", {"G": "VT_DISCH", "S": "GND", "D": "~VT_DIS_R"},
      fld=(6.35, -1.27), fp="Package_TO_SOT_SMD:SOT-23", note="Pulls the target rail down after switch-off")
place("R6", "Device", "R", 205.74, 67.31, "100k", {"1": "~VT_DISCH", "2": "GND"}, fp=R_FP, fld=(-7.62, -1.27))
place("R7", "Device", "R", 215.9, 46.99, "100", {"1": "VT_BOARD", "2": "~VT_DIS_R"}, fld=(2.54, -1.27), fp="Resistor_SMD:R_1206_3216Metric",
      note="Discharge: about 33 mA at 3.3 V into the board's 470 uF C102")
place("JP1", "Jumper", "Jumper_2_Open", 193.04, 30.48, "fit to power the board", {"1": "VT_SW", "2": "VT_BOARD"},
      fp="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", fld=(-5.08, -6.35),
      note="Open whenever the board runs from mains, or Q1's body diode feeds the board's VDD into the ESP32's 3.3 V")
text("Fit JP1 only with mains unplugged and BT1 removed.\nWith JP1 open the adapter only listens: the UART\nlevel shifter takes its high side from the board.", 228.6, 40.64)

# --- debug header ------------------------------------------------------------------------
box(127.0, 88.9, 279.4, 160.02, "DEBUG PORT TO J101 (G K I O S V)",
    "Series resistors limit current if either side is driven the wrong way")
for i, (ref, a, b, y) in enumerate((("R1", "TCK_E", "TCK", 104.14), ("R2", "TMS_E", "TMS", 114.3),
                                     ("R3", "TDI_E", "TDI", 124.46), ("R4", "TDO_E", "TDO", 134.62))):
    place(ref, "Device", "R", 152.4, y, "220", {"1": a, "2": b}, rot=90, fp=R_FP, fld=(-2.54, -5.08))
place("J1", "Connector_Generic", "Conn_01x06", 233.68, 121.92, "to J101: V S O I K G",
      {"1": "VT_BOARD", "2": "TMS", "3": "TDO", "4": "TDI", "5": "TCK", "6": "GND"},
      fp="Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical", fld=(5.08, -10.16),
      note="Pin 1 = V (J101's square pad). Inferred: J101 S/O/I/K go to U101 P1.1/P1.0/P1.2/P1.3 through vias")
text("J101 pin  1 V  VDD (pin 12)\n          2 S  TMS  P1.1 (pin 28)\n          3 O  TDO  P1.0 (pin 27), also SWE\n          4 I  TDI  P1.2 (pin 29)\n          5 K  TCK  P1.3 (pin 30)\n          6 G  GND", 223.52, 135.89)

# --- UART ----------------------------------------------------------------------------------
box(15.24, 165.1, 279.4, 254.0, "UART TO U101's EUART0 (needs new firmware on U101)",
    "Two BSS138 level shifters: low side +3V3, high side the board's VDD (about 4.3 V from mains, 3.3 V from JP1)")
place("Q3", "Transistor_FET", "BSS138", 101.6, 205.74, "BSS138", {"G": "+3V3", "S": "U_RX", "D": "RXI"},
      rot=270, fp="Package_TO_SOT_SMD:SOT-23", fld=(-2.54, 6.35))
place("Q4", "Transistor_FET", "BSS138", 101.6, 233.68, "BSS138", {"G": "+3V3", "S": "U_TX", "D": "TXO"},
      rot=270, fp="Package_TO_SOT_SMD:SOT-23", fld=(-2.54, 6.35))
place("R8", "Device", "R", 76.2, 200.66, "10k", {"1": "+3V3", "2": "U_RX"}, fp=R_FP)
place("R9", "Device", "R", 76.2, 228.6, "10k", {"1": "+3V3", "2": "U_TX"}, fp=R_FP)
place("R10", "Device", "R", 127.0, 200.66, "10k", {"1": "VT_BOARD", "2": "RXI"}, fp=R_FP)
place("R11", "Device", "R", 127.0, 228.6, "10k", {"1": "VT_BOARD", "2": "TXO"}, fp=R_FP)
place("J2", "Connector_Generic", "Conn_01x03", 177.8, 215.9, "fly wires to U101",
      {"1": "TXO", "2": "RXI", "3": "GND"}, fp="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
      fld=(5.08, -7.62),
      note="1: to U101 pin 35 RXD0/P2.0. 2: to U101 pin 36 TXD0/P2.1. 3: GND. Pins 35 and 36 have no top-side track (photo 32)")
text("J2 pin 1  TXO  ->  U101 pin 35  RXD0 / P2.0 (free lead)\nJ2 pin 2  RXI  <-  U101 pin 36  TXD0 / P2.1 (free lead)\nJ2 pin 3  GND\n\n"
     "Pins 35 and 36 are the 2nd and 3rd leads from the bottom corner\non the edge facing the LCD, beside the LCD7 track (pin 38).\n"
     "Solder 0.1 mm enamelled wire to the lead toes. EUART1 (pins 37/38)\nis not usable: pin 38 drives the LCD.", 203.2, 205.74)

# --- power flags --------------------------------------------------------------------------
flag("+3V3", 30.48, 30.48)
flag("GND", 40.64, 30.48)
flag("VT_SW", 180.34, 22.86)
flag("VT_BOARD", 205.74, 22.86)

# --- write --------------------------------------------------------------------------------
lib_block = []
for lib_id, sym in sorted(USED.items()):
    s = list(sym)
    s[1] = q(lib_id)
    lib_block.append(dump(s, 2))
tb = ('(title_block (title "ESP32 adapter for the LF5390B fan controller\'s ISP header") (date "2026-12-21") (rev "A") '
      '(company "Tim \'mithro\' Ansell") (comment 1 "Not built or tested. See docs/esp32-adapter.md.") '
      '(comment 2 "Debug port per docs/sinowealth-debug-protocol.md; UART needs new firmware on U101."))')
doc = ["(kicad_sch", "(version 20250114)", '(generator "eeschema")', '(generator_version "9.0")', f"(uuid {q(ROOT)})",
       '(paper "A3")', tb, "(lib_symbols", *lib_block, ")", *BODY, "(embedded_fonts no)", ")"]
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, PROJECT + ".kicad_sch"), "w").write("\n".join(doc) + "\n")
open(os.path.join(OUT, PROJECT + ".kicad_pro"), "w").write('{\n  "meta": {"filename": "%s.kicad_pro", "version": 3},\n  "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},\n  "sheets": [], "text_variables": {}\n}\n' % PROJECT)
nets = {}
for (ref, num), net in PINS.items():
    nets.setdefault(net, []).append(f"{ref}.{num}")
lonely = [n for n, v in nets.items() if len(v) < 2 and n not in ("+3V3", "GND")]
if lonely:
    raise SystemExit(f"nets with one pin: {lonely}")
print("ok", len({r for r, _ in PINS}), "parts", len(nets), "nets")
