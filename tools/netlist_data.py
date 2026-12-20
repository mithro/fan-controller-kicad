# SPDX-License-Identifier: Apache-2.0
"""Traced netlist of the LF5390B fan controller: the single source of truth.

Every part carries Source / Silkscreen / Photos / Notes, and every net a
confidence entry. gen_schematic.py lays this out as a KiCad schematic and
writes docs/netlist.md; gen_pcb.py builds the two boards from it.
"""

NETS = {
    "MAINS_L": ("Traced", "P5 pin 1, T1 primary pin, K1 NO pin: one wide copper area with an exposed (tinned) strip, photo 9 solder side. Which P5 wire is live is not marked on the board; L/N naming is inferred."),
    "MAINS_N": ("Traced", "P5 pin 2, P4 pin 1, T1 other primary pin: one copper area, photo 9."),
    "FAN_L_SW": ("Traced", "P4 pin 2 to K1 COM (the pin inside the routed isolation slot), photo 9."),
    "AC1": ("Traced", "T1 secondary pin, soldered together with one BD1 AC lead, photo 9 (BD1 sits on the two secondary pins)."),
    "AC2": ("Traced", "T1 secondary pin, soldered together with the other BD1 AC lead, photo 9."),
    "V_RAW": ("Traced", "Unregulated DC rail (about 12-16 V from a 12 VAC secondary). Photo 9: BD1 + lead, R7, E3 + and the unfitted P1 footprint share the copper area at the bottom-left corner; a strip runs on to C1 and the U2 input; wire link JP2 takes it to K1 coil pin 2, and wire link JP3 on to D5 and the buzzer + pad (that last join is a narrow neck, probable)."),
    "+5V": ("Traced", "U2 output lead to D4 anode, photo 9. That this lead is the 78L05 output is inferred from the TO-92 pinout."),
    "VDD": ("Traced", "Photo 9: D4 cathode, J10 pad +, a band along the bottom edge, the copper area with E5 +, R1 and the unfitted P2 footprint, and on up the right side to wire link JP1, whose other end feeds R6. The display-board side is inferred."),
    "BAT+": ("Partly traced", "Battery + pad sits on a short copper stub towards PR (photo 9). The PR end of the stub is under the solder mask edge."),
    "GND": ("Traced", "Photo 9: the wide frame (P3 pin 2, C4, battery -, E5 -, Q4 emitter, J10 G) and a track that loops round the P3 sensor pad, passes under R6, round the buzzer, to the Q3 emitter, under R4 and D4 to U2's middle lead, C1 and E3 -. BD1 - and R7 join it at a silkscreen edge (probable). The battery - pad is under glue."),
    "RLY_DRV": ("Traced", "K1 coil pin (next to the slot), D5 one end, Q3 collector, photo 9."),
    "Q3_B": ("Traced", "Q3 base to R4, photo 9."),
    "RELAY": ("Traced", "J10 pad R to R4, photo 9."),
    "Q4_B": ("Traced", "R5 to Q4 base, photo 9."),
    "BUZZER": ("Traced", "Header pin B (pad 4) to R5, photo 9."),
    "BUZ_N": ("Traced", "Q4 collector to buzzer pad, photo 9."),
    "NTC_SENSE": ("Traced", "P3 pin 1 (probe), R6, C4 and a track round the buzzer to J10 pad N, photo 9."),
    "HDR5": ("Inferred", "Unlabelled J10 pad 5. No track leaves it on the solder side (photo 9); it may be unused."),
    "HDR6": ("Inferred", "Unlabelled J10 pad 6. No track leaves it on the solder side (photo 9); it may be unused."),
    # display board
    "ADC_NTC": ("Partly traced", "Display board: R103 (silkscreen R3, 47k) and R104 (R4) meet inside one silkscreen outline with continuous solder (photos 27, 28), so the two resistors form a divider. The track on to IC1 is inferred."),
    "ISP_K": ("Inferred", "Programming header K to IC1."),
    "ISP_I": ("Inferred", "Programming header I to IC1."),
    "ISP_O": ("Inferred", "Programming header O to IC1."),
    "ISP_S": ("Inferred", "Programming header S to IC1."),
    "KEY1": ("Inferred", "Button 1 CLOCK SET to IC1."),
    "KEY2": ("Inferred", "Button 2 TEMP SET to IC1."),
    "KEY3": ("Inferred", "Button 3 UP to IC1."),
    "KEY4": ("Inferred", "Button 4 DOWN to IC1."),
    "BL_CTRL": ("Partly traced", "R101 pad 2 to the long track along the display board's edge (photo 27). Which IC1 pin it reaches is inferred."),
    "Q101_B": ("Partly traced", "R101 pad 1 to Q101 pad 1 (base): a short track from under Q101's body (photo 27; the end under the body is hidden)."),
    "BL_K": ("Traced", "D101 square pad (cathode, the half-filled side of its silkscreen) to R102 pad 1: one copper area (photo 27)."),
    "BL_C": ("Traced", "R102 pad 2 to Q101 pad 3 (collector): a copper wedge (photo 27)."),
}
_LCD_PIN = ["44", "43", "42", "41", "40", "39", "38", "26", "25", "24", "23", "22", "21", "20", "19"]
for i in range(1, 16):
    NETS[f"LCD{i}"] = ("Traced", f"LCD glass pin {i} to IC1 pin {_LCD_PIN[i - 1]}: one top-side track (photo 32; glass pin 1 is the end furthest from R4).")
