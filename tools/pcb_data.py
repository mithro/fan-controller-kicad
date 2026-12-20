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
                pads={"3": (19.6, 34.2), "4": (23.4, 34.2), "2": (19.8, 40.6), "1": (22.7, 40.6)}),
    "R7": dict(kind="lib", lib="R_1206_3216Metric", side="B", pads={"1": (25.0, 40.8), "2": (25.0, 44.6)}),
    "E3": dict(kind="radial", side="F", pads={"1": (31.25, 43.1), "2": (29.2, 40.5)}, dia=8.0),
    "U2": dict(kind="to92", side="F", pads={"1": (39.1, 33.1), "2": (39.0, 35.4), "3": (38.9, 37.5)}),
    "C1": dict(kind="lib", lib="C_1206_3216Metric", side="B", pads={"1": (34.8, 38.4), "2": (34.8, 35.0)}),
    "D4": dict(kind="lib", lib="D_MiniMELF", side="B", pads={"2": (43.9, 33.0), "1": (43.9, 37.3)}),
    "D5": dict(kind="lib", lib="D_MiniMELF", side="B", pads={"2": (51.4, 26.25), "1": (55.6, 26.25)}),
    "Q3": dict(kind="lib", lib="SOT-23", side="B", pads={"3": (52.0, 29.0), "1": (51.0, 32.0), "2": (52.95, 32.0)}),
    "R4": dict(kind="lib", lib="R_1206_3216Metric", side="B", pads={"2": (49.05, 34.4), "1": (49.05, 38.6)}),
    "JP3": dict(kind="link", side="F", pads={"1": (47.1, 32.6), "2": (55.0, 32.6)}),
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

# Copper followed in photo 9 (solder side). Zones for the wide mains areas and
# islands, tracks for the thin ones. Anything not listed here was not followed
# and stays as a ratsnest line in the PCB.
POWER_ZONES = [
    ("MAINS_L", [(7.0, 0.8), (12.6, 0.8), (12.6, 18.6), (29.5, 18.6), (36.8, 11.0), (39.8, 10.4), (40.0, 13.0),
                 (31.2, 22.9), (7.0, 22.9)]),
    ("MAINS_N", [(15.2, 0.8), (32.6, 0.8), (32.6, 7.4), (30.1, 10.0), (30.1, 15.3), (22.0, 15.3), (19.6, 12.9),
                 (19.6, 7.8), (17.8, 6.0), (15.2, 6.0)]),
    ("FAN_L_SW", [(34.9, 0.8), (45.3, 0.8), (45.3, 27.2), (42.0, 27.2), (42.0, 5.6), (34.9, 5.6)]),
    ("AC1", [(1.2, 31.6), (20.4, 31.6), (20.4, 35.2), (16.4, 35.2), (14.4, 38.5), (1.2, 38.5)]),
    ("AC2", [(21.7, 31.6), (30.3, 31.6), (30.3, 35.2), (21.7, 35.2)]),
    ("GND", [(59.3, 0.8), (87.2, 0.8), (87.2, 38.6), (79.4, 38.6), (79.4, 8.4), (66.2, 8.4), (66.2, 10.8),
             (62.7, 10.8), (62.7, 7.0), (59.3, 7.0)]),
    ("VDD", [(70.0, 38.9), (83.4, 38.9), (83.4, 51.2), (70.0, 51.2)]),
    ("BAT+", [(74.4, 18.4), (78.3, 18.4), (78.3, 26.7), (74.4, 26.7)]),
]
# tracks: (from pad, to pad, via points in the solder-side view, width)
POWER_TRACKS = [
    (("K1", "5"), ("D5", "2"), [(51.4, 25.4)], 0.8),
    (("D5", "2"), ("Q3", "3"), [(52.0, 27.2)], 0.8),
    (("Q3", "1"), ("R4", "2"), [(51.0, 33.2), (49.85, 34.4)], 0.5),
    (("R5", "2"), ("Q4", "1"), [], 0.5),
    (("BZ1", "2"), ("Q4", "3"), [(63.5, 41.8)], 0.8),
    (("J10", "4"), ("R5", "1"), [(44.17, 41.4), (53.9, 41.4)], 0.6),
    (("P3", "1"), ("R6", "1"), [(56.8, 6.6), (58.7, 8.0)], 0.6),
    (("R6", "2"), ("JP1", "1"), [(53.8, 10.4)], 0.6),
    (("C4", "1"), ("JP1", "2"), [(61.4, 12.2), (63.5, 14.3)], 0.6),
    (("BD1", "1"), ("R7", "1"), [], 0.6),
    (("U2", "1"), ("D4", "2"), [(41.0, 33.0)], 0.6),
    (("U2", "2"), ("C1", "2"), [(36.2, 35.4), (35.8, 35.0)], 0.6),
]
POWER_TEXT = [("LF5390B 1405 V1.0 20150302", 64.0, 22.5)]

