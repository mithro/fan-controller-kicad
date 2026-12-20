# Cross-check: PCB, schematic and photos

Revision E, 20 Dec 2026.

The PCB (`fan-controller.kicad_pcb`) is built from pad positions measured on
the photos (`tools/pcb_data.py`) and, on the power board's solder side, from
the copper traced in photo 9 (`tools/photo_trace.py`). Every pad's net comes
from the schematic. The three are then checked against each other.

Photo numbers are the album order, oldest first. Solder-side coordinates
(xb, yb) are millimetres on photo 9 straightened to 88 x 52 mm, origin at its
top-left corner.

## 1. PCB against schematic

| Check | Result |
|---|---|
| Schematic parity (`kicad-cli pcb drc --schematic-parity`) | 0 issues |
| Copper DRC (clearance, shorts, edge clearance) | 0 errors |
| Unconnected items | 57: 50 on the display board and 7 between the boards. The power board has none |
| Courtyards | No overlaps |
| Silkscreen | 8 warnings: 5 where the relay outline crosses the routed isolation slot (as on the real board), 2 text overlaps and 1 text over a pad on the display board |

The display board's underside was never photographed, so its connections are
ratsnest lines. The 7 between the boards (RELAY, BUZZER, NTC_SENSE, HDR5,
HDR6, VDD, GND) count because the two boards are separate outlines in the
file; on the unit they are joined only by the 7-pin header J10 (P1 and P2 are unfitted, photos 34, 35, 37).

KiCad's "footprint differs from library" check is off in the project file:
the solder-side parts are stored mirrored, and KiCad's library copy of a
flipped part never compares equal.

## 2. PCB against photos

The overlays in [`overlay/`](overlay/) put the PCB on the photos and name
every copper area and part:

| Image | What it shows |
|---|---|
| `power-solder-side.png` and `-zoom-1` to `-4` | Photo 9: every copper area named by net, KiCad pads, hidden joins |
| `power-component-side.png` | Photo 10: parts, terminals with their nets, the three wire links |
| `display-photo-27.png`, `display-photo-28.png` | The display board's MCU end: pads named by net, parts |

