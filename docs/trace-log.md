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

## Things the owner stated (not inferred)

- The screw terminals connect to the temperature sensor (red/blue wires),
  the fans and mains power.
- The whole system runs on a 110 V mains supply, so the transformer's
  110-130 VAC rating is correct for it.

## Power board, solder side (photo 9, with photos 6-8 as backups)

| What | What the copper shows | Confidence |
|---|---|---|
| P5 (black mains cable) | One pin sits on the left arm of a large U-shaped copper area. That area also holds one transformer primary pin and runs, as a wide track with a tinned (solder-mask-free) strip, to a relay pin at the far end from the COM pin. The other P5 pin sits on a second area that also holds the other transformer primary pin and one P4 pin. | Traced |
| P4 (brown/blue wires) | One pin on the area shared with P5 and the transformer (MAINS_N). The other pin's copper runs down the right of the relay to the relay pin inside the routed isolation slot (COM). | Traced |
| Conclusion | The transformer is wired straight across P5, so P5 is the mains input; the relay switches one P5 conductor through to P4, so P4 is the switched fan output. | Traced |
| Relay K1 | Four pins used. COM in the slot; the two coil pins either side of the slot; the contact pin at the other end goes to MAINS_L. No NC pin is used (SL-A is a make-only relay). | Traced |
| Relay coil | Coil pin right of the slot (as seen on photo 9) shares copper with Q3's collector and one end of D5. D5's other end runs to a through-hole pad that was not identified. The coil pin left of the slot is on a track that runs towards the U2/E3 area. | Partly traced |
| Q3 | SOT-23. Base pad joins R4's top pad. Emitter runs onto a wide track towards the buzzer area (taken as GND). | Partly traced |
| BD1 | 4-lead SMD bridge (marking read upside down as MB10F, low confidence). Its two upper leads are soldered straight onto two transformer pins (the secondary). Its lower two leads are its DC outputs; one touches a small SMD resistor (called R7 here, label not read). | Traced (AC side) |
| U2 | Three leads in a row (TO-92). Middle lead shares copper with C1. Top lead joins D4's top pad. | Traced |
| Buzzer | Two pads inside the round silkscreen outline. The pad away from the "+" mark joins Q4's collector. | Traced |
| Q4, R5 | R5 (marked 502) joins Q4's base. R5's other end runs to header pad 4 (B). | Traced |
| P3 (sensor) | One pin's thermal spoke joins R6 (marked 101). R6's other end joins wire link J1, whose far end joins C4. The other P3 pin is on the wide copper frame that also holds C4's other end and the battery's minus pad (GND). | Traced |
| Loop round P3 | A thin track loops round the sensor pad, passes between R6's pads and heads down towards the header. Not followed to its end. | Unknown |
| Battery | The solder-side silkscreen shows a battery symbol between two pads. The clear part sealed with blue glue at the board corner is the cell's top lead, not an LED. Minus pad on the GND frame. Plus pad on a short copper stub towards PR. | Partly traced |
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

## Revision F: display board top copper (photos 27, 28, 31, 32)

Each LCD track was followed from the LCD pin to the U101 lead on photo 32 (and
checked on photo 31). U101's pin 1 is the corner with the package dimple. The
LCD glass's own pin numbering is not known; here pin 1 is the end furthest
from R4.

| LCD pin | Net | U101 pin | Port (SH79F3283) | Edge of U101 |
|---|---|---|---|---|
| 1 | LCD1 | 44 | P0.1/SEG18 | facing the LCD, nearest the pin-1 corner |
| 2 | LCD2 | 43 | P0.0/SEG17 | same edge |
| 3 | LCD3 | 42 | P2.7/SEG16 | same edge |
| 4 | LCD4 | 41 | P2.6/SEG15 | same edge |
| 5 | LCD5 | 40 | P2.5/SEG14 | same edge |
| 6 | LCD6 | 39 | P2.4/SEG13 | same edge |
| 7 | LCD7 | 38 | P2.3/SEG12 | same edge |
| 8 | LCD8 | 26 | P3.0/COM1 | other edge facing the LCD |
| 9 | LCD9 | 25 | P3.1/COM2 | same edge |
| 10 | LCD10 | 24 | P3.2/COM3 | same edge |
| 11 | LCD11 | 23 | P3.3/COM4 | same edge, by the corner |
| 12 | LCD12 | 22 | P3.4/COM5/SEG28 | round the corner, on the edge away from the LCD |
| 13 | LCD13 | 21 | P3.5/COM6/SEG27 | same edge |
| 14 | LCD14 | 20 | P3.6/COM7/SEG26 | same edge |
| 15 | LCD15 | 19 | P3.7/COM8/SEG25 | same edge |

Other top-side copper (photos 27, 28, 31, 32):

| Seen | Net |
|---|---|
| U101 pins 27, 28, 29 each to a via | ISP_O, ISP_S, ISP_I |
| Three vias about 1 mm outside U101's leads near pins 14-17 | not known: which pins they join isn't clear |
| U101 pins 31-37 | no track on top |
| Track from R101 pad 2 along the board edge, outside the LCD pins, back across to a via at U101's pin-1 corner (the white dot) | BL_CTRL |
| Track from R103 pad 1 past R3 and R4 to a via beside LCD pin 15 | NTC_SENSE |
| Via between R103 and R104 | ADC_NTC |
| R104 pad 2 to J101 G, and on to Q101's emitter | GND |
| R104 pad 2 diagonally away from the LCD to C102's pad | GND |
| Wide track from J101 V round the left of the LED to D101 pad 2 | VDD |
| R102 pad 1 to D101 pad 1 (copper area) | BL_K |
| R102 pad 2 to Q101's collector | BL_C |
| Q101's base to R101 pad 1 | Q101_B |
| Tracks from U101 pins 17 and 18 heading toward the relay end | not followed; out of the photos' view |
