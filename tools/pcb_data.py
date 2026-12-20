# SPDX-License-Identifier: Apache-2.0
"""Where every part sits on the two photographed boards.

Power board: positions are measured on photo 9 (solder side) after
straightening it with a perspective transform onto an 88 x 52 mm rectangle.
The size comes from part spacings: the relay's 12 mm coil-pin spacing, the
5 mm screw-terminal pitch, the 2.54 mm joint pitch and the buzzer's pins;
these agree to about 5 %. Coordinates here are in that solder-side view
(xb to the right, yb down, origin at the top-left corner of photo 9); the
PCB is drawn from the component side, so x is mirrored there.

Display board: only the component side near the MCU end was photographed
(photos 27 and 28), at an angle. Positions are measured along the board
(X, from the end under the backup cell) and across it (Y, from the LCD-pin
edge), scaled by the 2.54 mm pitch of the ISP holes and LCD pins. Everything
beyond those photos is a placeholder.

Each footprint is either a KiCad library footprint ("lib") fitted to the
measured pads, or a footprint drawn here from the measured pads ("custom")
because no library part matches what was photographed.
"""

BOARD_W, BOARD_H = 88.0, 52.0        # power board, mm (about +-5 %)
DISP_W, DISP_H = 125.0, 32.0         # display board, mm (rough; from photo 10 and 27)

# ---------------------------------------------------------------------------
# Power board pads, solder-side view (xb, yb) in mm, read off the straightened photo 9
# side: "F" = part on the component side (through-hole), "B" = SMD part on the solder side
# ---------------------------------------------------------------------------
POWER = {
    # ref: dict(kind, side, pads {num: (xb, yb)}, extra)
    "P5": dict(kind="terminal", side="F", pads={"1": (11.5, 3.5), "2": (16.5, 3.5)}),
    "P4": dict(kind="terminal", side="F", pads={"1": (31.2, 3.5), "2": (36.3, 3.5)}),
    "P3": dict(kind="terminal", side="F", pads={"1": (56.8, 3.75), "2": (61.6, 3.75)}),
    "T1": dict(kind="transformer", side="F",
               pads={"1": (11.0, 12.6), "2": (27.1, 12.7), "4": (10.4, 33.1), "3": (27.1, 33.1)},
               body=(4.0, 9.5, 34.0, 36.5)),
    "K1": dict(kind="lib", lib="Relay_SPST_SANYOU_SRD_Series_Form_A", side="F",
               pads={"1": (43.8, 25.7), "2": (37.9, 23.6), "5": (49.6, 23.6), "3": (38.25, 11.75)}),
    "BD1": dict(kind="smd4", side="B",
                pads={"3": (19.6, 34.2), "4": (23.4, 34.2), "1": (19.8, 40.6), "2": (22.7, 40.6)}),
    "R7": dict(kind="lib", lib="R_1206_3216Metric", side="B", pads={"1": (25.0, 40.8), "2": (25.0, 44.6)}),
    "E3": dict(kind="radial", side="F", pads={"1": (31.25, 43.1), "2": (29.2, 40.5)}, dia=8.0),
    "U2": dict(kind="to92", side="F", pads={"1": (39.1, 33.1), "2": (39.0, 35.4), "3": (38.9, 37.5)}),
    "C1": dict(kind="lib", lib="C_1206_3216Metric", side="B", pads={"1": (34.8, 38.4), "2": (34.8, 35.0)}),
    "D4": dict(kind="lib", lib="D_MiniMELF", side="B", pads={"2": (43.9, 33.0), "1": (43.9, 37.3)}),
    "D5": dict(kind="lib", lib="D_MiniMELF", side="B", pads={"2": (51.4, 26.25), "1": (55.6, 26.25)}),
    "Q3": dict(kind="lib", lib="SOT-23", side="B", pads={"3": (52.0, 29.0), "1": (51.0, 32.0), "2": (52.95, 32.0)}),
    "R4": dict(kind="lib", lib="R_1206_3216Metric", side="B", pads={"2": (49.05, 34.4), "1": (49.05, 38.6)}),
    "JP3": dict(kind="link", side="F", pads={"1": (47.1, 32.6), "2": (55.0, 32.6)}),
    "JP2": dict(kind="link", side="F", pads={"1": (41.3, 30.4), "2": (41.5, 37.6)}),
    "BZ1": dict(kind="buzzer", side="F", pads={"1": (58.7, 34.4), "2": (63.5, 39.2)}, dia=12.0),
    "Q4": dict(kind="lib", lib="SOT-23", side="B", pads={"1": (59.7, 42.3), "2": (59.7, 44.2), "3": (63.25, 43.25)}),
    "R5": dict(kind="lib", lib="R_1206_3216Metric", side="B", pads={"1": (54.7, 41.9), "2": (58.0, 41.9)}),
    "J10": dict(kind="joint", side="F", pads={str(k): (36.7 + 2.49 * (k - 1), 44.2) for k in range(1, 8)}),
    "P1": dict(kind="tab", side="F", pads={"1": (8.8, 46.0), "2": (11.3, 46.0), "3": (13.8, 46.0)}, land=(5.5, 41.5, 17.0, 50.5)),
    "P2": dict(kind="tab", side="F", pads={"1": (73.5, 46.3), "2": (76.0, 46.3), "3": (78.5, 46.3)}, land=(70.3, 41.9, 81.6, 50.7)),
    "E5": dict(kind="radial", side="F", pads={"1": (81.4, 40.0), "2": (81.4, 37.1)}, dia=5.0),
    "R1": dict(kind="axial", side="F", pads={"1": (76.2, 40.0), "2": (76.2, 25.3)}),
    "BT1": dict(kind="cell", side="F", pads={"1": (76.4, 20.4), "2": (76.6, 4.0)}),
    "R6": dict(kind="lib", lib="R_1206_3216Metric", side="B", pads={"1": (58.7, 9.1), "2": (54.9, 9.1)}),
    "C4": dict(kind="lib", lib="C_0805_2012Metric", side="B", pads={"1": (61.4, 9.1), "2": (64.1, 9.1)}),
    "JP1": dict(kind="link", side="F", pads={"1": (53.8, 16.5), "2": (63.5, 16.5)}),
}
POWER_HOLES = [(3.0, 3.0, "inferred: hidden under the bracket screw"), (84.9, 4.2, "measured"),
               (85.0, 48.5, "measured"), (2.7, 48.5, "measured")]
