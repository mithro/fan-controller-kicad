# LF5390B temperature-controlled fan controller: reverse-engineered schematic

A KiCad 9 schematic of the mains relay thermostat in the "Fans and Fan
Controllers" photo album (58 photos, taken 20 Dec 2026). The unit has two
boards:

- **Power board** "LF5390B 1405 V1.0 20150302" ("Laifa ELECTRON" logo): mains
  terminals, a 110-130 VAC to 12 VAC transformer, a bridge rectifier, a 5 V
  regulator, a backup Ni-MH cell, a 10 A relay, a buzzer and the sensor input.
- **Display board** (front panel): an unmarked 44-lead microcontroller driving a
  15-pin segment LCD, four buttons and an unfitted programming header.

The controller reads a temperature probe and switches the 110 VAC fan output
fully on or fully off through the relay. It does not vary fan speed.

![Schematic](fan-controller.svg)

## Files

| File | What it is |
|---|---|
| `fan-controller.kicad_pro`, `fan-controller.kicad_sch` | KiCad 9 project and schematic |
| `fan-controller.kicad_sym`, `sym-lib-table` | Project library with the two custom symbols (the unmarked MCU and the LCD glass) |
| `fan-controller.pdf`, `fan-controller.svg` | Plots of the schematic |
| `docs/netlist.md` | Every net with its members and confidence, and every part with its source (generated) |
| `docs/trace-log.md` | How each connection was found, photo by photo |
| `docs/erc.rpt` | KiCad ERC report (0 errors, 0 warnings) |
| `tools/gen_schematic.py` | Generates the schematic and `docs/netlist.md` from one netlist table |

## Read, traced and inferred

Every symbol carries a visible tag under its value and hidden fields
(`Silkscreen`, `Source`, `Photos`, `Notes`):

- **[R] Read**: text or markings read off the part or silkscreen in a photo.
- **[T] Traced**: copper followed from pad to pad in a photo.
- **[I] Inferred**: judged from the part type, the layout or common practice.

`docs/netlist.md` gives the same split for every net. In short:

- **Traced:** the mains wiring (P5, transformer primary, relay contacts, P4),
  the transformer secondary into BD1, the relay coil to Q3 and D5, the buzzer
  driver (header B, R5, Q4, buzzer), the sensor path (P3, R6, wire link J1,
  C4), the GND frame, and E5/PR/P2.
- **Inferred:** the 12 V rail joining (K1 coil, E3, U2 input, buzzer +),
  U2's type (78L05) and pinout, D4's direction, header pins +, R, N and G,
  where header pads 5 and 6 go, and the whole display board.
- **Unknown:** what wire link J3 bridges, and the track that loops round the
  P3 sensor pad.

Facts Tim stated, used as given: the screw terminals go to the temperature
sensor (red/blue wires), the fans and mains power; the system runs on 110 V
mains.

Photos covered: all 58 in the album as of 20 Dec 2026. Photos 6-22 (power
board), 15 and 27-49 (display board and front panel) were used for the
schematic; photo 9 (solder side) carries most of the tracing.

## Connectors and headers

### Screw terminals (power board)

| Ref | Wires seen | Pin 1 | Pin 2 | Use |
|---|---|---|---|---|
| P5 | black sheathed cable | MAINS_L | MAINS_N | 110 VAC mains in (traced: feeds the transformer) |
| P4 | brown, blue | MAINS_N | FAN_L_SW | Switched 110 VAC out to the fans (traced: relay COM) |
| P3 | red, blue (crimped) | NTC_A (to R6) | GND | Temperature probe (Tim) |

Pin 1/2 order within each terminal and which mains wire is live are not marked
on the board. The relay switches the conductor called MAINS_L here.

The earlier write-up guessed P4 was the mains input and P5 the output. Tracing
shows the opposite: the transformer is wired across P5.

### Board-to-board joint J10 (power board edge to display board, 7 pads)

Pin 1 is the pad under "+" (left end when the power board silkscreen reads the
right way up).