Scale: the power board measures 88 x 52 mm from the relay's 12 mm coil-pin
spacing, the 5 mm terminal pitch, the 2.54 mm joint pitch and the buzzer's
pins, which agree to about 5 %. On photo 9 the PCB copper is the traced copper,
so it matches by construction. Photo 10 and the display photos are mapped with
a homography fitted to board-level points (on the display board: J101, the LCD
pins, the screws and U101's corner leads); the fit errors are printed on each
image (about 1 mm on photo 10, about 0.5 mm on photos 27 and 28).

### Solder-side copper

`tools/photo_trace.py` finds the copper in photo 9 by colour (copper under
the green mask shows lighter than bare board), splits it into separate
areas, and names each area from a seed point checked by eye on zoomed crops.
Each area becomes a KiCad zone. Joins the photo can't show are listed in the
script and drawn dashed in the overlays:

- copper running under a part's body, between its pads: R6, R4 and D4 (GND)
- copper hidden under pads and their silkscreen outlines: between R6/C4 and the sense track
- narrow necks the colour threshold breaks: the sense track at the buzzer, JP3 to the buzzer + pad, BD1's AC lead to T1
- pads that touch directly: Q3 base to R4, R5 to Q4 base
- one solder blob over two pads: U2's input and JP2

The battery - pad is under blue glue; its copper is drawn hatched as hidden.

### Changes in revision D

Tracing the copper as areas settled the earlier open questions and corrected
four connections:

| What | Revision C | Photo 9 shows | Now |
|---|---|---|---|
| Bridge BD1 | + lead to R7, R7 in series to V_RAW | One DC lead sits on the big copper area with E3 + and R7's other pad; the other DC lead goes to R7 and on to GND | BD1 + straight onto V_RAW; R7 is across V_RAW and GND (a bleeder) |
| C1 | On the 78L05 output (+5V) | One pad on the E3 + / U2 input strip, the other on U2's middle lead | Input capacitor (V_RAW) |
| Sensor input | P3 - R6 - wire link J1 - C4 / sense | P3 pin 1, R6 and C4 share the sense track to J10 pad N; R6's other end goes through J1 to VDD | R6 (marked 101) feeds the probe from VDD; NTC_A and NTC_J1 are gone |
| Relay coil feed | K1 pin 2 on V_RAW, J3 unknown | K1 pin 2's track ends at a second wire link beside U2 (now JP2) that lands on U2's input; J3 carries the same feed on to D5 and the buzzer + pad | JP2 and JP3 added on V_RAW |
| P1 | VDD | Sits on the V_RAW copper area | V_RAW |
| J10 pads 5 and 6 | "track runs towards the battery" | No track leaves either pad; the B track passes just above them | Unused on this side |
| MCU position | (61.2, 13.1) | Body centre mapped from photo 28 | (62.5, 12.0) |

The track that looped round P3's sensor pad and under R6 is GND: it runs on
round the buzzer to Q3's emitter, under R4 and D4, to U2's middle lead.

### Changes in revision E

| What | Revision D | Photos show | Now |
|---|---|---|---|
| U101 position | Centre at (62.5, 12.0) on the display board, from a rough mapping | The leads at the ends of each visible row, picked by hand in photos 27 and 28, put the centre about 2 mm lower | Centre (62.8, 13.65), at 45 degrees |
| Display overlays | Mapped with a plain homography from J101 and the LCD pins only, so pads away from those two rows drifted by up to a pin spacing (U101's pads sat off its leads) | Lens distortion and the board's slight bend make one homography too stiff | The mapping also uses U101's row-end leads (both photos) and the Q101, R103 and R104 pads (photo 27), with a thin-plate-spline correction on top of the homography |
| D101 | Pads along the board's length | Its two round pads lie across the board (photo 27) | Turned 90 degrees and moved onto the pads |
| Q101 | Pin 3 on the wrong side | One pad on one side, two on the other (photo 27) | Turned so that pin 3 is the single pad |
| R101, R102, R103, R104 | 0805 footprints; R103 and R104 about 1 mm off | All four are 1206 parts (photos 27 and 28) | 1206 footprints at the photographed positions |
| C102 | Pads drawn on bare board | It lies on its side and its leads are hidden (photos 27 and 28) | Left as a placeholder, with no pads drawn on the photos |
| Backlight nets | VDD, R102, LED, Q101 collector; Q101 pin 1 as base | Top-side copper: LED cathode to R102, R102 to Q101 pad 3, Q101 pad 1 to header G, R101 to Q101 pad 2 (photo 27) | VDD, LED, R102, Q101 to GND; Q101 pad 1 is the emitter (Q_NPN_EBC) |
| R104 nets | VDD to NTC_SENSE (pull-up) | A track from its outer pad to header G (photos 27, 28); its inner pad shares R103's silkscreen outline | R104 runs from the ADC node to GND |
| J101 value | "ISP G K I O S V" | Left to right from pin 1 the letters read V S O I K G | "ISP V S O I K G" |

## 3. Open questions

A meter on the real board would settle 1 and 2.

1. **R6 is 100 ohm.** Its marking reads 101, and it is the only thing between
   VDD and the probe on the power board. That is low for a 10k NTC. Either the
   marking is misread, the probe isn't an NTC, or the display board's
   resistors (R104, R103) do more than the schematic assumes. Measure R6 and
   the probe.
2. **Probable joins.** BD1's - lead and E3's - track reach R7 only up to R7's
   silkscreen outline, and the buzzer + pad joins the JP3 copper at a narrow
   neck. Both are drawn as joined (marked ? in the overlays).
3. **"Q1" by the transformer.** Printed on the component side, but no
   transistor is fitted there.
4. **The round footprint D101** on the display board has the half-shaded
   marking often used for capacitors and no part on this side. It may be the
   backlight LED fitted from the LCD side, or an unfitted part.
5. **Display board.** Only the MCU end of the component side was
   photographed, at an angle. The far end, C101 and the four buttons are
   placeholders, none of its copper is known, and which MCU port drives the
   relay, backlight, keys, ADC and J10 pads 5 and 6 is a placeholder.

Photos that would settle the rest: the display board's underside, and a ruler
next to the power board for scale.