# U-shaped isolation slot round the relay COM pin (solder-side view), outline points
RELAY_SLOT = [(40.0, 21.2), (41.0, 21.2), (41.0, 27.6), (46.7, 27.6), (46.7, 21.2), (47.7, 21.2),
              (47.7, 28.4), (40.0, 28.4)]

# Copper on the solder side comes from tools/photo_copper.json (made by photo_trace.py from
# photo 9). These short tracks add the joins the photo cannot show as copper: pads that touch
# directly, and joins hidden under a solder blob or a silkscreen outline.
# (from pad, to pad, via points in the solder-side view, width, basis)
POWER_TRACKS = [
    (("Q3", "1"), ("R4", "2"), [(51.0, 33.2), (49.85, 34.4)], 0.5, "pads touch"),
    (("R5", "2"), ("Q4", "1"), [], 0.5, "pads touch"),
    (("BD1", "2"), ("R7", "1"), [], 0.6, "short copper between the pads, probable"),
    (("R7", "1"), ("E3", "2"), [(27.0, 40.8)], 0.6, "copper from E3 - stops at R7's outline, probable"),
    (("JP3", "2"), ("BZ1", "1"), [(56.6, 33.6)], 0.6, "narrow neck, probable"),
    (("U2", "3"), ("JP2", "2"), [], 1.0, "one solder blob covers both"),
]
POWER_TEXT = [("LF5390B 1405 V1.0 20150302", 64.0, 22.5)]

