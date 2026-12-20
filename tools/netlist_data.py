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
    "NTC_J1": ("Traced", "R6 to one pad of wire link J1, photo 9."),
    "NTC_SENSE": ("Partly traced", "Other pad of wire link J1 to C4, photo 9. On to header pin N inferred."),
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
     {"1": "NTC_A", "2": "GND"}, "Read (terminal); use stated by Tim; pins traced",
     photos="9, 10, 11, 12", notes="Red and blue crimped wires to the temperature probe (Tim). Probe type not seen; a 10k NTC is the usual part (inferred).")
part("R6", "Device", "R", 233.68, 187.96, "100R (101)",
     {"1": "NTC_A", "2": "NTC_J1"}, "Read (marking 101); both ends traced", photos="9")
part("JP1", "Jumper", "Jumper_2_Bridged", 256.54, 182.88, "wire link",
     {"1": "NTC_J1", "2": "NTC_SENSE"}, "Read (wire link on top side); both pads traced",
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
part("U101", "fan-controller", "MCU_LCD_44_Unmarked", 434.34, 116.84, "SH79F3283? (inferred)",
     {"VDD": "VDD", "VSS": "GND", "ADC": "ADC_NTC", "RLY": "RELAY", "BUZ": "BUZZER",
      "KEY1": "KEY1", "KEY2": "KEY2", "KEY3": "KEY3", "KEY4": "KEY4", "BL": "BL_CTRL",
      "ISP_K": "ISP_K", "ISP_I": "ISP_I", "ISP_O": "ISP_O", "ISP_S": "ISP_S",
      "IO5": "HDR5", "IO6": "HDR6", **{f"LCD{i}": f"LCD{i}" for i in range(1, 16)}},
     "Read (44 leads, no marking); part number and all pin functions inferred", silk="IC1", photos="15, 27-33",
     notes="Unmarked LQFP-44. Best guess Sino Wealth SH79F3283 (8051 with LCD driver): the ISP header G K I O S V matches its 4-wire debug port TCK/TDI/TDO/TMS (P1.3/P1.2/P1.0/P1.1). Pin names are functions, not package pin numbers.", board=DB)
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
part("Q101", "Transistor_BJT", "Q_NPN_BEC", 538.48, 236.22, "NPN? SOT-23",
     {"1": "Q101_B", "3": "BL_K", "2": "GND"}, "Read (label); emitter towards header G seen; rest inferred",
     silk="Q1", photos="27", board=DB)
part("R102", "Device", "R", 563.88, 198.12, "68R (680)",
     {"1": "VDD", "2": "BL_A"}, "Read (marking 680); nets inferred", silk="R2", photos="27", board=DB)
part("D101", "Device", "LED", 563.88, 223.52, "LED?",
     {"2": "BL_A", "1": "BL_K"}, "Read (footprint); LED and nets inferred", silk="(round outline)", photos="27", board=DB,
     notes="Probably the LCD backlight LED.")