NETS["XTALX1"] = ("Inferred", "IC1 pin 6 (XTALX1) to one plated hole beside C3 and one C3 capacitor (photo 31). The crystal itself would be on the underside, which can't be seen.")
NETS["XTALX2"] = ("Inferred", "IC1 pin 5 (XTALX2) to the other plated hole beside C3 and the other C3 capacitor (photo 31).")

POWER_SYMS = {"GND": ("power", "GND"), "VDD": ("power", "VDD"), "+5V": ("power", "+5V")}


# ---------------------------------------------------------------------------
P = []


def part(ref, lib, name, x, y, value, pins, source, silk="", photos="", notes="", board="Power board LF5390B"):
    P.append(dict(ref=ref, lib=lib, name=name, x=x, y=y, value=value, pins=pins,
                  source=source, silk=silk or ref, photos=photos, notes=notes, board=board))


# --- Mains ------------------------------------------------------------------
part("P5", "Connector", "Screw_Terminal_01x02", 40.64, 66.04, "MAINS IN 110VAC",
     {"1": "MAINS_L", "2": "MAINS_N"}, "Read (terminal); use given by the owner; pin roles traced",
     photos="9, 10, 20, 37, 41", notes="Two grey wires (photos 37, 41). The owner says the terminals go to the sensor, the fans and mains; tracing shows this one feeds the transformer, so it is the mains input.")
part("T1", "Device", "Transformer_1P_1S", 96.52, 66.04, "TDB-1-10 110V:12V 1W",
     {"1": "MAINS_L", "2": "MAINS_N", "3": "AC2", "4": "AC1"}, "Read (label); pins traced",
     silk="(none)", photos="9, 10, 23-26", notes="Cixi City Xiangshun Electric Appliances Factory. Rated 110-130 VAC, which matches the 110 V supply.")
part("K1", "Relay", "SANYOU_SRD_Form_A", 157.48, 68.58, "SRD-12VDC-SL-A",
     {"1": "FAN_L_SW", "3": "MAINS_L", "2": "V_RAW", "5": "RLY_DRV"}, "Read (part); contact and coil pins traced",
     silk="J2 (read upside down, low confidence)", photos="9, 10, 13, 19",
     notes="COM pin sits inside a routed isolation slot. Contacts 10 A 250 VAC. Pin 1 COM, pin 3 NO, pins 2/5 coil. Pin 2 is the coil pin in line with NO (footprint geometry), which puts V_RAW on pin 2 and Q3 on pin 5.")
