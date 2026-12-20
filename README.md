# LF5390B fan controller

A reverse-engineered KiCad 9 schematic and PCB of a 110 VAC thermostat relay fan
controller: the small unit with an LCD and CLOCK SET, TEMP SET, UP and DOWN
buttons that switches a server cabinet's roof fans on and off by temperature.
Everything here was worked out from photos of one unit. Nothing has been
measured with a meter yet.

<p>
<img src="docs/photos/photo-45-front-panel.jpg" height="230" alt="Front panel with the LCD and the CLOCK SET, TEMP SET, UP and DOWN buttons">
<img src="docs/photos/photo-37-assembly.jpg" height="230" alt="Power board with the relay, transformer and screw terminals, and the display board in front of it">
</p>

**Status:** revision F, 21 Dec 2026. The power board is traced from photos and
is fairly complete. On the display board, the top-side copper is traced where
the photos show it, including all 15 LCD lines. Its underside can't be
photographed, because the two boards are soldered together, so the nets that
pass through it are inferred. See [Open questions](#open-questions).

> [!WARNING]
> Parts of both boards carry 110 VAC mains. See [Safety](#safety).

## Where it comes from

The unit is assumed to be the factory fan controller of a Sysracks server
cabinet, most likely the 42U "IT & Telecom Cabinet SRF 42.6.8". Its
[product page](https://sysracks.com/product/42u32-depth-it-telecom-cabinet-srf-42-6-8/)
lists "4 fans in the roof" and a "Preinstalled Air Controller- you just need to
set a temperature". This is an assumption: nothing on the boards names
Sysracks. No documentation for the controller was found online; see
[docs/related-work.md](docs/related-work.md).

The aim is to document how it works, so that it can be repaired, its firmware
read, or a replacement designed.

## What it is

The controller reads a temperature probe and switches its 110 VAC fan output
fully on or fully off through a 10 A relay. It does not vary fan speed. It has
two boards:

- **Power board**, silkscreen "LF5390B 1405 V1.0 20150302" (Laifa Electron):
  mains terminals, a 110-130 VAC to 12 VAC transformer, a bridge rectifier, a
  78L05 regulator, a Ni-MH backup cell, the relay, a buzzer and the probe input.
- **Display board** (front panel): an unmarked 44-lead microcontroller,
  probably a Sino Wealth SH79F3283, driving a 15-pin segment LCD with an LED
  backlight, four buttons, an unfitted 6-pin programming header and, inferred,
  a 32.768 kHz watch crystal.

## How it works

1. The transformer sits across the mains input P5 and gives 12 VAC. BD1
   rectifies it onto E3 (V_RAW, about 12-16 V), which powers the relay coil
   and the buzzer. R7 is a bleeder across V_RAW.
2. U2 (a 78L05, inferred) makes 5 V from V_RAW, which feeds VDD through D4.
   The Ni-MH cell is trickle-charged from VDD through R1 (120 ohm) and keeps
   the clock and settings through power cuts.
3. The probe on P3 is fed from VDD through R6 and wire link JP1. C4 filters
   the signal, which goes to the display board as NTC_SENSE.
4. On the display board, R103 and R104 divide NTC_SENSE down into the
   microcontroller's ADC. The microcontroller drives the LCD directly on its
   COM and SEG pins (each line traced on photo 32), reads
   the four buttons, and switches the LCD backlight through Q101: VDD feeds the
   LED D101, then R102 (68 ohm), then Q101 to GND.
   CLOCK SET sets its clock, which probably runs from a 32.768 kHz crystal.
5. When the probe reads above the set temperature, the microcontroller drives
   RELAY high. That turns on Q3 and the relay, which switches P5's live through
   to P4 and the fans. BUZZER drives Q4 and the buzzer.

How the unit behaves (hysteresis, what the clock is used for, what happens
after a power cut) has not been tested. Steps 4 and 5 are inferred from the
parts.

## Schematic

![Power board schematic](docs/images/schematic-power.png)

Above is the power board sheet. For a version that zooms, open
[docs/svg/power-board.svg](docs/svg/power-board.svg). The display board is on
[its own sheet](docs/svg/display-board.svg), and all three sheets (overview,
power board, display board) are in [fan-controller.pdf](fan-controller.pdf).

Every symbol has a tag under its value that says how sure it is:

- **[R] Read**: text or markings read off the board in a photo.
- **[T] Traced**: copper followed from pad to pad in a photo.
- **[I] Inferred**: judged from the part type, the layout or common practice.

Each symbol also has `Source`, `Photos`, `Silkscreen` and `Notes` fields.
[docs/netlist.md](docs/netlist.md) gives the evidence for every net and part.

## Connectors

### Screw terminals (power board)

Pin 1 of each terminal is its square pad.

| Ref | Wires | Pin 1 | Pin 2 | Use |
|---|---|---|---|---|
| P5 | two grey wires | MAINS_L | MAINS_N | 110 VAC mains in |
| P4 | brown and blue | MAINS_N | FAN_L_SW | Switched 110 VAC out to the fans |
| P3 | red and blue | NTC_SENSE | GND | Temperature probe |

Which colour goes to which pin was not recorded. Which mains wire is live is
not marked on the board either. The relay switches the one called MAINS_L, so
check the wiring with a meter before relying on these names.

### Board-to-board header J10 (7 pins)

The display board is soldered onto the power board through a 7-pin
right-angle header. Pin 1 is the pad under "+", at the E3 end.

| Pin | Silkscreen | Net | Goes to on the power board |
|---|---|---|---|
| 1 | + | VDD | D4 cathode, E5, R1 |
| 2 | R | RELAY | R4, Q3 base |
| 3 | N | NTC_SENSE | Probe, R6, C4 |
| 4 | B | BUZZER | R5, Q4 base |
| 5 | (none) | HDR5 | No track on the power board |
| 6 | (none) | HDR6 | No track on the power board |
| 7 | G | GND | Ground |

P1 (on V_RAW copper) and P2 (on VDD copper) are unfitted 3-pin footprints on
the power board: their holes are empty (photos 34, 35, 37). The display board
sits on spacers, so J10 is the only electrical link between the boards.

### Programming header J101 (display board, not fitted)

| Pin | Silkscreen | Net | SH79F3283 function (if that is the chip) |
|---|---|---|---|
| 1 (square) | V | VDD | VDD |
| 2 | S | ISP_S | TMS, P1.1 |
| 3 | O | ISP_O | TDO, P1.0 |
| 4 | I | ISP_I | TDI, P1.2 |
| 5 | K | ISP_K | TCK, P1.3 |
| 6 | G | GND | GND |

## PCB

| Both boards, component side | Power board, solder side, viewed from below (mirrored) |
|---|---|
| ![Both boards from the component side](docs/images/pcb-top.png) | ![Power board solder side with the copper traced from the photo](docs/images/pcb-power-solder-side.png) |

The power board is about 88 × 52 mm (±5 %, scaled from part spacings). Its
pads were measured on a straightened photo of the solder side, and its
solder-side copper is the copper traced in that photo: each copper area is a
KiCad zone on its net. Through-hole parts are on the component side, SMD parts
on the solder side, and the wire links are drawn as component-side tracks. The
routed isolation slot around the relay is in the board outline.

The display board is about 125 × 32 mm. Its microcontroller end is measured
from photos 27 and 28; C1, C3 and the crystal holes are placed from photo 31,
about ±1 mm; the far end and the buttons are placeholders. Its top-side copper
is drawn where the photos show it: the 15 LCD tracks, the backlight, VDD, GND
and probe tracks, and 9 vias. Two independent reviews of the overlays against
the photos found the drawn copper sitting on the real copper, apart from small
offsets near the chip where the photos are in shadow. The underside can't be photographed, so the vias
end there and the remaining connections show as ratsnest lines.

[docs/cross-check.md](docs/cross-check.md) compares the PCB, the schematic and
the photos. In short:

- The schematic and the PCB agree (no parity issues), and ERC reports nothing.
- DRC finds no copper errors. It reports 40 unconnected items: 33 on the display
  board, whose underside isn't drawn, and 7 between the two boards, which are
  joined by solder rather than copper. It also warns about the 6 vias that end
  on that underside, and gives 12 silkscreen warnings.

## The microcontroller

U101 is an unmarked LQFP-44. The best guess is a **Sino Wealth SH79F3283**
([datasheet, in Chinese](https://datasheet.lcsc.com/datasheet/pdf/26cf5e8bcce345e4a5a802bbc5cd96f6.pdf)),
an 8051 with a segment LCD driver. Confidence is good:

- The header letters G K I O S V match the chip's 4-wire debug port: TCK, TDI,
  TDO and TMS on P1.3, P1.2, P1.0 and P1.1, plus power.
- With pin 1 at the corner marked by the package dimple, the copper fits its
  pinout: the 15 LCD tracks land on COM1-8 (P3.0-P3.7) and SEG12-18, and
  P1.0-P1.2 each go to a via, on their way to the header.
- The datasheet lists it in LQFP-44, with a segment LCD driver, a 12-bit ADC
  for the probe, a 2.0-5.5 V supply and a 32.768 kHz crystal oscillator.

Runners-up are other Sino Wealth SH79F parts with an LCD driver in 44 leads.
The symbol and footprint are numbered by the SH79F3283 pinout. VDD, VSS, the
debug pins, BUZ and the COM/SEG pins follow its datasheet, and the LCD pins are
traced. Which ports drive the relay, backlight, keys and ADC are placeholders
(`U101_PINS` in `tools/netlist_data.py`). The LCD uses COM1-4 on P3.0-P3.3;
P3.4-P3.7 are either COM5-8 or SEG25-28, depending on how the firmware sets
them up.

### Reading the firmware

[docs/sinowealth-debug-protocol.md](docs/sinowealth-debug-protocol.md)
collects what is known about the chip's debug and programming interface, with
the steps to read the flash. The datasheets for the identifiable parts are in
[docs/datasheets/](docs/datasheets/README.md).

- Sino Wealth's own debugger and ProWriter software use this header.
- [gashtaan/sinowealth-8051-dumper](https://github.com/gashtaan/sinowealth-8051-dumper)
  is an open-source dumper that runs on an ATmega328P (such as an Arduino)
  wired to the same four lines. It has only been reported working on an
  SH68F881W.
- These chips have a code-protection option that is often set. No open tool is
  known to get past it.
- [docs/esp32-adapter.md](docs/esp32-adapter.md) has a schematic for an ESP32
  adapter that switches the board's power, drives the debug port and adds a
  level-shifted UART, with the wiring, safety checks and a plan for porting
  the dumper to the ESP32. It has not been built.

The chip's first UART (pins 35 and 36) is on two leads with no track to them,
so a fly wire to each gives a serial port. The second UART and the SPI port
share pins with the LCD. Talking to the controller over either needs new
firmware, because the stock firmware very likely doesn't use them.

To try it:

1. Unplug mains, and disconnect the Ni-MH cell BT1. The cell keeps VDD live
   when mains is off, and power fed into the header's V pin would charge it
   through R1 and power the rest of the VDD circuit.
2. Power the board through the header's V and G pins.
3. Use read commands only. An erase or unlock step clears the flash.

## Open questions

The main ones, with the details in [docs/cross-check.md](docs/cross-check.md):

- R6 is marked 101 (100 ohm), which is low for feeding an NTC probe. A meter
  reading of R6 and of the probe would settle it.
- The display board's underside can't be photographed, because the two boards
  are soldered together. Continuity checks with a meter, mains unplugged and
  BT1 disconnected, would settle the inferred nets instead:
  - each J101 pin to U101: S to pin 28, O to 27, I to 29, K to 30;
  - the via at U101's pin-1 corner (BL_CTRL) to the U101 pin that drives the
    backlight;
  - the via between R103 and R104 (ADC_NTC) to its U101 pin;
  - each button to its U101 pin, and the J10 pads for RELAY, BUZZER and pads 5
    and 6 to U101;
  - the two holes beside C3 to U101 pins 5 and 6 (the inferred crystal).
- C102's leads are hidden under its body, so its pads are not placed.
- The microcontroller: a photo of U101 from straight above in low-angle light
  might show a faint marking. The two photos of it disagree on its angle by a
  few degrees, so the PCB assumes 45°.
- C1's and C3's values aren't readable, and their nets are inferred.
- U2's type: a photo of its flat face.
- Scale: a ruler beside the power board would firm up the board size.

### Contributing

If you have one of these units, please open an issue with meter readings or
photos, especially continuity readings on the display board.

## Fans

P4 switches 110 V AC to four fans wired in parallel on its two terminals. The
one photographed is a Jinyuda (Kingsky) FD1238A1HS, 120 mm, 0.197 A; the other
three are assumed to match. Together they draw about 0.8 A, well inside the
relay's 10 A rating. [docs/fans.md](docs/fans.md) has the fan's label ratings,
a photo and the load figures with their sources.

## Photo overlays

`docs/overlay/` has the PCB laid over the photos, with each visible copper area
named by its net and each part by its reference and value. These are the best
way to check the work against the real board.

[![Solder side of the power board with every copper area named by net](docs/images/overlay-power-solder-side-small.jpg)](docs/overlay/power-solder-side.png)

- [power-solder-side.png](docs/overlay/power-solder-side.png) and four zoomed
  crops (`power-solder-side-zoom-1.png` to `-4.png`): every copper area by net.
- [power-component-side.png](docs/overlay/power-component-side.png): parts and
  wire links.
- [display-photo-27.png](docs/overlay/display-photo-27.png) and
  [display-photo-28.png](docs/overlay/display-photo-28.png): the display board,
  with pads labelled by net.

## Photos

The work is based on a 58-photo album of one unit, taken on 20 Dec 2026.
Photo numbers in this repo are the album order.
[docs/photo-index.md](docs/photo-index.md) lists all 58 and what each was used
for. The album is not public; the photos used most are in `docs/photos/`:

| File | Shows |
|---|---|
| `photo-09-solder-side-straightened.png` | Power board, solder side, straightened to 12 px per mm |
| `photo-10-component-side-straightened.png` | Power board, component side, straightened |
| `photo-27-display-board.png`, `photo-28-display-board.png` | Display board, microcontroller end |
| `photo-29-display-board.jpg` | Display board: R3 (473) and R4 (103) readable |
| `photo-31-display-board-chip.jpg` | U101 from above, with its pin-1 dimple, and the display board's C1 and C3 |
| `photo-32-display-board-chip-and-lcd-pins.jpg` | U101 and the tracks from it to the LCD pins (traced) |
| `photo-35-p1-unfitted.jpg` | P1's empty holes |
| `photo-37-assembly.jpg` | Both boards in the case |
| `photo-45-front-panel.jpg`, `photo-46-front-panel.jpg` | Front panel |

## Repository layout

| Path | What it is |
|---|---|
| `fan-controller.kicad_pro` | KiCad 9 project |
| `fan-controller.kicad_sch`, `power.kicad_sch`, `display.kicad_sch` | Schematic: overview sheet and one sheet per board |
| `fan-controller.kicad_pcb` | Both boards as photographed |
| `fan-controller.kicad_sym`, `fan-controller.pretty/` | Project symbols (microcontroller, LCD) and footprints drawn from the measured pads |
| `fan-controller.pdf`, `fan-controller-pcb.pdf`, `docs/svg/` | Plots of the schematic and PCB |
| `docs/images/` | Schematic and PCB images used in this README |
| `docs/overlay/` | The PCB overlaid on the photos |
| `docs/photos/` | The photos the work is based on |
| `docs/netlist.md` | Every net and part, with how it was established |
| `docs/cross-check.md` | PCB vs schematic vs photos, with the open questions |
| `docs/trace-log.md` | How each connection was found, photo by photo |
| `docs/fans.md`, `docs/fans/` | The fans this controller drives: specs, photo and load |
| `docs/photo-index.md` | Every photo in the album and what it was used for |
| `docs/sinowealth-debug-protocol.md` | The SH79F3283's debug and programming interface, and how to read its flash |
| `docs/datasheets/` | Datasheets for the identifiable parts (with an English translation of the SH79F3283's), and links for the rest |
| `docs/related-work.md` | What was searched for online, and related projects |
| `docs/esp32-adapter.md`, `adapter/` | An ESP32 adapter for the debug header and the free UART (schematic only, not built) |
| `docs/erc.rpt`, `docs/drc.rpt`, `docs/fan-controller.net` | KiCad ERC and DRC reports and the exported netlist |
| `tools/` | Python scripts that generate the schematic, PCB, overlays and images |

## Regenerating

The schematic, PCB and overlays are generated from `tools/netlist_data.py`
(parts, pins and nets with their evidence) and `tools/pcb_data.py` (measured
positions). Running the scripts overwrites the KiCad files, so any change made
in KiCad itself is lost. Make changes in those two files instead.

You need KiCad 9, poppler (`pdftoppm`, `pdfunite`) and Python 3 with the
packages in `requirements.txt`. Without a local KiCad, prefix each `kicad-cli`
command, and the `dump_pcb.py` step, with
`docker run --rm -v "$PWD":/w -w /w kicad/kicad:9.0`.

```sh
pip install -r requirements.txt

# schematic and its checks
python3 tools/gen_schematic.py /usr/share/kicad/symbols .
kicad-cli sch erc --severity-all -o docs/erc.rpt fan-controller.kicad_sch
kicad-cli sch export netlist -o docs/fan-controller.net fan-controller.kicad_sch

# PCB: gen_pcb.py wants one folder holding all the library footprints it uses
mkdir -p build/fp && cp /usr/share/kicad/footprints/*.pretty/*.kicad_mod build/fp/
python3 tools/photo_trace.py                    # solder-side copper from photo 9
python3 tools/gen_pcb.py build/fp .
python3 tools/dump_pcb.py                       # KiCad's Python: fills zones, writes tools/pcb_geometry.json
kicad-cli pcb drc --schematic-parity --severity-all -o docs/drc.rpt fan-controller.kicad_pcb

# overlays, then the plots and README images
python3 tools/gen_overlay.py                    # docs/overlay/*.png
tools/make_images.sh                            # PDFs, docs/svg, docs/images
```

`gen_schematic.py` refuses to write anything if the drawing would split or
short a net.

## Changelog

- **F, adapter** (21 Dec 2026): an ESP32 adapter schematic for reading the
  firmware, and the chip's serial pins mapped: EUART0 (pins 35 and 36) is free,
  EUART1 and SPI share pins with the LCD.
- **F** (21 Dec 2026): the 15 LCD tracks are traced on photos 31 and 32
  (COM1-8 and SEG12-18) and drawn on the PCB along the copper in photo 28,
  with the backlight, VDD, GND and probe tracks and 9 vias, checked twice by
  an independent review of the overlays. R102 is drawn as a 2010 part. The display board
  was drawn as a mirror image of the real one, and is now the right way round.
  That moves U101's pin 1 to the corner with the package dimple and makes Q101
  a standard base-emitter-collector SOT-23. C1, C3 (two capacitors) and the
  inferred crystal are added from photo 31. Placeholder ports for the relay
  and J10 pads 5 and 6 moved off the traced LCD pins.
- **E, fans** (21 Dec 2026): the fans page now covers only the fan this controller
  drives (the 110 V AC Jinyuda FD1238A1HS); the album's 12 V DC fans were removed.
- **E, update** (21 Dec 2026): every album photo checked. P1 and P2 are unfitted
  (their holes are empty), so J10 is the only link between the boards. R104
  reads 103 (10k). P5's wires are grey. Added the fans page and the photo
  index.

- **E** (20 Dec 2026): the microcontroller is moved about 2 mm to where its
  leads are in the photos, and the display board overlays are mapped on more
  points with a correction for lens distortion, so pads land on the
  photographed leads. D101, Q101 and R101 to R104 are placed and turned as
  photographed, and R101 to R104 are 1206 parts. The display board's
  top-side copper corrects the backlight wiring (VDD, LED, R102, Q101, GND)
  and makes R104 the lower leg of the probe divider.
- **D** (20 Dec 2026): the power board's solder-side copper is traced from the
  photo as copper areas. The connections around BD1, R7, C1 and R6 are
  corrected, the wire link JP2 is added, and the photo overlays are added.
- **C** (20 Dec 2026): first PCBs of both boards, checked against the
  schematic and photos.
- **B** (20 Dec 2026): schematic redrawn on three sheets.

## Safety

The relay pads, P4, P5 and the transformer primary carry mains voltage. Unplug
the unit before handling the boards, and remember that the backup cell keeps
the low-voltage side powered. The transformer is rated 110-130 VAC, so the
unit is for 110 V mains only.

## Licence

Everything in this repository is licensed under the
[Apache License 2.0](LICENSE).
