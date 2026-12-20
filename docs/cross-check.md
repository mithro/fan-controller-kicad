# Three-way cross-check: PCB, schematic and photos (2026-12-20)

The PCB (`fan-controller.kicad_pcb`) was built from pad positions measured on
the photos (`tools/pcb_data.py`), with every pad's net taken from the
schematic. It was then checked three ways.

Photo numbers are the album order, oldest first. Solder-side coordinates
(xb, yb) are millimetres on photo 9 straightened to 88 x 52 mm, origin at its
top-left corner.

## 1. PCB against schematic

| Check | Result |
|---|---|
| KiCad schematic parity (`kicad-cli pcb drc --schematic-parity`) | 0 issues: every symbol has its footprint and every pad's net matches |
| Copper DRC (clearance, shorts, track crossings, edge clearance) | 0 errors |
| Unconnected items | 75, on purpose: copper is drawn only where it was followed in a photo |
| Silkscreen | 5 warnings: the relay outline crosses the routed isolation slot (as on the real board), one text overlap |

The 75 unconnected items are: 16 power-board connections that were not
followed in photo 9 (mostly GND, VDD and V_RAW), and 59 on the display board,
whose underside was never photographed. The signals between the boards
(RELAY, BUZZER, NTC_SENSE, HDR5, HDR6, VDD, GND) are counted too, because the
two boards are separate outlines in the file; on the real unit they are
joined by the 7-pad joint J10 and the tabs P1 and P2.

KiCad's "footprint differs from library" check is switched off in the project
file: the solder-side parts are stored mirrored, and KiCad's library copy of a
flipped part never compares equal.

## 2. PCB against photos

Images (same scale side by side, and overlaid):

- `compare/power-solder-side.png`, `compare/power-solder-side-overlay.png` (photo 9)
- `compare/power-component-side.png`, `compare/power-component-side-overlay.png` (photo 10)
- `compare/display-component-side.png` against `compare/display-photos-27-28.png`

Scale: the power board measures 88 x 52 mm from the relay's 12 mm coil-pin
spacing, the 5 mm terminal pitch, the 2.54 mm joint pitch and the buzzer's
pins, which agree to about 5 %. All pads land on the photographed pads within
about 0.5 mm except where listed.

### Differences found and fixed

| What | Found | Fix |
|---|---|---|
| Relay K1 coil pins | In the SRD footprint the coil pin in line with the NO contact is pin 2. That pin is the one traced to the U2/E3 side (V_RAW); the one by Q3 is pin 5. Revision B had them the other way round | Schematic: pin 2 = V_RAW, pin 5 = RLY_DRV. The coil isn't polarised, so the circuit is unchanged |
| R4, R5, R7, C1 size | Pad spacing 3.3 to 4.2 mm: these are 1206 parts, not 0805 | Footprints changed to 1206 |
| Transformer pins | Four pins on a 16 x 20.5 mm rectangle. The big solder blob beside BD1 is BD1's AC lead on the AC1 copper, not a fifth pin | Confirmed; footprint drawn with four pins |
| P1, P2, J10 pin 1 | Photo 10's silkscreen puts P2 at the backup-cell end and J10's "+" pad at the E3 end | Confirmed; drawn that way |
| MCU orientation | U101 sits at 45 degrees (photo 28) | Drawn at 45 degrees |
| U101 pin numbers | Symbol pins had function names only | Numbered by the SH79F3283 LQFP-44 pinout (see README) |

### Differences left as they are

| What | Detail |
|---|---|
| Q4 pad fit | Worst pad 1.1 mm off a SOT-23: pad 3 is further from pads 1 and 2 than SOT-23 allows. Possibly a SOT-23 with long leads, or the solder hides the pad edge |
| Q3 and R4 fit | 0.75 mm and 0.64 mm worst pad error |
| Board size | About +-5 % (from part spacings, no ruler in the photos). Top-left mounting hole is hidden under the bracket screw and placed by symmetry |
| Unexplained hole | A through-hole pad at solder-side (41.3, 30.4) mm beside U2 belongs to no part in the schematic; not drawn |
| Thin tracks | Photo 9 shows thin tracks round the joint, the buzzer and the sensor area that were not followed; they stay as ratsnest lines |

## 3. Schematic against photos (open questions)

These are places where the photos and the schematic don't agree, or where
the photos can't decide. A meter on the real board would settle 1 to 3.

1. **Large copper area at P1.** On the solder side (bottom-left of photo 9) one
   copper area appears to hold the P1 tab, one of BD1's DC leads, R7's lower
   pad and one E3 lead. The schematic puts these on VDD, GND, V_RAW and V_RAW,
   so they can't all be right. Check continuity between P1, BD1's leads, R7
   and E3.
2. **D5 and J3.** D5's cathode track appears to run to one of J3's pads, so J3
   may carry V_RAW across other tracks. The schematic still treats J3 as
   unknown.
3. **E3.** The trace log has one E3 lead on the copper of J10 pad 1 ("+"); the
   schematic has E3 on V_RAW as the bridge's reservoir capacitor.
4. **"Q1" by the transformer.** Printed on the component side, but no
   transistor is fitted there.
5. **Display board.** Only the component side near the MCU end was
   photographed, at an angle. Positions beyond photos 27 and 28 (the far end,
   C101 and the four buttons) are placeholders, and none of its copper is
   known. Which MCU port drives the relay, backlight, keys, ADC and J10 pads 5
   and 6 is a placeholder too.

Photos that would settle the rest: the display board's underside; photo 9
retaken straight on and sharp around BD1, E3 and the joint; and a ruler next
to the power board for scale.