part("P4", "Connector", "Screw_Terminal_01x02", 215.9, 66.04, "FAN OUT 110VAC",
     {"1": "MAINS_N", "2": "FAN_L_SW"}, "Read (terminal); pin roles traced",
     photos="9, 10, 20", notes="Brown and blue wires. Switched by K1. Four 110 VAC fans share these two terminals (owner). The one photographed is a Jinyuda FD1238A1HS, 0.197 A at 50 Hz on its label; if all four match, P4 carries about 0.79 A, far below K1's 10 A 125 VAC contact rating (relay label).")

# --- Low-voltage supply -----------------------------------------------------
part("BD1", "Device", "D_Bridge_+-AA", 50.8, 132.08, "MB10F?",
     {"3": "AC1", "4": "AC2", "1": "V_RAW", "2": "GND"}, "Read (label, marking low confidence); all four leads traced",
     photos="9", notes="4-lead SMD bridge soldered straight onto the transformer secondary pins. The DC lead on the big copper area with E3 + is taken as +; the other goes to R7 and GND.")
part("R7", "Device", "R", 83.82, 127.0, "not read",
     {"1": "GND", "2": "V_RAW"}, "Read (part present); value not read; V_RAW end traced, GND end probable",
     silk="not read (faint label below the part)", photos="9", notes="SMD resistor right below BD1. One pad sits on the V_RAW copper area, the other next to BD1's - lead, so it reads as a bleeder across V_RAW.")
part("E3", "Device", "C_Polarized", 106.68, 137.16, "not read",
     {"1": "V_RAW", "2": "GND"}, "Read (label); value and nets inferred", photos="10, 18", notes="Radial electrolytic next to the transformer. Bulk reservoir capacitor (inferred).")
part("U2", "Regulator_Linear", "MC78L05_TO92", 134.62, 129.54, "78L05?",
     {"3": "V_RAW", "2": "GND", "1": "+5V"}, "Read (label, TO-92); type inferred",
     photos="9, 10, 14, 18", notes="Three leads in a row on photo 9. Middle lead shares copper with C1; top lead traced to D4.")
part("C1", "Device", "C", 160.02, 137.16, "not read",
     {"1": "V_RAW", "2": "GND"}, "Read (label); both ends traced", photos="9",
     notes="Sits on the regulator input: one pad on the E3 + / U2 input strip, the other on U2's middle lead.")