# ---------------------------------------------------------------------------
# Display board, component side: X along the board from the screw end, Y across from the
# LCD-pin edge (Y grows away from the LCD pins). gen_pcb.dw() draws +Y upwards, so the
# drawing is the component side as photographed (photos 27, 28, 31, 32), not a mirror image.
# rot is the KiCad rotation in that drawing.
# basis: "photo 27/28" = measured; "placeholder" = not photographed
# ---------------------------------------------------------------------------
DISPLAY = {
    "DS101": dict(lib="PinHeader_1x15_P2.54mm_Vertical", x=82.1, y=2.7, rot=270, basis="photo 28 (pin column)"),
    "U101": dict(lib="LQFP-44_10x10mm_P0.8mm", x=62.8, y=13.65, rot=225, basis="photo 28 (centre fitted to the visible leads; photos 27 and 28 give 39-50 deg, so 45 deg is assumed); pin 1 at the corner with the package dimple (photo 32)"),
    "R104": dict(lib="R_1206_3216Metric", x=43.6, y=13.8, rot=270, basis="photo 28 (1206 part marked 103 under silkscreen R4, centre picked on the photo)"),
    "R103": dict(lib="R_1206_3216Metric", x=43.65, y=19.25, rot=270, basis="photo 28 (1206 part under silkscreen R3, centre picked on the photo)"),
    "J101": dict(lib="PinHeader_1x06_P2.54mm_Vertical", x=28.1, y=16.8, rot=0, basis="photos 27 and 28"),
    "C102": dict(lib="CP_Radial_D6.3mm_P2.50mm", x=32.27, y=24.22, rot=0, basis="photo 27 (lying on its side; its GND pad is seen where R104's second GND track ends, the other lead is hidden and assumed 2.5 mm away)"),
    "R102": dict(lib="R_2010_5025Metric", x=15.46, y=10.78, rot=270, basis="photo 27 (part marked 680, about 5.5-6 mm end to end, so 2010 assumed; ends picked on the photo)"),
    "Q101": dict(lib="SOT-23", x=13.25, y=6.3, rot=90, basis="photo 27 (pads picked on the photo: one pad on one side, two on the other; read as a top view, pad 1 is the base)"),
    "R101": dict(lib="R_1206_3216Metric", x=9.45, y=4.9, rot=270, basis="photo 27 (1206 part, pads picked on the photo)"),
    "D101": dict(lib="LED_D3.0mm", x=8.0, y=14.05, rot=270, basis="photo 27 (two pads picked on the photo; which is the cathode is inferred)"),
    "C101": dict(lib="C_0805_2012Metric", x=66.5, y=24.0, rot=90, basis="photo 31 (estimated from the chip and the LCD pin pitch, about +-1 mm)"),
    "C103": dict(lib="C_0603_1608Metric", x=73.5, y=18.4, rot=0, basis="photo 31 (upper part in the C3 outline, estimated, about +-1 mm)"),
    "C104": dict(lib="C_0603_1608Metric", x=73.5, y=16.6, rot=0, basis="photo 31 (lower part in the C3 outline, estimated, about +-1 mm)"),
    "Y101": dict(lib="Crystal_C26-LF_D2.1mm_L6.5mm_Vertical", side="B", x=70.1, y=18.5, rot=270, basis="photo 31 (two plated holes beside C3, estimated; the crystal itself is assumed to be on the underside)"),
    "SW101": dict(lib="SW_PUSH_6mm", x=87.0, y=12.0, rot=0, basis="placeholder"),
    "SW102": dict(lib="SW_PUSH_6mm", x=97.0, y=12.0, rot=0, basis="placeholder"),
    "SW103": dict(lib="SW_PUSH_6mm", x=107.0, y=12.0, rot=0, basis="placeholder"),
    "SW104": dict(lib="SW_PUSH_6mm", x=117.0, y=12.0, rot=0, basis="placeholder"),
}
# Display board top copper: the 15 tracks from U101 to the LCD pins. Which lead goes to which
# pin is traced on photos 31 and 32; the bends were read off photo 28 (overlay pixels) and mapped
# back to display-board coordinates with the same fit gen_overlay.py uses.
DISPLAY_TRACKS = [
    (("U101", "44"), ("DS101", "1"), [(70.56, 11.43), (80.79, 11.14), (82.93, 8.85), (81.86, 3.58)], 0.25, "photo 28"),
    (("U101", "43"), ("DS101", "2"), [(70.12, 10.68), (78.81, 10.46), (80.52, 8.53), (79.63, 3.52)], 0.25, "photo 28"),
    (("U101", "42"), ("DS101", "3"), [(70.00, 9.66), (75.42, 9.55), (77.67, 6.92), (77.02, 3.59)], 0.25, "photo 28"),
    (("U101", "41"), ("DS101", "4"), [(70.24, 8.11), (72.91, 8.06), (74.92, 5.76), (74.57, 3.56)], 0.25, "photo 28"),
    (("U101", "40"), ("DS101", "5"), [(69.06, 8.13), (72.14, 4.29)], 0.25, "photo 28"),
    (("U101", "39"), ("DS101", "6"), [(69.70, 6.17), (69.42, 3.62)], 0.25, "photo 28"),
    (("U101", "38"), ("DS101", "7"), [(67.68, 7.08), (67.05, 3.75)], 0.25, "photo 28"),
    (("U101", "26"), ("DS101", "8"), [(56.37, 9.73), (55.89, 7.06), (57.49, 5.30), (59.20, 5.30), (59.84, 4.95), (60.76, 4.95), (61.28, 4.35), (63.16, 4.35), (64.32, 3.29)], 0.25, "photo 28"),
    (("U101", "25"), ("DS101", "9"), [(55.65, 10.15), (55.01, 6.54), (56.60, 4.71), (59.00, 4.71), (59.50, 4.20), (60.60, 4.20), (61.20, 3.70)], 0.25, "photo 28"),
    (("U101", "24"), ("DS101", "10"), [(54.97, 10.62), (54.20, 6.06), (55.80, 4.24), (57.96, 4.22), (58.86, 3.26)], 0.25, "photo 28"),
    (("U101", "23"), ("DS101", "11"), [(54.18, 10.98), (53.16, 5.53), (54.78, 3.79), (56.11, 3.74), (56.66, 3.03)], 0.25, "photo 28"),
    (("U101", "22"), ("DS101", "12"), [(55.08, 15.76), (54.12, 15.77), (53.28, 14.94), (52.01, 4.70), (53.59, 3.12)], 0.25, "photo 28"),
    (("U101", "21"), ("DS101", "13"), [(55.46, 16.56), (53.41, 16.58), (52.43, 15.63), (50.88, 3.22)], 0.25, "photo 28"),
    (("U101", "20"), ("DS101", "14"), [(55.74, 17.38), (52.56, 17.44), (50.00, 14.98), (48.73, 3.53)], 0.25, "photo 28"),
    (("U101", "19"), ("DS101", "15"), [(56.16, 18.10), (50.64, 18.20), (47.36, 15.07), (46.51, 3.55)], 0.25, "photo 28"),
]
# Vias seen on the display board's top side (photos 27, 28, 31, 32), as (name, x, y, net, basis).
# net None: the via's net isn't known (the underside can't be photographed).
DISPLAY_VIAS = [
    ("V27", 56.98, 8.05, "ISP_O", "photo 28: via beside U101 pin 27"),
    ("V28", 57.44, 7.04, "ISP_S", "photo 28: via beside U101 pin 28"),
    ("V29", 58.27, 6.09, "ISP_I", "photo 28: via beside U101 pin 29"),
    ("VU1", 59.36, 20.70, None, "photos 27, 28, 31, 32: one of three vias about 1 mm outside U101's leads near pins 14-17; which pins they join isn't clear"),
    ("VU2", 58.52, 19.86, None, "photos 27, 28, 31, 32: second of the three"),
    ("VU3", 57.68, 19.02, None, "photos 27, 28, 31, 32: third of the three"),
    ("VADC", 43.6, 16.55, "ADC_NTC", "photos 27, 28: via between R103 and R104"),
    ("VNTC", 45.7, 5.3, "NTC_SENSE", "photos 27, 28: via beside LCD pin 15 at the end of R103's track"),
    ("VBL", 70.33, 14.03, "BL_CTRL", "photos 28, 31, 32: the white dot just off U101's pin-1 corner, where R101's long track ends"),
]
# Other top-side copper on the display board, read off photos 27 and 28 (same format as DISPLAY_TRACKS;
# ("VIA", name) is one of DISPLAY_VIAS).
DISPLAY_TRACKS_OTHER = [
    (("U101", "27"), ("VIA", "V27"), [(57.59, 9.57)], 0.25, "photo 28"),
    (("U101", "28"), ("VIA", "V28"), [(58.16, 9.01)], 0.25, "photo 28"),
    (("U101", "29"), ("VIA", "V29"), [(58.72, 8.44)], 0.25, "photo 28"),
    (("R103", "2"), ("VIA", "VADC"), [], 0.4, "photos 27, 28"),
    (("VIA", "VADC"), ("R104", "1"), [], 0.4, "photos 27, 28"),
    (("R103", "1"), ("VIA", "VNTC"), [(45.9, 20.71), (45.9, 5.5)], 0.3, "photos 27, 28: runs just past R3 and R4"),
    (("R104", "2"), ("J101", "6"), [(43.6, 5.3), (29.5, 5.3)], 0.5, "photos 27, 28"),
    (("J101", "6"), ("Q101", "2"), [(26.7, 5.3), (15.4, 5.3)], 0.5, "photo 27"),
    (("J101", "1"), ("D101", "2"), [(24.2, 17.0), (3.5, 17.0), (3.5, 9.2), (7.0, 9.2)], 0.8, "photo 27: wide track round the left of the LED"),
    (("R102", "1"), ("D101", "1"), [(15.5, 14.9), (9.2, 14.9)], 0.8, "photo 27: copper area round the left of the LED outline"),
    (("R104", "2"), ("C102", "2"), [(41.84, 12.91), (33.81, 19.54)], 0.4, "photos 27, 28: second GND track from R104 to C102's pad"),
    (("R102", "2"), ("Q101", "3"), [], 0.5, "photo 27"),
    (("Q101", "1"), ("R101", "1"), [], 0.4, "photo 27"),
    (("R101", "2"), ("VIA", "VBL"), [(9.66, 0.9), (83.4, 0.9), (84.9, 7.6), (81.2, 13.9), (73.0, 14.0)], 0.3,
     "photos 27, 28: along the board edge outside the LCD pins, back across to the dot at U101's corner"),
]
DISPLAY_HOLES = [(2.5, 26.1, "photo 27"), (2.5, 4.8, "photo 27")]
DISPLAY_SEEN = (0.0, 0.0, 85.0, DISP_H)   # the part of the display board the photos show

