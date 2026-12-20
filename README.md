# LF5390B temperature-controlled fan controller: reverse-engineered schematic

A KiCad 9 schematic and PCB (revision C, 2026-12-20) of the mains relay thermostat in
the "Fans and Fan Controllers" photo album (58 photos, taken 20 Dec 2026).
The unit has two boards:

- **Power board** "LF5390B 1405 V1.0 20150302" ("Laifa ELECTRON" logo): mains
  terminals, a 110-130 VAC to 12 VAC transformer, a bridge rectifier, a 5 V
  regulator, a backup Ni-MH cell, a 10 A relay, a buzzer and the sensor input.
- **Display board** (front panel): an unmarked 44-lead microcontroller driving a
  15-pin segment LCD, four buttons and an unfitted programming header. The
  chip is probably a Sino Wealth SH79F3283 (see [Which MCU](#which-mcu)).

The controller reads a temperature probe and switches the 110 VAC fan output
fully on or fully off through the relay. It does not vary fan speed.

The schematic has three A3 sheets: an overview, the power board and the
display board. Each sheet groups the circuit into labelled blocks with the
signal flowing left to right, uses power symbols instead of long supply
rails, and names the signals that cross between the boards with global
labels (RELAY, BUZZER, NTC_SENSE, HDR5, HDR6).

There is also a KiCad PCB of both boards as photographed (see [PCB](#pcb)).

![Power board](docs/svg/power-board.svg)

![Display board](docs/svg/display-board.svg)

## Files

| File | What it is |
|---|---|
| `fan-controller.kicad_pro`, `fan-controller.kicad_sch` | KiCad 9 project and root (overview) sheet |
| `power.kicad_sch`, `display.kicad_sch` | The power-board and display-board sheets |
| `fan-controller.kicad_sym`, `sym-lib-table` | Project library with the two custom symbols (the unmarked MCU and the LCD glass) |
| `fan-controller.pdf`, `docs/svg/*.svg` | Plots of all three sheets |
| `fan-controller.kicad_pcb`, `fan-controller-pcb.pdf` | Both boards as photographed: component side and solder side |
| `fan-controller.pretty/`, `fp-lib-table` | Footprints drawn from the measured pads (transformer, terminals, tabs, joint and so on) |
| `docs/cross-check.md`, `docs/compare/` | PCB vs schematic vs photos: findings and comparison images |
| `docs/drc.rpt` | KiCad DRC report with schematic parity |
| `docs/fan-controller.net` | KiCad netlist exported from the schematic |
| `docs/netlist.md` | Every net with its members and confidence, and every part with its source (generated) |
| `docs/trace-log.md` | How each connection was found, photo by photo |
| `docs/erc.rpt` | KiCad ERC report (0 errors, 0 warnings) |
| `tools/netlist_data.py` | The traced netlist: every part, pin, net and its evidence (single source of truth) |
| `tools/pcb_data.py`, `tools/gen_pcb.py` | Measured part positions and copper; builds the PCB |
| `tools/gen_schematic.py` | Draws the schematic from `netlist_data.py`, checks the drawing connects exactly those nets, and writes `docs/netlist.md` |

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
  C4), the GND frame, and E5/PR/P2. The two sides of wire link J1 are drawn
  as separate nets (NTC_J1 and NTC_SENSE), as KiCad needs for a link.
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

| Pin | Silkscreen | Net | Likely use (inferred) | SH79F3283 pin (if that is the chip) |
|---|---|---|---|---|
| 1 (square pad) | V | VDD | Supply | VDD |
| 2 | S | ISP_S | JTAG mode select | TMS / P1.1 |
| 3 | O | ISP_O | Data out | TDO / P1.0 |
| 4 | I | ISP_I | Data in | TDI / P1.2 |
| 5 | K | ISP_K | Clock | TCK / P1.3 |
| 6 | G | GND | Ground | GND |

If Tim meant something other than the board connectors by "headers" (for
example the KiCad file headers), say so and I'll cover that too.

## PCB

`fan-controller.kicad_pcb` recreates both boards from the photos:

- **Power board**, about 88 x 52 mm (+-5 %), measured on photo 9 after
  straightening it, and checked against photo 10. Every part sits on its
  photographed pads; through-hole parts are on the component side and the SMD
  parts on the solder side, as on the real board. The copper that was
  followed in photo 9 is drawn on the solder side: the mains areas, the
  transformer to BD1 islands, the GND frame, the VDD and battery areas and the
  thin tracks round Q3, Q4, R5, R6, C4 and the wire links. The relay's routed
  isolation slot is in the outline.
- **Display board**, about 125 x 32 mm, from photos 27 and 28 (component side
  only, at an angle). The MCU end is measured; the far end, C101 and the four
  buttons are placeholders, marked on the board. No copper is drawn.

Connections that were not followed stay as ratsnest lines. KiCad's schematic
parity check finds no differences and DRC finds no copper errors; see
[docs/cross-check.md](docs/cross-check.md) for the three-way check against the
photos, what it changed, and the open questions.

![Solder side: photo 9 and the PCB overlaid](docs/compare/power-solder-side-overlay.png)

## Which MCU

U101 is an unmarked 44-lead QFP. The best guess is a **Sino Wealth
SH79F3283**, an 8051 with a built-in segment LCD driver. Confidence:
moderate. Everything here is inferred, because the chip has no marking and
the display board's underside was not photographed.

| Evidence | Fits the SH79F3283 because |
|---|---|
| Header letters G K I O S V | Sino Wealth's 4-wire debug port is TCK, TDI, TDO, TMS (pins P1.3, P1.2, P1.0, P1.1), plus VDD and GND. Holtek, Nuvoton, STC, Sonix and Padauk program over 2-wire, 3-wire or serial links, so they don't fit four lettered lines |
| 44 leads | It comes in LQFP-44 (also TQFP-48 and LQFP-32) |
| 15 LCD pins wired straight to the chip | It drives segment LCDs directly (up to 8 commons by 28 segments) |
| Temperature probe | It has a 12-bit ADC |
| Clock with a backup cell | It runs from 2.0 V to 5.5 V and takes a 32.768 kHz watch crystal |

Runners-up: other Sino Wealth SH79F parts that have an LCD driver and a
44-lead package.

The MCU symbol and footprint are numbered by the SH79F3283's LQFP-44 pinout.
VDD (12), VSS (7), the debug pins (27 to 30), BUZ (11) and the COM/SEG pins
follow from its datasheet. Which port drives the relay, backlight, keys, ADC
and J10 pads 5 and 6 is a placeholder (`U101_PINS` in `tools/netlist_data.py`),
because the display board's underside wasn't photographed.

## Reading the firmware

- **Sino Wealth's own debugger with its ProWriter software** talks to this
  header.
- **[gashtaan/sinowealth-8051-dumper](https://github.com/gashtaan/sinowealth-8051-dumper)**
  is an open-source dumper that runs on an Arduino (ATmega328P) and uses the
  same four JTAG lines. Its author dumped a Sino Wealth SH68F881W keyboard
  chip with it. It has not been tested on the SH79F3283.
- sinowealth-kb-tool, nuvoprog, stcgal and easy-pdk are for keyboard USB
  bootloaders and for Nuvoton, STC and Padauk chips, so they won't help here.
- These chips have a code-protection option that makers often turn on, though
  not always. No open tool is known to get past it.

To try it safely: disconnect mains, power the board only through the header's
V pin, and use read commands only. Don't run an erase or unlock step, because
on most chips that clears the flash.

### Wire links

| Ref | Silkscreen | Bridges |
|---|---|---|
| JP1 | J1 | NTC_J1 (from R6) to NTC_SENSE, over the track that loops round P3 (traced) |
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
| MCU part number | IC1 straight down, light from a low angle (a faint laser marking may show) |
| U2 type and pinout; BD1 marking and polarity | U2 from its flat face; BD1 straight down |
| Header pads 1-3, 5-7 and the loop round P3 | The solder side straight on, sharp, centred on the joint and the area between R4 and the buzzer |
| What J3 bridges; R7's label and value; R4's marking | Top side around the buzzer and relay; R7 and R4 close up |
| Capacitor values (E3, E5, C1, C4) | Close-ups of the sleeves and SMD parts |
| Live vs neutral on P5 | The mains cable's colours where it enters the case |
| Probe type | Its resistance at room temperature with a meter (about 10 kilohm for a common NTC) |

## Safety

The transformer is rated 110-130 VAC, which matches the 110 V supply Tim runs
this on. The relay pads, P4, P5 and the transformer primary carry mains
voltage; unplug the unit before handling the boards.

## Regenerating

```sh
# Needs KiCad 9's symbol libraries, e.g. from the kicad/kicad:9.0 Docker image.
python3 -I tools/gen_schematic.py /usr/share/kicad/symbols .
kicad-cli sch erc --severity-all -o docs/erc.rpt fan-controller.kicad_sch
kicad-cli sch export pdf -o fan-controller.pdf fan-controller.kicad_sch
kicad-cli sch export svg -o docs/svg fan-controller.kicad_sch
kicad-cli sch export netlist -o docs/fan-controller.net fan-controller.kicad_sch
python3 -I tools/gen_pcb.py /usr/share/kicad/footprints-flat .   # a folder of the library .kicad_mod files it uses
# fill the zones (pcbnew Python: ZONE_FILLER), then:
kicad-cli pcb drc --schematic-parity --severity-all -o docs/drc.rpt fan-controller.kicad_pcb
```

Change connections in `tools/netlist_data.py`. The generator refuses to write
anything if the drawing would split or short a net, or leave a label on the
wrong net. Or edit the schematic in KiCad directly and treat the generator as
a one-off.

Style reference: KiCad's own demo projects. Other projects on GitHub could not
be opened from the session that made this.

Tim 'mithro' Ansell