# ---------------------------------------------------------------------------
# Display board, component side: (X along the board, Y across from the LCD-pin edge), rotation
# basis: "photo 27/28" = measured; "placeholder" = not photographed
# ---------------------------------------------------------------------------
DISPLAY = {
    "DS101": dict(lib="PinHeader_1x15_P2.54mm_Vertical", x=82.1, y=2.7, rot=270, basis="photo 28 (pin column)"),
    "U101": dict(lib="LQFP-44_10x10mm_P0.8mm", x=61.2, y=13.1, rot=45, basis="photo 28"),
    "R104": dict(lib="R_0805_2012Metric", x=42.5, y=13.1, rot=90, basis="photo 28 (silkscreen R4)"),
    "R103": dict(lib="R_0805_2012Metric", x=42.5, y=18.9, rot=90, basis="photo 28 (silkscreen R3)"),
    "J101": dict(lib="PinHeader_1x06_P2.54mm_Vertical", x=28.1, y=16.8, rot=180, basis="photos 27 and 28"),
    "C102": dict(lib="CP_Radial_D6.3mm_P2.50mm", x=29.0, y=24.5, rot=0, basis="photo 27 (lying on its side)"),
    "R102": dict(lib="R_0805_2012Metric", x=15.6, y=11.4, rot=90, basis="photo 27 (silkscreen R2)"),
    "Q101": dict(lib="SOT-23", x=13.1, y=5.7, rot=0, basis="photo 27 (silkscreen Q1)"),
    "R101": dict(lib="R_0805_2012Metric", x=9.6, y=4.8, rot=90, basis="photo 27 (silkscreen R1)"),
    "D101": dict(lib="LED_D3.0mm", x=6.6, y=13.0, rot=0, basis="photo 27 (round outline)"),
    "C101": dict(lib="C_0805_2012Metric", x=72.0, y=22.0, rot=0, basis="placeholder (seen in photos 30 and 33, not measured)"),
    "SW101": dict(lib="SW_PUSH_6mm", x=86.0, y=12.0, rot=0, basis="placeholder"),
    "SW102": dict(lib="SW_PUSH_6mm", x=96.0, y=12.0, rot=0, basis="placeholder"),
    "SW103": dict(lib="SW_PUSH_6mm", x=106.0, y=12.0, rot=0, basis="placeholder"),
    "SW104": dict(lib="SW_PUSH_6mm", x=116.0, y=12.0, rot=0, basis="placeholder"),
}
DISPLAY_HOLES = [(2.5, 26.1, "photo 27"), (2.5, 4.8, "photo 27")]
DISPLAY_SEEN = (0.0, 0.0, 85.0, DISP_H)   # the part of the display board the photos show

LIB_DIRS = {
    "Relay_SPST_SANYOU_SRD_Series_Form_A": "Relay_THT", "R_0805_2012Metric": "Resistor_SMD",
    "R_1206_3216Metric": "Resistor_SMD", "C_0805_2012Metric": "Capacitor_SMD", "C_1206_3216Metric": "Capacitor_SMD", "D_MiniMELF": "Diode_SMD",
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
