# Trace log

How each connection in the schematic was established, photo by photo.
Photo numbers are the album order, oldest first (album "Fans and Fan
Controllers", 58 photos, all taken 20 Dec 2026 between 19:34:59 and 19:57:50
+10:30). Traced on 20 Dec 2026 from the shared album in a browser, using the
photo viewer's two zoom levels. No meter checks were made.

Orientation: photo 9 (solder side of the power board) is a left-right mirror
image of photo 10 (component side). Both have the screw terminals along the
top edge and the joint to the display board along the bottom edge. Photo 10
shows the silkscreen upside down.

## Things Tim stated (not inferred)

- The screw terminals connect to the temperature sensor (red/blue wires),
  the fans and mains power.
- The whole system runs on a 110 V mains supply, so the transformer's
  110-130 VAC rating is correct for it.

## Power board, solder side (photo 9, with photos 6-8 as backups)

| What | What the copper shows | Confidence |
|---|---|---|
| P5 (black mains cable) | One pin sits on the left arm of a large U-shaped copper area. That area also holds one transformer primary pin and runs, as a wide track with a tinned (solder-mask-free) strip, to a relay pin at the far end from the COM pin. The other P5 pin sits on a second area that also holds the other transformer primary pin and one P4 pin. | Traced |
| P4 (brown/blue wires) | One pin on the area shared with P5 and the transformer (MAINS_N). The other pin's copper runs down the right of the relay to the relay pin inside the routed isolation slot (COM). | Traced |
| Conclusion | The transformer is wired straight across P5, so P5 is the mains input; the relay switches one P5 conductor through to P4, so P4 is the switched fan output. This is the reverse of the earlier write-up, which guessed P4 was mains in. | Traced |
| Relay K1 | Four pins used. COM in the slot; the two coil pins either side of the slot; the contact pin at the other end goes to MAINS_L. No NC pin is used (SL-A is a make-only relay). | Traced |
| Relay coil | Coil pin right of the slot (as seen on photo 9) shares copper with Q3's collector and one end of D5. D5's other end runs to a through-hole pad that was not identified. The coil pin left of the slot is on a track that runs towards the U2/E3 area. | Partly traced |
| Q3 | SOT-23. Base pad joins R4's top pad. Emitter runs onto a wide track towards the buzzer area (taken as GND). | Partly traced |
| BD1 | 4-lead SMD bridge (marking read upside down as MB10F, low confidence). Its two upper leads are soldered straight onto two transformer pins (the secondary). Its lower two leads are its DC outputs; one touches a small SMD resistor (called R7 here, label not read). | Traced (AC side) |
| U2 | Three leads in a row (TO-92). Middle lead shares copper with C1. Top lead joins D4's top pad. | Traced |
| Buzzer | Two pads inside the round silkscreen outline. The pad away from the "+" mark joins Q4's collector. | Traced |
| Q4, R5 | R5 (marked 502) joins Q4's base. R5's other end runs to header pad 4 (B). | Traced |
| P3 (sensor) | One pin's thermal spoke joins R6 (marked 101). R6's other end joins wire link J1, whose far end joins C4. The other P3 pin is on the wide copper frame that also holds C4's other end and the battery's minus pad (GND). | Traced |
| Loop round P3 | A thin track loops round the sensor pad, passes between R6's pads and heads down towards the header. Not followed to its end. | Unknown |
| Battery | The solder-side silkscreen shows a battery symbol between two pads. The clear part sealed with blue glue at the board corner is the cell's top lead, not an LED (the earlier write-up called it an LED). Minus pad on the GND frame. Plus pad on a short copper stub towards PR. | Partly traced |
| E5, PR, P2 tab | E5's two legs: one on the GND frame, one on a copper area that also holds PR's lower lead and the large tab where the display board is soldered (P2). | Traced |
| E3 | Its two legs are at the lower right of BD1 on photo 9; one is on the large copper area that also holds header pad 1 (+). Polarity not seen. | Partly traced |
| Board-to-board joint | 7 pads. Silkscreen on the top side reads "+ R N B" over pads 1-4 and "G" over pad 7; pads 5 and 6 are unlabelled. Pad 1 is wide and sits on a large copper area. Pad 4 runs to R5. Pads 2, 3 run towards R4 and the sensor network; pads 5, 6, 7 run towards the battery/E5 side. Only pad 4 was followed to its end. | Partly traced |

## Power board, component side (photo 10, with photos 11-22)

- Labels read (upside down): P3, P4, P5, PR, BUZ, E3, E5, U2, P1, P2, Q1,
  J1 and J3 (wire links), and a "J2" next to the relay (most likely the relay's
  own reference, Chinese boards often use J for relays).
- "Q1" is printed near the transformer, but no transistor was seen there.
  Unresolved.
- Two wire links on the top side: J1 (above the board date) and J3 (beside the
  buzzer).

## Display board (photos 15, 27-33, 44-49)

Only the component side was photographed, and most of its tracks run to the
underside, so the display-board nets in the schematic are inferred.

- Programming header, 6 holes, not fitted, labelled G K I O S V. V is the
  square pad (pin 1). A track from G runs down past Q1 (photo 27).
- R3 marked 473 (47k), R4 marked 103 (10k), R2 marked 680 (68 ohm), R1 and Q1
  (SOT-23), a 470 uF 10 V capacitor, C1, and a 2-pad round footprint (an LED,
  probably the backlight).
- IC1: 44-lead QFP, no marking visible.
- LCD: 15 metal pins into the display board.
- Four front-panel buttons: 1 CLOCK SET, 2. TEMP SET, 3. UP, 4. DOWN
  (photos 45-49).
- Two tabs on the display board are soldered into the power board's P1 and P2
  pads, and its top edge is soldered to the 7-pad joint.

## Revision D: the solder side traced as copper areas (photo 9)

The tables above record the first pass, track by track. In revision D the
whole solder side was traced again as copper areas (`tools/photo_trace.py`),
each area named from a point checked on zoomed crops of photo 9. Where that
pass disagrees with the tables above, it wins; the changes are listed in
[cross-check.md](cross-check.md#changes-in-revision-d). In short:

| Area | What the copper shows |
|---|---|
| Bottom-left corner | One area holds the P1 tab, one BD1 DC lead, R7's lower pad and E3 +, and runs as a strip to C1 and U2's input: V_RAW |
| BD1's other DC lead | A short piece to R7's upper pad, and E3 - copper reaching R7's outline: GND (probable) |
| K1 coil pin 2 | Track to the top end of a vertical wire link beside U2 (JP2), whose lower end shares a solder blob with U2's input; on along the relay to wire link J3, whose far end runs to D5's cathode and the buzzer + pad |
| P3 sensor pin | Short track to R6 and C4, then a long track round the buzzer to J10 pad N |
| R6's other end | Track to wire link J1; J1's far end is on the band that runs down the right side to the VDD area |
| Loop round P3 | GND: from the frame, under R6, round the buzzer, to Q3's emitter, under R4 and D4, to U2's middle lead and C1 |
| J10 pad + | The band along the bottom edge from D4's cathode to the VDD area with E5 +, R1 and the P2 tab |
| J10 pads 5 and 6 | No track |