| Pin | Silkscreen | Net | Connects to | Confidence |
|---|---|---|---|---|
| 1 | + | VDD | Display board supply (wide pad on a large copper area) | Inferred |
| 2 | R | RELAY | R4, then Q3 base: relay on/off from the MCU | Inferred (track heads to R4) |
| 3 | N | NTC_SENSE | Sensor node: R6, J1, C4 | Inferred (end not followed) |
| 4 | B | BUZZER | R5, then Q4 base: buzzer on/off | Traced |
| 5 | (none) | HDR5 | Track runs towards the battery/E5 side | Unknown end |
| 6 | (none) | HDR6 | Track runs towards the battery/E5 side | Unknown end |
| 7 | G | GND | Ground | Inferred |

### Display board tabs P1 and P2 (power board, 3 holes each)

Two tabs of the display board are soldered into these. P2's copper joins E5 +
and PR (VDD, traced). P1 sits on the large copper area round header pad 1
(VDD, inferred).

### Programming header J101 (display board, 6 holes, not fitted)

| Pin | Silkscreen | Net | Likely use (inferred) |
|---|---|---|---|
| 1 (square pad) | V | VDD | Supply |
| 2 | S | ISP_S | Select / reset |
| 3 | O | ISP_O | Data out |
| 4 | I | ISP_I | Data in |
| 5 | K | ISP_K | Clock |
| 6 | G | GND | Ground |

The pinout suggests a vendor in-circuit programming port; the MCU family is
not known.

### Wire links

| Ref | Silkscreen | Bridges |
|---|---|---|
| JP1 | J1 | NTC_SENSE over the track that loops round P3 (traced) |
| JP3 | J3 | Not followed |

## How it works

1. The transformer (on all the time across P5) gives 12 VAC. BD1 rectifies it
   onto E3 (V_RAW, roughly 12-16 V), which powers the relay coil and buzzer.
2. U2 (likely a 78L05) makes 5 V, which feeds VDD through D4. The Ni-MH cell is
   trickle-charged from VDD through PR (120 ohm) and keeps the clock and
   settings alive through power cuts.
3. The MCU reads the probe on P3 through R6/C4 and a divider on the display
   board, shows the temperature on the LCD, and drives header pin R high to
   turn Q3 and the relay on, which connects P5's live to P4 (the fans).
4. Header pin B drives Q4 and the buzzer (alarm or key beep).

## Photos that would settle the open points

| Open point | Photo that would settle it |
|---|---|
| Display board nets, MCU pinout, LCD wiring, buttons | The display board's underside (the boards have to be separated) |
| MCU part number | IC1 straight down, light from a low angle |
| U2 type and pinout; BD1 marking and polarity | U2 from its flat face; BD1 straight down |
| Header pads 1-3, 5-7 and the loop round P3 | The solder side straight on, sharp, centred on the joint and the area between R4 and the buzzer |
| What J3 bridges; R7's label and value; R4's marking | Top side around the buzzer and relay; R7 and R4 close up |
| Capacitor values (E3, E5, C1, C4) | Close-ups of the sleeves and SMD parts |
| Live vs neutral on P5 | The mains cable's colours where it enters the case |
| Probe type | Its resistance at room temperature with a meter (about 10 kilohm for a common NTC) |

## Safety

The transformer is rated 110-130 VAC, which matches the 110 V supply Tim runs
this on. Do not connect the unit to 230 V mains. The relay pads, P4, P5 and
the transformer primary carry mains voltage; unplug the unit before handling
the boards.

## Regenerating

```sh
# Needs KiCad 9's symbol libraries, e.g. from the kicad/kicad:9.0 Docker image.
python3 -I tools/gen_schematic.py /usr/share/kicad/symbols .
kicad-cli sch erc --severity-all -o docs/erc.rpt fan-controller.kicad_sch
kicad-cli sch export pdf -o fan-controller.pdf fan-controller.kicad_sch
kicad-cli sch export svg -o . fan-controller.kicad_sch
```

Edit the netlist table in `tools/gen_schematic.py` rather than the schematic
if you want to keep the generated docs in step; or edit the schematic in
KiCad directly and treat the generator as a one-off.

Tim 'mithro' Ansell