LIB_DIRS = {
    "Relay_SPST_SANYOU_SRD_Series_Form_A": "Relay_THT", "R_0805_2012Metric": "Resistor_SMD",
    "R_1206_3216Metric": "Resistor_SMD", "R_2010_5025Metric": "Resistor_SMD", "C_0805_2012Metric": "Capacitor_SMD", "C_0603_1608Metric": "Capacitor_SMD", "Crystal_C26-LF_D2.1mm_L6.5mm_Vertical": "Crystal", "C_1206_3216Metric": "Capacitor_SMD", "D_MiniMELF": "Diode_SMD",
    "SOT-23": "Package_TO_SOT_SMD", "LQFP-44_10x10mm_P0.8mm": "Package_QFP",
    "PinHeader_1x15_P2.54mm_Vertical": "Connector_PinHeader_2.54mm",
    "PinHeader_1x06_P2.54mm_Vertical": "Connector_PinHeader_2.54mm",
    "CP_Radial_D6.3mm_P2.50mm": "Capacitor_THT", "LED_D3.0mm": "LED_THT", "SW_PUSH_6mm": "Button_Switch_THT",
}


def footprint_id(ref):
    """The footprint name used in both the schematic and the PCB."""
    if ref in POWER:
        d = POWER[ref]
        if d["kind"] == "lib":
            return f'{LIB_DIRS[d["lib"]]}:{d["lib"]}'
        return f"fan-controller:LF5390B_{ref}_{d['kind']}"
    if ref in DISPLAY:
        lib = DISPLAY[ref]["lib"]
        return f"{LIB_DIRS[lib]}:{lib}"
    return ""