part("D4", "Device", "D", 182.88, 129.54, "SMD diode",
     {"2": "+5V", "1": "VDD"}, "Read (label); both ends traced; direction inferred",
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
part("Q3", "Transistor_BJT", "Q_NPN_BEC", 93.98, 187.96, "NPN? SOT-23",
     {"1": "Q3_B", "3": "RLY_DRV", "2": "GND"}, "Read (label); collector and base traced; NPN and emitter inferred", photos="9")
part("R4", "Device", "R", 68.58, 193.04, "not read",
     {"1": "RELAY", "2": "Q3_B"}, "Read (label); Q3 end traced", photos="9")

# --- Buzzer driver ----------------------------------------------------------
part("BZ1", "Device", "Buzzer", 132.08, 177.8, "BUZ",
     {"1": "V_RAW", "2": "BUZ_N"}, "Read (label BUZ); - pad traced to Q4; + pad net inferred",
     silk="BUZ", photos="9, 10, 22")
part("Q4", "Transistor_BJT", "Q_NPN_BEC", 165.1, 193.04, "NPN? SOT-23",
     {"1": "Q4_B", "3": "BUZ_N", "2": "GND"}, "Read (label); collector and base traced; NPN and emitter inferred", photos="9")
part("R5", "Device", "R", 139.7, 198.12, "5k (502)",
     {"1": "BUZZER", "2": "Q4_B"}, "Read (marking 502); both ends traced", photos="9")

# --- Temperature sensor input -----------------------------------------------
part("P3", "Connector", "Screw_Terminal_01x02", 210.82, 182.88, "TEMP SENSOR",
     {"1": "NTC_SENSE", "2": "GND"}, "Read (terminal); use given by the owner; pins traced",
     photos="9, 10, 11, 12", notes="Red and blue crimped wires to the temperature probe (from the owner). Probe type not seen; a 10k NTC is the usual part (inferred).")
part("R6", "Device", "R", 233.68, 187.96, "100R (101)",
     {"1": "NTC_SENSE", "2": "VDD"}, "Read (marking 101); both ends traced", photos="9",
     notes="Feeds the probe from VDD through wire link JP1. 100 ohm is low for a 10k NTC; the marking or the probe type may differ (check with a meter).")
part("JP1", "Jumper", "Jumper_2_Bridged", 256.54, 182.88, "wire link",
     {"1": "VDD", "2": "VDD"}, "Read (wire link on top side); both pads traced",
     silk="J1", photos="9, 10", notes="Takes VDD over the GND and sense tracks to R6.")
part("C4", "Device", "C", 279.4, 193.04, "not read",
     {"1": "NTC_SENSE", "2": "GND"}, "Read (label); both ends traced", photos="9")

# --- Board-to-board joint and other pads --------------------------------------
part("J10", "Connector_Generic", "Conn_01x07", 325.12, 76.2, "+ R N B _ _ G",
     {"1": "VDD", "2": "RELAY", "3": "NTC_SENSE", "4": "BUZZER", "5": "HDR5", "6": "HDR6", "7": "GND"},
     "Read (7 pads, labels + R N B G); pads +, R, N, B, G traced; 5 and 6 have no track",
     silk="+ R N B G", photos="9, 10, 14",
     notes="Right-angle solder joint between the power board edge and the display board, 7 pads. Pads 5 and 6 have no label.")
part("P1", "Connector_Generic", "Conn_01x03", 325.12, 116.84, "unfitted",
     {"1": "V_RAW", "2": "V_RAW", "3": "V_RAW"}, "Read (label); sits on the V_RAW copper area",
     photos="9, 10, 16, 17, 34, 35, 37", notes="Unfitted 3-pin footprint: its holes are empty (photos 34, 35, 37). The copper round it is V_RAW.")
part("P2", "Connector_Generic", "Conn_01x03", 325.12, 139.7, "unfitted",
     {"1": "VDD", "2": "VDD", "3": "VDD"}, "Read (label); copper traced to E5 and PR",
     photos="9, 10, 22, 37, 38", notes="Unfitted 3-pin footprint: its holes are empty (photos 37, 38).")
part("JP3", "Jumper", "Jumper_2_Bridged", 322.58, 165.1, "wire link",
     {"1": "V_RAW", "2": "V_RAW"}, "Read (wire link); both pads traced",
     silk="J3 (read upside down)", photos="9, 10", notes="Carries V_RAW from the K1 coil feed to D5 and the buzzer.")
part("JP2", "Jumper", "Jumper_2_Bridged", 322.58, 177.8, "wire link",
     {"1": "V_RAW", "2": "V_RAW"}, "Read (wire link beside U2); both pads traced",
     silk="not read", photos="9, 10", notes="Vertical wire next to U2 on the component side. Joins the U2 input / E3 + land to the K1 coil feed.")
# --- Display board ------------------------------------------------------------
DB = "Display board"
# U101 pin numbers follow the SH79F3283 LQFP-44 pinout (datasheet table 4.1). VDD, VSS, the four
# debug pins, BUZ (P5.3/BUZ) and the COM/SEG pins follow from the datasheet; which port drives the
# relay, backlight, keys, ADC and pads 5/6 is a placeholder (see U101_PINS).
U101_PINS = {  # number: (name, net, basis)
    "12": ("VDD", "VDD", "datasheet"), "7": ("VSS", "GND", "datasheet"),
    "27": ("P1.0/TDO", "ISP_O", "datasheet; lead goes to a via (photo 32)"), "28": ("P1.1/TMS", "ISP_S", "datasheet; lead goes to a via (photo 32)"),
    "29": ("P1.2/TDI", "ISP_I", "datasheet; lead goes to a via (photo 32)"), "30": ("P1.3/TCK", "ISP_K", "datasheet"),
    "11": ("P5.3/BUZ", "BUZZER", "datasheet function"),
    "18": ("P4.0/AN0", "ADC_NTC", "placeholder"), "1": ("P0.2", "RELAY", "placeholder"),
    "2": ("P0.3/PWM0A", "BL_CTRL", "placeholder"),
    "17": ("P4.1", "KEY1", "placeholder"), "16": ("P4.2", "KEY2", "placeholder"),
    "15": ("P4.3", "KEY3", "placeholder"), "4": ("P0.5", "KEY4", "placeholder"),
    "3": ("P0.4", "HDR5", "placeholder"), "13": ("P4.5", "HDR6", "placeholder"),
    "6": ("P0.7/XTALX1", "XTALX1", "inferred (two plated holes beside C3, photo 31)"),
    "5": ("P0.6/XTALX2", "XTALX2", "inferred (two plated holes beside C3, photo 31)"),
}
# LCD glass pins, traced on the top copper in photo 32 (glass pin 1 is the end furthest from R4).
LCD_TRACE = [("44", "P0.1/SEG18"), ("43", "P0.0/SEG17"), ("42", "P2.7/SEG16"), ("41", "P2.6/SEG15"),
             ("40", "P2.5/SEG14"), ("39", "P2.4/SEG13"), ("38", "P2.3/SEG12"), ("26", "P3.0/COM1"),
             ("25", "P3.1/COM2"), ("24", "P3.2/COM3"), ("23", "P3.3/COM4"), ("22", "P3.4/COM5/SEG28"),
             ("21", "P3.5/COM6/SEG27"), ("20", "P3.6/COM7/SEG26"), ("19", "P3.7/COM8/SEG25")]
for _i, (_n, _nm) in enumerate(LCD_TRACE, start=1):
    U101_PINS[_n] = (_nm, f"LCD{_i}", "traced (photo 32)")
for _n, _nm in [("8", "P5.0/XTAL1"), ("9", "P5.1/XTAL2"), ("10", "P5.2/RST"), ("14", "P4.4/AVREF"),
                ("31", "P1.4/SEG5"), ("32", "P1.5/SEG6"), ("33", "P1.6/SEG7"), ("34", "P1.7/SEG8"),
                ("35", "P2.0/SEG9"), ("36", "P2.1/SEG10"), ("37", "P2.2/SEG11")]:
    U101_PINS[_n] = (_nm, None, "no top-side track (photo 32); underside not visible")
assert sorted(U101_PINS, key=int) == [str(n) for n in range(1, 45)]
part("U101", "fan-controller", "MCU_LCD_44_Unmarked", 434.34, 116.84, "SH79F3283? (inferred)",
     {n: v[1] for n, v in U101_PINS.items()},
     "Read (44 leads, no marking); part number and all pin functions inferred", silk="IC1", photos="15, 27-33",
     notes="Unmarked LQFP-44, mounted at 45 degrees. Best guess Sino Wealth SH79F3283 (8051 with LCD driver): the ISP header G K I O S V matches its 4-wire debug port TCK/TDI/TDO/TMS (P1.3/P1.2/P1.0/P1.1). Pin numbers follow its LQFP-44 pinout, with pin 1 at the corner marked by the package dimple (photo 32). The 15 LCD tracks land on its COM1-8 and SEG12-18 pins and P1.0-P1.2 go to vias, which fits this pinout; see U101_PINS for which pins are still placeholders.", board=DB)
part("DS101", "fan-controller", "LCD_Segment_15pin", 528.32, 116.84, "segment LCD",
     {str(i): f"LCD{i}" for i in range(1, 16)}, "Read (15 pins counted); every pin traced to IC1 on photo 32",
     silk="(glass)", photos="14, 30, 32, 44", notes="Silkscreen under the glass shows JET, CLOCK and digit outlines (photo 44).", board=DB)
part("J101", "Connector_Generic", "Conn_01x06", 424.18, 205.74, "ISP V S O I K G",
     {"1": "VDD", "2": "ISP_S", "3": "ISP_O", "4": "ISP_I", "5": "ISP_K", "6": "GND"},
     "Read (labels, V is the square pad); G traced towards Q1; others inferred",
     silk="G K I O S V", photos="27-29", notes="Pin 1 = V (square pad).", board=DB)
part("C102", "Device", "C_Polarized", 375.92, 210.82, "470uF 10V",
     {"1": "VDD", "2": "GND"}, "Read (sleeve); nets inferred", silk="(none seen)", photos="27, 30", board=DB)
part("C101", "Device", "C", 396.24, 210.82, "not read",
     {"1": "VDD", "2": "GND"}, "Read (label; small dark part between the joint pads and the relay); nets inferred", silk="C1", photos="30, 31, 33", board=DB)
part("C103", "Device", "C", 396.24, 228.6, "not read",
     {"1": "XTALX1", "2": "GND"}, "Read (one of two 0603-size parts inside the C3 outline); nets inferred", silk="C3", photos="31, 32",
     notes="Probably a crystal load capacitor: it sits next to the two plated holes that would hold a 32.768 kHz crystal.", board=DB)
part("C104", "Device", "C", 406.4, 228.6, "not read",
     {"1": "XTALX2", "2": "GND"}, "Read (the second 0603-size part inside the C3 outline); nets inferred", silk="C3", photos="31, 32",
     notes="Probably the other crystal load capacitor.", board=DB)
part("Y101", "Device", "Crystal", 416.56, 228.6, "32.768 kHz? (not seen)",
     {"1": "XTALX1", "2": "XTALX2"}, "Inferred: two plated holes beside C3 with solder and no part on top (photo 31)", silk="(none seen)", photos="31",
     notes="A clock product needs a watch crystal; the part would be on the underside, which can't be seen.", board=DB)
part("R104", "Device", "R", 375.92, 160.02, "10k (103)",
     {"1": "ADC_NTC", "2": "GND"}, "Read (marking 103, clear in photos 29 and 32); pad 2 traced to header G", silk="R4", photos="27, 28, 29, 32", board=DB,
     notes="Lower leg of the probe divider: pad 2 has a track to J101 G (photos 27, 28).")
part("R103", "Device", "R", 391.16, 172.72, "47k (473)",
     {"1": "NTC_SENSE", "2": "ADC_NTC"}, "Read (marking 473); nets inferred", silk="R3", photos="27, 29, 31", board=DB,
     notes="Series resistor into the ADC pin (inferred).")
for i, (lab, net) in enumerate([("1 CLOCK SET", "KEY1"), ("2. TEMP SET", "KEY2"), ("3. UP", "KEY3"), ("4. DOWN", "KEY4")]):
    part(f"SW10{i+1}", "Switch", "SW_Push", 487.68, 172.72 + i * 12.7, lab,
         {"1": net, "2": "GND"}, "Read (front panel label); nets inferred",
         silk="(front panel)", photos="9, 45-49", board=DB)
part("R101", "Device", "R", 508.0, 236.22, "5.6k? (562)",
     {"1": "Q101_B", "2": "BL_CTRL"}, "Read (marking 562, upside down, so possibly 295); pads traced", silk="R1", photos="27", board=DB)
part("Q101", "Transistor_BJT", "Q_NPN_BEC", 538.48, 236.22, "NPN? SOT-23",
     {"1": "Q101_B", "2": "GND", "3": "BL_C"}, "Read (label); pad 2 (emitter) traced to header G, pads 1 and 3 traced; NPN inferred",
     silk="Q1", photos="27", board=DB)
part("R102", "Device", "R", 563.88, 198.12, "68R (680)",
     {"1": "BL_K", "2": "BL_C"}, "Read (marking 680); pads traced", silk="R2", photos="27", board=DB,
     notes="Current limit for the backlight LED, between its cathode and Q101.")
part("D101", "Device", "LED", 563.88, 223.52, "LED?",
     {"2": "VDD", "1": "BL_K"}, "Read (footprint); cathode traced to R102, anode to VDD probable (flux hides part of the copper)", silk="(round outline)", photos="27", board=DB,
     notes="Probably the LCD backlight LED.")

