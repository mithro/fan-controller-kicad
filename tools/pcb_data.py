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
# Display board, component side: (X along the board, Y across from the LCD-pin edge), rotation
# basis: "photo 27/28" = measured; "placeholder" = not photographed
# ---------------------------------------------------------------------------
DISPLAY = {
    "DS101": dict(lib="PinHeader_1x15_P2.54mm_Vertical", x=82.1, y=2.7, rot=270, basis="photo 28 (pin column)"),
    "U101": dict(lib="LQFP-44_10x10mm_P0.8mm", x=62.8, y=13.65, rot=45, basis="photo 28 (centre fitted to the visible leads; photos 27 and 28 give 39-50 deg, so 45 deg is assumed)"),
    "R104": dict(lib="R_1206_3216Metric", x=43.6, y=13.8, rot=90, basis="photo 28 (1206 part marked 103 under silkscreen R4, centre picked on the photo)"),
    "R103": dict(lib="R_1206_3216Metric", x=43.65, y=19.25, rot=90, basis="photo 28 (1206 part under silkscreen R3, centre picked on the photo)"),
    "J101": dict(lib="PinHeader_1x06_P2.54mm_Vertical", x=28.1, y=16.8, rot=180, basis="photos 27 and 28"),
    "C102": dict(lib="CP_Radial_D6.3mm_P2.50mm", x=29.0, y=24.5, rot=0, basis="placeholder (lying on its side in photo 27; its leads are hidden, so its pads are not placed)"),
    "R102": dict(lib="R_1206_3216Metric", x=15.5, y=11.25, rot=90, basis="photo 27 (1206 part marked 680, pads picked on the photo)"),
    "Q101": dict(lib="SOT-23", x=13.25, y=6.3, rot=270, basis="photo 27 (pads picked on the photo: one pad on one side, two on the other)"),
    "R101": dict(lib="R_1206_3216Metric", x=9.45, y=4.9, rot=90, basis="photo 27 (1206 part, pads picked on the photo)"),
    "D101": dict(lib="LED_D3.0mm", x=8.0, y=14.05, rot=90, basis="photo 27 (two pads picked on the photo; which is the cathode is inferred)"),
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
