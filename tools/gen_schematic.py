#!/usr/bin/env python3
"""Generate the LF5390B fan controller KiCad schematic from the traced netlist.

The netlist below is the single source of truth. Every part carries a
"Source" field (Read / Traced / Inferred) and every net has a confidence
entry in NETS. Running this script rewrites:

  fan-controller.kicad_sch   (KiCad 9 file format)
  fan-controller.kicad_sym   (project symbol library for the two custom parts)
  docs/netlist.md            (net and part tables used by the README)

Usage: python3 -I tools/gen_schematic.py <kicad-symbols-dir> <repo-dir>
"""
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp import parse, dump, find, unq  # noqa: E402

LIBDIR, OUT = sys.argv[1], sys.argv[2]
PROJECT = "fan-controller"
ROOT_UUID = str(uuid.uuid5(uuid.NAMESPACE_URL, "fan-controller-root"))
_uid_n = [0]


def uid():
    _uid_n[0] += 1
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"fan-controller-{_uid_n[0]}"))


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def f(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


# ---------------------------------------------------------------------------
# Nets: name -> (confidence, how it was established)
# ---------------------------------------------------------------------------
NETS = {
    "MAINS_L": ("Traced", "P5 pin 1, T1 primary pin, K1 NO pin: one wide copper area with an exposed (tinned) strip, photo 9 solder side. Which P5 wire is live is not marked on the board; L/N naming is inferred."),
    "MAINS_N": ("Traced", "P5 pin 2, P4 pin 1, T1 other primary pin: one copper area, photo 9."),
    "FAN_L_SW": ("Traced", "P4 pin 2 to K1 COM (the pin inside the routed isolation slot), photo 9."),
    "AC1": ("Traced", "T1 secondary pin, soldered together with one BD1 AC lead, photo 9 (BD1 sits on the two secondary pins)."),
    "AC2": ("Traced", "T1 secondary pin, soldered together with the other BD1 AC lead, photo 9."),
    "BR_P": ("Inferred", "BD1 DC lead next to the small resistor R7; which DC lead is + was not read."),
    "V_RAW": ("Inferred", "Unregulated DC rail (about 12-16 V from a 12 VAC secondary). K1 coil, D5 cathode, E3, U2 input, buzzer. Coil-pin track seen in photo 9; joining to E3/U2 not followed."),
    "+5V": ("Inferred", "U2 output. U2 top lead to D4 traced in photo 9; that this lead is the 78L05 output is inferred."),
    "VDD": ("Partly traced", "E5 +, PR, P2 tab traced (photo 9, right edge). D4 cathode, header pin '+', P1 tab and the display-board supply are inferred."),
    "BAT+": ("Partly traced", "Battery + pad sits on a short copper stub towards PR (photo 9). The PR end of the stub is under the solder mask edge."),
    "GND": ("Partly traced", "C4, battery -, E5, P3 pin 2 on the wide copper frame around the right edge of photo 9. Q3/Q4 emitters, U2 middle lead (via C1), header G inferred."),
    "RLY_DRV": ("Traced", "K1 coil pin (next to the slot), D5 one end, Q3 collector, photo 9."),
    "Q3_B": ("Traced", "Q3 base to R4, photo 9."),
    "RELAY": ("Inferred", "Header pin R to R4. The track from header pad 2 runs towards R4 in photo 9 but its end was not resolved."),
    "Q4_B": ("Traced", "R5 to Q4 base, photo 9."),
    "BUZZER": ("Traced", "Header pin B (pad 4) to R5, photo 9."),
    "BUZ_N": ("Traced", "Q4 collector to buzzer pad, photo 9."),
    "NTC_A": ("Traced", "P3 pin 1 (sensor) to R6, photo 9."),
    "NTC_SENSE": ("Partly traced", "R6 to wire link J1 to C4, photo 9. On to header pin N inferred."),
    "HDR5": ("Inferred", "Unlabelled header pad 5. Its track runs towards the battery/E5 side (photo 9); end not followed."),
    "HDR6": ("Inferred", "Unlabelled header pad 6. Its track runs towards the battery/E5 side (photo 9); end not followed."),
    "J3_LINK": ("Unknown", "Wire link J3 near the buzzer; the pads it bridges were not followed."),
    "LOOP_P3": ("Unknown", "Track that loops around the P3 sensor pad and passes under R6 (photo 9); destination not followed. Probably one of the unlabelled header pads."),
    # display board
    "ADC_NTC": ("Inferred", "Display board: R103 (silkscreen R3, 47k) to IC1. Display-board underside not photographed."),
    "ISP_K": ("Inferred", "Programming header K to IC1."),
    "ISP_I": ("Inferred", "Programming header I to IC1."),
    "ISP_O": ("Inferred", "Programming header O to IC1."),
    "ISP_S": ("Inferred", "Programming header S to IC1."),
    "KEY1": ("Inferred", "Button 1 CLOCK SET to IC1."),
    "KEY2": ("Inferred", "Button 2 TEMP SET to IC1."),
    "KEY3": ("Inferred", "Button 3 UP to IC1."),
    "KEY4": ("Inferred", "Button 4 DOWN to IC1."),
    "BL_CTRL": ("Inferred", "IC1 to R101 (silkscreen R1) to Q101 base."),
    "Q101_B": ("Inferred", "R101 to Q101 base."),
    "BL_A": ("Inferred", "R102 (silkscreen R2, 68 ohm) to LED anode."),
    "BL_K": ("Inferred", "LED cathode to Q101 collector."),
}
for i in range(1, 16):
    NETS[f"LCD{i}"] = ("Inferred", f"LCD glass pin {i} to IC1 (direct segment drive; COM/SEG split not known).")

POWER_SYMS = {"GND": ("power", "GND"), "VDD": ("power", "VDD"), "+5V": ("power", "+5V")}

# ---------------------------------------------------------------------------
# Parts. pins: pin number -> net (None = no connect)
# ---------------------------------------------------------------------------
P = []


def part(ref, lib, name, x, y, value, pins, source, silk="", photos="", notes="", board="Power board LF5390B"):
    P.append(dict(ref=ref, lib=lib, name=name, x=x, y=y, value=value, pins=pins,
                  source=source, silk=silk or ref, photos=photos, notes=notes, board=board))


# --- Mains ------------------------------------------------------------------
part("P5", "Connector", "Screw_Terminal_01x02", 40.64, 66.04, "MAINS IN 110VAC",
     {"1": "MAINS_L", "2": "MAINS_N"}, "Read (terminal); use stated by Tim; pin roles traced",
     photos="9, 10, 20", notes="Black sheathed cable. Tim: the terminals go to the sensor, the fans and mains; tracing shows this one feeds the transformer, so it is the mains input.")
part("T1", "Device", "Transformer_1P_1S", 96.52, 66.04, "TDB-1-10 110V:12V 1W",
     {"1": "MAINS_L", "2": "MAINS_N", "3": "AC2", "4": "AC1"}, "Read (label); pins traced",
     silk="(none)", photos="9, 10, 23-26", notes="Cixi City Xiangshun Electric Appliances Factory. Rated 110-130 VAC, which matches the 110 V supply.")
part("K1", "Relay", "SANYOU_SRD_Form_A", 157.48, 68.58, "SRD-12VDC-SL-A",
     {"1": "FAN_L_SW", "3": "MAINS_L", "5": "V_RAW", "2": "RLY_DRV"}, "Read (part); contact pins traced; coil polarity inferred",
     silk="J2 (read upside down, low confidence)", photos="9, 10, 13, 19",
     notes="COM pin sits inside a routed isolation slot. Contacts 10 A 250 VAC. Pin 1 COM, pin 3 NO, pins 2/5 coil (KiCad SRD symbol numbering).")
part("P4", "Connector", "Screw_Terminal_01x02", 215.9, 66.04, "FAN OUT 110VAC",
     {"1": "MAINS_N", "2": "FAN_L_SW"}, "Read (terminal); pin roles traced",
     photos="9, 10, 20", notes="Brown and blue wires. Switched by K1.")

# --- Low-voltage supply -----------------------------------------------------
part("BD1", "Device", "D_Bridge_+-AA", 50.8, 132.08, "MB10F?",
     {"3": "AC1", "4": "AC2", "1": "BR_P", "2": "GND"}, "Read (label, marking low confidence); AC leads traced",
     photos="9", notes="4-lead SMD bridge soldered straight onto the transformer secondary pins. Which DC lead is + was not read.")
part("R7", "Device", "R", 83.82, 127.0, "not read",
     {"1": "BR_P", "2": "V_RAW"}, "Read (part present); silkscreen and value not read; connection inferred",
     silk="not read (label near BD1)", photos="9", notes="SMD resistor right below BD1, pad touching a BD1 DC lead. Could be a current limiter or a 0 ohm link.")
part("E3", "Device", "C_Polarized", 106.68, 137.16, "not read",
     {"1": "V_RAW", "2": "GND"}, "Read (label); value and nets inferred", photos="10, 18", notes="Radial electrolytic next to the transformer. Bulk reservoir capacitor (inferred).")
part("U2", "Regulator_Linear", "MC78L05_TO92", 134.62, 129.54, "78L05?",
     {"3": "V_RAW", "2": "GND", "1": "+5V"}, "Read (label, TO-92); type inferred",
     photos="9, 10, 14, 18", notes="Three leads in a row on photo 9. Middle lead shares copper with C1; top lead traced to D4.")
part("C1", "Device", "C", 160.02, 137.16, "not read",
     {"1": "+5V", "2": "GND"}, "Read (label); C1 to U2 middle lead traced; other end inferred", photos="9")
part("D4", "Device", "D", 182.88, 129.54, "SMD diode",
     {"2": "+5V", "1": "VDD"}, "Read (label); anode end traced to U2; direction inferred",
     photos="9", notes="Separates the regulator from the battery-backed VDD rail (inferred).")
part("E5", "Device", "C_Polarized", 205.74, 137.16, "not read",
     {"1": "VDD", "2": "GND"}, "Read (label); both legs traced", photos="9, 10")
part("R1", "Device", "R", 228.6, 127.0, "120R",
     {"1": "VDD", "2": "BAT+"}, "Read (bands); VDD end traced, battery end inferred",
     silk="PR", photos="9, 10, 22", notes="Axial resistor. Charges the backup cell from VDD (inferred).")
part("BT1", "Device", "Battery_Cell", 254.0, 137.16, "Ni-MH 3.6V 40mAh",
     {"1": "BAT+", "2": "GND"}, "Read (label); - traced to GND, + traced to a short stub",
     silk="battery symbol", photos="9, 10, 12, 21", notes="Silkscreen on the solder side shows a battery symbol between the two pads. The clear part sealed with blue glue at the board corner is the cell's top lead, not an LED.")

# --- Relay driver -----------------------------------------------------------
part("D5", "Device", "D", 45.72, 182.88, "SMD diode",
     {"1": "V_RAW", "2": "RLY_DRV"}, "Read (label); RLY_DRV end traced; flyback role inferred", photos="9")
part("Q3", "Device", "Q_NPN", 93.98, 187.96, "NPN? SOT-23",
     {"B": "Q3_B", "C": "RLY_DRV", "E": "GND"}, "Read (label); collector and base traced; NPN and emitter inferred", photos="9")
part("R4", "Device", "R", 68.58, 193.04, "not read",
     {"1": "RELAY", "2": "Q3_B"}, "Read (label); Q3 end traced", photos="9")

# --- Buzzer driver ----------------------------------------------------------
part("BZ1", "Device", "Buzzer", 132.08, 177.8, "BUZ",
     {"1": "V_RAW", "2": "BUZ_N"}, "Read (label BUZ); - pad traced to Q4; + pad net inferred",
     silk="BUZ", photos="9, 10, 22")
part("Q4", "Device", "Q_NPN", 165.1, 193.04, "NPN? SOT-23",
     {"B": "Q4_B", "C": "BUZ_N", "E": "GND"}, "Read (label); collector and base traced; NPN and emitter inferred", photos="9")
part("R5", "Device", "R", 139.7, 198.12, "5k (502)",
     {"1": "BUZZER", "2": "Q4_B"}, "Read (marking 502); both ends traced", photos="9")

# --- Temperature sensor input -----------------------------------------------
part("P3", "Connector", "Screw_Terminal_01x02", 210.82, 182.88, "TEMP SENSOR",
     {"1": "NTC_A", "2": "GND"}, "Read (terminal); use stated by Tim; pins traced",
     photos="9, 10, 11, 12", notes="Red and blue crimped wires to the temperature probe (Tim). Probe type not seen; a 10k NTC is the usual part (inferred).")
part("R6", "Device", "R", 233.68, 187.96, "100R (101)",
     {"1": "NTC_A", "2": "NTC_SENSE"}, "Read (marking 101); both ends traced", photos="9")
part("JP1", "Jumper", "Jumper_2_Bridged", 256.54, 182.88, "wire link",
     {"1": "NTC_SENSE", "2": "NTC_SENSE"}, "Read (wire link on top side); both pads traced",
     silk="J1", photos="9, 10", notes="Carries NTC_SENSE over the track that loops round P3.")
part("C4", "Device", "C", 279.4, 193.04, "not read",
     {"1": "NTC_SENSE", "2": "GND"}, "Read (label); both ends traced", photos="9")

# --- Board-to-board joint and other pads --------------------------------------
part("J10", "Connector_Generic", "Conn_01x07", 325.12, 76.2, "+ R N B _ _ G",
     {"1": "VDD", "2": "RELAY", "3": "NTC_SENSE", "4": "BUZZER", "5": "HDR5", "6": "HDR6", "7": "GND"},
     "Read (7 pads, labels + R N B G); pad 4 traced to R5; others inferred",
     silk="+ R N B G", photos="9, 10, 14",
     notes="Right-angle solder joint between the power board edge and the display board, 7 pads. Pads 5 and 6 have no label.")
part("P1", "Connector_Generic", "Conn_01x03", 325.12, 116.84, "display tab",
     {"1": "VDD", "2": "VDD", "3": "VDD"}, "Read (label); net inferred",
     photos="9, 10, 16, 17", notes="Display board tab soldered here (photo 9 corner). Net inferred from the copper around it.")
part("P2", "Connector_Generic", "Conn_01x03", 325.12, 139.7, "display tab",
     {"1": "VDD", "2": "VDD", "3": "VDD"}, "Read (label); copper traced to E5 and PR",
     photos="9, 10, 22", notes="Display board tab soldered here (photo 9 corner).")
part("JP3", "Jumper", "Jumper_2_Bridged", 322.58, 165.1, "wire link",
     {"1": "J3_LINK", "2": "J3_LINK"}, "Read (wire link); pads not followed",
     silk="J3 (read upside down)", photos="10")
# --- Display board ------------------------------------------------------------
DB = "Display board"
part("U101", "fan-controller", "MCU_LCD_44_Unmarked", 434.34, 116.84, "unmarked MCU",
     {"VDD": "VDD", "VSS": "GND", "ADC": "ADC_NTC", "RLY": "RELAY", "BUZ": "BUZZER",
      "KEY1": "KEY1", "KEY2": "KEY2", "KEY3": "KEY3", "KEY4": "KEY4", "BL": "BL_CTRL",
      "ISP_K": "ISP_K", "ISP_I": "ISP_I", "ISP_O": "ISP_O", "ISP_S": "ISP_S",
      "IO5": "HDR5", "IO6": "HDR6", **{f"LCD{i}": f"LCD{i}" for i in range(1, 16)}},
     "Read (44 leads, no marking); all pin functions inferred", silk="IC1", photos="15, 27-33",
     notes="Pin names are functions, not package pin numbers: the part is unmarked and its underside was not photographed.", board=DB)
part("DS101", "fan-controller", "LCD_Segment_15pin", 528.32, 116.84, "segment LCD",
     {str(i): f"LCD{i}" for i in range(1, 16)}, "Read (15 pins counted); nets inferred",
     silk="(glass)", photos="14, 30, 32, 44", notes="Silkscreen under the glass shows JET, CLOCK and digit outlines (photo 44).", board=DB)
part("J101", "Connector_Generic", "Conn_01x06", 424.18, 205.74, "ISP G K I O S V",
     {"1": "VDD", "2": "ISP_S", "3": "ISP_O", "4": "ISP_I", "5": "ISP_K", "6": "GND"},
     "Read (labels, V is the square pad); G traced towards Q1; others inferred",
     silk="G K I O S V", photos="27-29", notes="Pin 1 = V (square pad).", board=DB)
part("C102", "Device", "C_Polarized", 375.92, 210.82, "470uF 10V",
     {"1": "VDD", "2": "GND"}, "Read (sleeve); nets inferred", silk="(none seen)", photos="27, 30", board=DB)
part("C101", "Device", "C", 396.24, 210.82, "not read",
     {"1": "VDD", "2": "GND"}, "Read (label); nets inferred", silk="C1", photos="30, 33", board=DB)
part("R104", "Device", "R", 375.92, 160.02, "10k (103)",
     {"1": "VDD", "2": "NTC_SENSE"}, "Read (marking 103); nets inferred", silk="R4", photos="29, 31", board=DB,
     notes="Pull-up for the NTC divider (inferred).")
part("R103", "Device", "R", 391.16, 172.72, "47k (473)",
     {"1": "NTC_SENSE", "2": "ADC_NTC"}, "Read (marking 473); nets inferred", silk="R3", photos="27, 29, 31", board=DB,
     notes="Series resistor into the ADC pin (inferred).")
for i, (lab, net) in enumerate([("1 CLOCK SET", "KEY1"), ("2. TEMP SET", "KEY2"), ("3. UP", "KEY3"), ("4. DOWN", "KEY4")]):
    part(f"SW10{i+1}", "Switch", "SW_Push", 487.68, 172.72 + i * 12.7, lab,
         {"1": net, "2": "GND"}, "Read (front panel label); nets inferred",
         silk="(front panel)", photos="9, 45-49", board=DB)
part("R101", "Device", "R", 508.0, 236.22, "not read",
     {"1": "BL_CTRL", "2": "Q101_B"}, "Read (label); nets inferred", silk="R1", photos="27", board=DB)
part("Q101", "Device", "Q_NPN", 538.48, 236.22, "NPN? SOT-23",
     {"B": "Q101_B", "C": "BL_K", "E": "GND"}, "Read (label); emitter towards header G seen; rest inferred",
     silk="Q1", photos="27", board=DB)
part("R102", "Device", "R", 563.88, 198.12, "68R (680)",
     {"1": "VDD", "2": "BL_A"}, "Read (marking 680); nets inferred", silk="R2", photos="27", board=DB)
part("D101", "Device", "LED", 563.88, 223.52, "LED?",
     {"2": "BL_A", "1": "BL_K"}, "Read (footprint); LED and nets inferred", silk="(round outline)", photos="27", board=DB,
     notes="Probably the LCD backlight LED.")

# PWR_FLAGs (ERC only)
FLAGS = [("#FLG01", "GND", 43.18, 233.68), ("#FLG02", "VDD", 58.42, 233.68), ("#FLG03", "V_RAW", 73.66, 233.68)]

# ---------------------------------------------------------------------------
# Symbol library handling
# ---------------------------------------------------------------------------
_libcache = {}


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


def pins_of(sym):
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


def custom_symbol(name, ref, left, right, width, desc, hide_numbers=False):
    """Box symbol. left/right: list of (number, name, type)."""
    n = max(len(left), len(right))
    h = (n + 1) * 2.54
    top = h / 2
    lines = [f'(symbol {q(name)} {"(pin_numbers (hide yes)) " if hide_numbers else ""}(pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)',
             f'(property "Reference" {q(ref)} (at 0 {f(top + 1.27)} 0) (effects (font (size 1.27 1.27))))',
             f'(property "Value" {q(name)} (at 0 {f(-top - 1.27)} 0) (effects (font (size 1.27 1.27))))',
             '(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
             '(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
             f'(property "Description" {q(desc)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
             f'(symbol {q(name + "_0_1")} (rectangle (start {f(-width/2)} {f(top)}) (end {f(width/2)} {f(-top)}) (stroke (width 0.254) (type default)) (fill (type background))))',
             f'(symbol {q(name + "_1_1")}']
    for side, items in (("L", left), ("R", right)):
        for i, (num, nm, typ) in enumerate(items):
            y = top - 2.54 * (i + 1)
            if side == "L":
                x, ang = -width / 2 - 2.54, 0
            else:
                x, ang = width / 2 + 2.54, 180
            lines.append(f'(pin {typ} line (at {f(x)} {f(y)} {ang}) (length 2.54) (name {q(nm)} (effects (font (size 1.27 1.27)))) (number {q(num)} (effects (font (size 1.27 1.27)))))')
    lines.append(')')
    lines.append('(embedded_fonts no))')
    return parse("\n".join(lines))[0]


mcu_left = [("VDD", "VDD", "power_in"), ("ADC", "ADC (NTC)", "input"),
            ("RLY", "RELAY OUT", "output"), ("BUZ", "BUZZER OUT", "output"), ("BL", "BACKLIGHT", "output"),
            ("KEY1", "KEY1 CLOCK SET", "input"), ("KEY2", "KEY2 TEMP SET", "input"),
            ("KEY3", "KEY3 UP", "input"), ("KEY4", "KEY4 DOWN", "input"),
            ("ISP_K", "ISP K", "bidirectional"), ("ISP_I", "ISP I", "bidirectional"),
            ("ISP_O", "ISP O", "bidirectional"), ("ISP_S", "ISP S", "bidirectional"),
            ("IO5", "IO (hdr pad 5)", "bidirectional"), ("IO6", "IO (hdr pad 6)", "bidirectional"),
            ("VSS", "VSS", "power_in")]
mcu_right = [(f"LCD{i}", f"LCD{i}", "output") for i in range(1, 16)]
CUSTOM = {
    "MCU_LCD_44_Unmarked": custom_symbol("MCU_LCD_44_Unmarked", "U", mcu_left, mcu_right, 40.64,
                                         "Unmarked 44-lead QFP microcontroller with segment LCD driver. Pin names are functions; package pin numbers unknown.", hide_numbers=True),
    "LCD_Segment_15pin": custom_symbol("LCD_Segment_15pin", "DS", [(str(i), f"P{i}", "passive") for i in range(1, 16)], [], 10.16,
                                       "Segment LCD glass, 15 metal pins, layout unknown"),
}

# ---------------------------------------------------------------------------
# Emit schematic
# ---------------------------------------------------------------------------
body = []
used_libs = {}
STUB = 3.81


def emit_symbol(lib_id, ref, value, x, y, rot, pins, fields, hide_ref=False, power=False, fpos=None):
    lib, name = lib_id.split(":")
    used_libs[lib_id] = libsym(lib, name)
    props = []
    if fpos is None:
        fpos = ((x, y - 3.81, ""), (x, y + 3.81, ""))
    (rx, ry, rj), (vx, vy, vj) = fpos
    rj = f" (justify {rj})" if rj else ""
    vj = f" (justify {vj})" if vj else ""
    props.append(f'(property "Reference" {q(ref)} (at {f(rx)} {f(ry)} 0) (effects (font (size 1.27 1.27)){rj}{" (hide yes)" if hide_ref else ""}))')
    props.append(f'(property "Value" {q(value)} (at {f(vx)} {f(vy)} 0) (effects (font (size 1.27 1.27)){vj}{" (hide yes)" if power and value == "PWR_FLAG" else ""}))')
    props.append(f'(property "Footprint" "" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    props.append(f'(property "Datasheet" "" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    for k, v in fields:
        if k == "Evidence":
            ty = ry - 2.54 if vy < y else vy + 2.54
            props.append(f'(property {q(k)} {q("[" + v + "]")} (at {f(vx)} {f(ty)} 0) (effects (font (size 1.0 1.0) (italic yes)){vj}))')
        else:
            props.append(f'(property {q(k)} {q(v)} (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    pin_lines = " ".join(f'(pin {q(p)} (uuid {q(uid())}))' for p in pins)
    body.append(f'(symbol (lib_id {q(lib_id)}) (at {f(x)} {f(y)} {rot}) (unit 1) (exclude_from_sim no) (in_bom {"no" if power else "yes"}) (on_board {"no" if power else "yes"}) (dnp no) (uuid {q(uid())}) '
                + " ".join(props) + " " + pin_lines +
                f' (instances (project {q(PROJECT)} (path {q("/" + ROOT_UUID)} (reference {q(ref)}) (unit 1)))))')


_pwr_n = [0]


def emit_net_end(net, x, y, d):
    """Attach net `net` at point (x,y); d = outward direction (dx,dy) in schematic coords."""
    if net in POWER_SYMS:
        _pwr_n[0] += 1
        lib, name = POWER_SYMS[net]
        # GND graphic points down at rot 0; VDD/+5V point up at rot 0.
        if net == "GND":
            rot = {(0, 1): 0, (0, -1): 180, (1, 0): 90, (-1, 0): 270}[d]
        else:
            rot = {(0, -1): 0, (0, 1): 180, (1, 0): 270, (-1, 0): 90}[d]
        vy = y + 4.445 if d == (0, 1) else y - 4.445 if d == (0, -1) else y
        vx = x + 4.445 if d == (1, 0) else x - 4.445 if d == (-1, 0) else x
        emit_symbol(f"{lib}:{name}", f"#PWR{_pwr_n[0]:03d}", net, x, y, rot, ["1"], [], hide_ref=True, power=True,
                    fpos=((x, y, ""), (vx, vy, "")))
    else:
        ang = {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}[d]
        just = {0: "left bottom", 180: "right bottom", 90: "left bottom", 270: "right bottom"}[ang]
        body.append(f'(label {q(net)} (at {f(x)} {f(y)} {ang}) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {just})) (uuid {q(uid())}))')


def wire(x1, y1, x2, y2):
    body.append(f'(wire (pts (xy {f(x1)} {f(y1)}) (xy {f(x2)} {f(y2)})) (stroke (width 0) (type default)) (uuid {q(uid())}))')


for p in P:
    lib_id = f'{p["lib"]}:{p["name"]}'
    sym = libsym(p["lib"], p["name"])
    pp = pins_of(sym)
    missing = set(pp) - set(p["pins"])
    if missing:
        raise SystemExit(f'{p["ref"]}: pins without a net: {sorted(missing)}')
    src = p["source"].lower()
    tag = " ".join(t for t, k in (("R", ("read",)), ("T", ("traced",)), ("I", ("inferred", "not followed", "unknown"))) if any(w in src for w in k))
    p["tag"] = tag
    fields = [("Silkscreen", p["silk"]), ("Source", p["source"]), ("Board", p["board"]),
              ("Photos", p["photos"]), ("Notes", p["notes"]), ("Evidence", tag)]
    outs = {num: {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[int(a) % 360] for num, (_, _, a) in pp.items()}
    xs = [p["x"] + px for px, _, _ in pp.values()]
    ys = [p["y"] - py for _, py, _ in pp.values()]
    if p["ref"].startswith("U101") or p["ref"].startswith("DS"):
        fpos = ((p["x"], min(ys) - 3.81, ""), (p["x"], max(ys) + 3.81, ""))
    elif (1, 0) not in outs.values():
        xr = max(max(xs) if (0, 1) in outs.values() or (0, -1) in outs.values() else p["x"], p["x"]) + 2.54
        if p["lib"] in ("Connector", "Connector_Generic"):
            xr = p["x"] + 3.81
        fpos = ((xr, p["y"] - 1.27, "left"), (xr, p["y"] + 1.27, "left"))
    elif (0, -1) not in outs.values():
        fpos = ((p["x"], min(ys) - 5.08, ""), (p["x"], min(ys) - 2.54, ""))
    else:
        fpos = ((p["x"] + 6.35, p["y"] - 1.27, "left"), (p["x"] + 6.35, p["y"] + 1.27, "left"))
    emit_symbol(lib_id, p["ref"], p["value"], p["x"], p["y"], 0, list(pp), fields, fpos=fpos)
    groups = {}
    ends = []
    for num, (px, py, ang) in pp.items():
        sx, sy = p["x"] + px, p["y"] - py
        out = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[int(ang) % 360]
        ex, ey = sx + out[0] * STUB, sy + out[1] * STUB
        net = p["pins"][num]
        if net is None:
            body.append(f'(no_connect (at {f(sx)} {f(sy)}) (uuid {q(uid())}))')
            continue
        wire(sx, sy, ex, ey)
        ends.append((round(ex, 3), round(ey, 3), net))
        if net in POWER_SYMS and out[1] == 0:
            groups.setdefault((net, round(ex, 3)), []).append(ey)
        else:
            emit_net_end(net, ex, ey, out)
    # power nets on horizontal pins: join same-net stub ends with a vertical
    # wire and hang one upright power symbol off the end.
    for (net, ex), eys in groups.items():
        lo, hi = min(eys), max(eys)
        if net == "GND":
            y0, y1, d = lo, hi + 2.54, (0, 1)
        else:
            y0, y1, d = lo - 2.54, hi, (0, -1)
        for (ox, oy, onet) in ends:
            if abs(ox - ex) < 1e-3 and y0 - 1e-3 <= oy <= y1 + 1e-3 and onet != net:
                raise SystemExit(f'{p["ref"]}: power riser for {net} would touch {onet}')
        pts = sorted(set([y0, y1] + eys))
        for a, b in zip(pts, pts[1:]):
            wire(ex, a, ex, b)
        for yy in pts[1:-1]:
            body.append(f'(junction (at {f(ex)} {f(yy)}) (diameter 0) (color 0 0 0 0) (uuid {q(uid())}))')
        emit_net_end(net, ex, y1 if net == "GND" else y0, d)

for ref, net, x, y in FLAGS:
    emit_symbol("power:PWR_FLAG", ref, "PWR_FLAG", x, y, 0, ["1"], [], hide_ref=True, power=True)
    wire(x, y, x, y + STUB)
    emit_net_end(net, x, y + STUB, (0, 1))


def text(s, x, y, size=1.27, bold=False):
    body.append(f'(text {q(s)} (exclude_from_sim no) (at {f(x)} {f(y)} 0) (effects (font (size {size} {size}){" (bold yes)" if bold else ""}) (justify left top)) (uuid {q(uid())}))')


def box(x1, y1, x2, y2):
    body.append(f'(rectangle (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) (stroke (width 0.3) (type dash)) (fill (type none)) (uuid {q(uid())}))')


box(25.4, 30.48, 345.44, 248.92)
text("POWER BOARD  LF5390B  1405 V1.0  20150302  (\"Laifa ELECTRON\")", 27.94, 33.02, 2.0, True)
text("Mains, 110 VAC (stated by Tim): P5 in; K1 switches the live through to P4 (fans)", 27.94, 43.18, 1.5)
text("Low-voltage supply: T1 12 VAC secondary, BD1 bridge, U2 regulator, battery-backed VDD", 27.94, 106.68, 1.5)
text("Relay driver", 35.56, 162.56, 1.5)
text("Buzzer driver", 124.46, 162.56, 1.5)
text("Temperature sensor input (P3: red/blue probe wires, stated by Tim)", 200.66, 162.56, 1.5)
text("Untraced: a track loops round the P3 sensor pad and passes\nunder R6 (photo 9); where it goes was not followed.", 200.66, 213.36, 1.27)
text("Board-to-board joint (7 pads), display-board tab pads, wire link J3", 297.18, 50.8, 1.5)
text("ERC power flags", 38.1, 223.52, 1.27)
box(350.52, 30.48, 586.74, 248.92)
text("DISPLAY BOARD (front panel). Only the top side was photographed, so these nets are inferred", 353.06, 33.02, 2.0, True)
text("IC1 pin names are functions, not package pin numbers (the chip is unmarked).", 353.06, 43.18, 1.5)
text("Front-panel buttons", 474.98, 162.56, 1.5)
text("LCD backlight (inferred)", 505.46, 190.5, 1.5)
text("NTC divider", 365.76, 147.32, 1.5)
text("Tag under each value: [R] read off the board, [T] copper traced in a photo, [I] inferred. Hidden fields Silkscreen, Source, Photos and Notes give the detail.\n"
     "Net confidence is listed in docs/netlist.md. Photo numbers are the album order (oldest first).\n"
     "Reverse-engineered from photos taken 20 Dec 2026; not checked with a meter.", 27.94, 254.0, 1.5)

lib_text = []
for lib_id, sym in used_libs.items():
    s = [e for e in sym]
    s[1] = q(lib_id)
    lib_text.append(dump(s, 2))

sch = ["(kicad_sch", "(version 20250114)", '(generator "eeschema")', '(generator_version "9.0")',
       f'(uuid {q(ROOT_UUID)})', '(paper "User" 610 300)',
       '(title_block (title "Temperature-controlled fan controller (LF5390B), reverse-engineered") (date "2026-12-20") (rev "A") '
       '(comment 1 "From the Fans and Fan Controllers photo album. [R] read, [T] traced, [I] inferred: see README.md") '
       '(comment 2 "Tim \'mithro\' Ansell"))',
       "(lib_symbols", *lib_text, ")", *body,
       '(sheet_instances (path "/" (page "1")))', '(embedded_fonts no)', ")"]
open(os.path.join(OUT, f"{PROJECT}.kicad_sch"), "w").write("\n".join(sch) + "\n")

# project symbol library with the two custom symbols
lib = ['(kicad_symbol_lib (version 20241209) (generator "fan-controller-gen") (generator_version "9.0")']
for nm, s in CUSTOM.items():
    lib.append(dump(s, 1))
lib.append(")")
open(os.path.join(OUT, f"{PROJECT}.kicad_sym"), "w").write("\n".join(lib) + "\n")

# ---------------------------------------------------------------------------
# docs/netlist.md
# ---------------------------------------------------------------------------
members = {}
for p in P:
    for num, net in p["pins"].items():
        if net:
            members.setdefault(net, []).append(f'{p["ref"]}.{num}')
md = ["# Netlist and parts (generated by tools/gen_schematic.py)", "",
      "Confidence: **Traced** = copper followed in a photo; **Partly traced** = some members followed, the rest inferred; "
      "**Inferred** = from layout, part type or common practice; **Unknown** = seen but not followed.", "",
      "## Nets", "", "| Net | Confidence | Members | How it was established |", "|---|---|---|---|"]
import re as _re
for net in sorted(members, key=lambda n: [int(t) if t.isdigit() else t for t in _re.split(r'(\d+)', n)]):
    conf, how = NETS.get(net, ("?", ""))
    md.append(f"| {net} | {conf} | {', '.join(sorted(set(members[net])))} | {how} |")
md += ["", "## Parts", "", "| Ref | Board | Silkscreen | Value / marking | Source | Photos | Notes |", "|---|---|---|---|---|---|---|"]
for p in P:
    md.append(f'| {p["ref"]} | {p["board"]} | {p["silk"]} | {p["value"]} | {p["source"]} | {p["photos"]} | {p["notes"]} |')
os.makedirs(os.path.join(OUT, "docs"), exist_ok=True)
open(os.path.join(OUT, "docs", "netlist.md"), "w").write("\n".join(md) + "\n")
undeclared = set(members) - set(NETS) - set(POWER_SYMS)
if undeclared:
    raise SystemExit(f"nets without a confidence entry: {sorted(undeclared)}")
print("ok", len(P), "parts", len(members), "nets")
