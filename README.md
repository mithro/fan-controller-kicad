# LF5390B fan controller

A reverse-engineered KiCad 9 schematic and PCB of a mains relay thermostat, the
kind sold to switch cabinet or greenhouse fans on and off by temperature. It was
worked out from photos of one unit; nothing has been measured with a meter yet.

| Front panel | Inside: power board with the display board in front |
|---|---|
| ![Front panel with the LCD and the CLOCK SET, TEMP SET, UP and DOWN buttons](docs/photos/photo-45-front-panel.jpg) | ![Power board with relay, transformer and screw terminals, display board in front](docs/photos/photo-37-assembly.jpg) |

**Status:** revision D, 20 Dec 2026. The power board is traced from photos and
is fairly complete. The display board's underside was not photographed, so most
of its wiring is inferred. See [Open questions](#open-questions).

> **Warning:** parts of both boards carry 110 VAC mains. See [Safety](#safety).

## What it is

The controller reads a temperature probe and switches its 110 VAC fan output
fully on or fully off through a 10 A relay. It does not vary fan speed. It has
two boards:

- **Power board**, silkscreen "LF5390B 1405 V1.0 20150302" (Laifa Electron):
  mains terminals, a 110-130 VAC to 12 VAC transformer, a bridge rectifier, a
  78L05 regulator, a Ni-MH backup cell, the relay, a buzzer and the probe input.
- **Display board** (front panel): an unmarked 44-lead microcontroller,
  probably a Sino Wealth SH79F3283, driving a 15-pin segment LCD, four buttons
  and an unfitted 6-pin programming header.

## Schematic

![Power board schematic](docs/images/schematic-power.png)

Above is the power board sheet; the display board is on
[its own sheet](docs/images/schematic-display.png). All three sheets (overview,
power board, display board) are in [fan-controller.pdf](fan-controller.pdf).
The KiCad sources are `fan-controller.kicad_sch`, `power.kicad_sch` and
`display.kicad_sch`.

## PCB

| Both boards, component side | Power board, solder side (traced copper) |
|---|---|
| ![Both boards from the component side](docs/images/pcb-top.png) | ![Power board solder side with the copper traced from the photo](docs/images/pcb-power-solder-side.png) |

### How the PCB was made

The power board is about 88 x 52 mm (+-5 %, scaled from part spacings). Its
pads were measured on the straightened photo 9, and its solder-side copper is
the copper traced in that photo: each copper area is a KiCad zone on its net
(`tools/photo_trace.py`). Through-hole parts are on the component side, SMD
parts on the solder side, and the wire links are drawn as component-side
tracks. The routed isolation slot round the relay is in the outline.

The display board is about 125 x 32 mm. Its MCU end is measured from photos
27 and 28; the far end, C101 and the buttons are placeholders. No copper is
drawn, so its connections are ratsnest lines.

Schematic parity is clean and DRC finds no copper errors. See
[docs/cross-check.md](docs/cross-check.md) for the details.

## How it works

1. The transformer sits across the mains input P5 and gives 12 VAC. BD1
   rectifies it onto E3 (V_RAW, about 12-16 V), which powers the relay coil
   and the buzzer. R7 is a bleeder across V_RAW.
2. U2 (a 78L05, inferred) makes 5 V from V_RAW, which feeds VDD through D4.
   The Ni-MH cell is trickle-charged from VDD through R1 (120 ohm) and keeps
   the clock and settings through power cuts.
3. The probe on P3 is fed from VDD through R6 and wire link JP1; C4 filters
   the signal, which goes to the display board as NTC_SENSE.
4. The MCU shows the temperature and drives RELAY high to turn on Q3 and the
   relay, which switches P5's live through to P4 (the fans). BUZZER drives Q4
   and the buzzer.

## Connectors

### Screw terminals (power board)

| Ref | Wires | Pin 1 | Pin 2 | Use |
|---|---|---|---|---|
| P5 | black sheathed cable | MAINS_L | MAINS_N | 110 VAC mains in |
| P4 | brown, blue | MAINS_N | FAN_L_SW | Switched 110 VAC out to the fans |
| P3 | red, blue | NTC_SENSE | GND | Temperature probe |

Which mains wire is live is not marked on the board; the relay switches the
one called MAINS_L.

### Joint J10 (power board to display board, 7 pads)

| Pin | Silkscreen | Net | Goes to on the power board |
|---|---|---|---|
| 1 | + | VDD | D4 cathode, E5, R1 |
| 2 | R | RELAY | R4, Q3 base |
| 3 | N | NTC_SENSE | Probe, R6, C4 |
| 4 | B | BUZZER | R5, Q4 base |
| 5 | (none) | HDR5 | No track on the power board |
| 6 | (none) | HDR6 | No track on the power board |
| 7 | G | GND | Ground |

The display board is also soldered into tabs P1 (on V_RAW copper) and P2 (on
VDD copper). Pin 1 of J10 is the pad under "+", at the E3 end.

### Programming header J101 (display board, not fitted)

| Pin | Silkscreen | Net | SH79F3283 function (if that is the chip) |
|---|---|---|---|
| 1 (square) | V | VDD | VDD |
| 2 | S | ISP_S | TMS, P1.1 |
| 3 | O | ISP_O | TDO, P1.0 |
| 4 | I | ISP_I | TDI, P1.2 |
| 5 | K | ISP_K | TCK, P1.3 |
| 6 | G | GND | GND |

## The microcontroller

U101 is an unmarked LQFP-44. The best guess is a **Sino Wealth SH79F3283**, an
8051 with a segment LCD driver (moderate confidence):

- The header letters G K I O S V match Sino Wealth's 4-wire debug port (TCK,
  TDI, TDO, TMS plus power). Holtek, Nuvoton, STC, Sonix and Padauk parts use
  2-wire, 3-wire or serial programming instead.
- It comes in LQFP-44, drives a segment LCD directly, has a 12-bit ADC for the
  probe, and runs from 2.0 to 5.5 V with a 32.768 kHz crystal for the clock.

Runners-up are other Sino Wealth SH79F parts with an LCD driver in 44 leads.
The symbol and footprint are numbered by the SH79F3283 pinout. VDD, VSS, the
debug pins, BUZ and the COM/SEG pins follow its datasheet; which ports drive
the relay, backlight, keys and ADC are placeholders (`U101_PINS` in
`tools/netlist_data.py`).

### Reading the firmware

- Sino Wealth's own debugger and ProWriter software use this header.
- [gashtaan/sinowealth-8051-dumper](https://github.com/gashtaan/sinowealth-8051-dumper)
  is an open-source dumper for an Arduino that uses the same four lines. It
  has not been tested on the SH79F3283.
- These chips have a code-protection option that is often set. No open tool
  is known to get past it.

To try it safely, disconnect mains, power the board through the header's V
pin, and use read commands only: an erase or unlock step clears the flash.

## How sure each part is

Every symbol shows a tag under its value, and carries `Source`, `Photos`,
`Silkscreen` and `Notes` fields:

- **[R] Read**: text or markings read off the board in a photo.
- **[T] Traced**: copper followed from pad to pad in a photo.
- **[I] Inferred**: judged from the part type, the layout or common practice.

On the power board, all the solder-side copper is traced (photo 9). Inferred:
U2's type and pinout, D4's direction, the capacitor values, and two joins
hidden at a silkscreen edge or a narrow neck. On the display board only the
MCU end of the component side was photographed, so most of its connections
are inferred. [docs/netlist.md](docs/netlist.md) gives the confidence for
every net, and [Open questions](#open-questions) lists
what is still uncertain.

## Photo overlays

`docs/overlay/` has the PCB laid over the photos, with each visible copper area
named by its net and each part by its reference and value. These are the best
way to check the work against the real board.

![Solder side of the power board with every copper area named by net](docs/overlay/power-solder-side.png)

- [power-solder-side.png](docs/overlay/power-solder-side.png) and four zoomed
  crops (`power-solder-side-zoom-1.png` to `-4.png`): every copper area by net.
- [power-component-side.png](docs/overlay/power-component-side.png): parts and
  wire links.
- [display-photo-27.png](docs/overlay/display-photo-27.png) and
  [display-photo-28.png](docs/overlay/display-photo-28.png): display board pads
  by net.

## Open questions

The main ones, with the details in [docs/cross-check.md](docs/cross-check.md):

- R6 is marked 101 (100 ohm), which is low for feeding an NTC probe. A meter
  reading of R6 and of the probe would settle it.
- The display board's wiring: a photo of its underside would replace most of
  the inferred nets.
- The microcontroller's identity: U101 from straight above in low-angle light
  might show a faint marking.
- U2's type: a photo of its flat face.
- Scale: a ruler beside the power board would firm up the board size.

## Photos

The work is based on a 58-photo album of the unit taken on 20 Dec 2026, numbered
here in album order. Photos 6-22 show the power board, 15 and 27-49 the display
board and front panel. The ones used most are in `docs/photos/`: photo 9 (solder
side, straightened to 12 px per mm), photo 10 (component side, straightened),
photos 27 and 28 (display board), photo 37 (the assembly) and photo 45 (front
panel).

## Repository layout

| Path | What it is |
|---|---|
| `fan-controller.kicad_pro` | KiCad 9 project |
| `fan-controller.kicad_sch`, `power.kicad_sch`, `display.kicad_sch` | Schematic: overview sheet and one sheet per board |
| `fan-controller.kicad_pcb` | Both boards as photographed |
| `fan-controller.kicad_sym`, `fan-controller.pretty/` | Project symbols (MCU, LCD) and footprints drawn from the measured pads |
| `fan-controller.pdf`, `fan-controller-pcb.pdf`, `docs/svg/` | Plots of the schematic and PCB |
| `docs/overlay/` | The PCB overlaid on the photos, with every visible track and part named |
| `docs/photos/` | The photos the work is based on, straightened where needed |
| `docs/images/` | Schematic and PCB images used in this README |
| `docs/netlist.md` | Every net and part with how it was established |
| `docs/cross-check.md` | PCB vs schematic vs photos, with the open questions |
| `docs/trace-log.md` | How each connection was found, photo by photo |
| `docs/erc.rpt`, `docs/drc.rpt`, `docs/fan-controller.net` | KiCad ERC and DRC reports and the exported netlist |
| `tools/` | Python scripts that generate the schematic, PCB and overlays |

## Regenerating

The schematic, PCB and overlays are generated from `tools/netlist_data.py`
(parts, pins and nets with their evidence) and `tools/pcb_data.py` (measured
positions). Change connections there, not in KiCad, or edit in KiCad and treat
the scripts as a one-off.

You need KiCad 9 (for example the `kicad/kicad:9.0` Docker image) and Python 3
with numpy, scipy, Pillow, scikit-image and shapely.

```sh
python3 -I tools/gen_schematic.py /usr/share/kicad/symbols .
kicad-cli sch erc --severity-all -o docs/erc.rpt fan-controller.kicad_sch
kicad-cli sch export netlist -o docs/fan-controller.net fan-controller.kicad_sch
kicad-cli sch export pdf -o fan-controller.pdf fan-controller.kicad_sch
kicad-cli sch export svg -o docs/svg fan-controller.kicad_sch

python3 -I tools/photo_trace.py                       # solder-side copper from photo 9
python3 -I tools/gen_pcb.py <dir-of-library-footprints> .
python3 tools/dump_pcb.py                             # in KiCad's Python: fills zones, writes tools/pcb_geometry.json
kicad-cli pcb drc --schematic-parity --severity-all -o docs/drc.rpt fan-controller.kicad_pcb
python3 -I tools/gen_overlay.py                       # docs/overlay/*.png
```

`gen_pcb.py` takes a folder holding the KiCad library `.kicad_mod` files it
uses. `gen_schematic.py` refuses to write anything if the drawing would split
or short a net.

## Safety

The relay pads, P4, P5 and the transformer primary carry mains voltage. Unplug
the unit before handling the boards. The transformer is rated 110-130 VAC, so
the unit is for 110 V mains only.

## Licence

No licence has been chosen yet.
