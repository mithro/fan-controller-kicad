# ESP32 adapter: reading the firmware and a serial link

This page covers two ways to talk to the controller's microcontroller (U101,
most likely a Sino Wealth SH79F3283) from an ESP32:

1. **The debug header J101**, to read the existing firmware. This works with
   the chip's built-in debug port, so the stock firmware is not involved.
2. **A UART**, as a way for the controller to report temperatures and take
   commands. The chip has a free UART, but the stock firmware almost certainly
   doesn't use it, so this needs new firmware on U101.

Nothing here has been built or tested. The adapter schematic is
[adapter/esp32-adapter.kicad_sch](../adapter/esp32-adapter.kicad_sch)
([PDF](../adapter/esp32-adapter.pdf)). Its ERC has no errors; the three
warnings are KiCad noting that two derived MOSFET symbols are stored
flattened.

![ESP32 adapter schematic](images/esp32-adapter.png)

Tags used on this page:

- **[R] Read**, **[T] Traced**, **[I] Inferred**: as in the
  [README](../README.md#schematic).
- **[DS] Datasheet**: from the SH79F3283 datasheet, as cited in
  [sinowealth-debug-protocol.md](sinowealth-debug-protocol.md#15-sources).

## Serial pathways on the board

The SH79F3283 has two enhanced UARTs (EUART0 and EUART1) and an SPI port
**[DS]**. This is where their pins go on this board.

| U101 pin | Port | Serial function **[DS]** | On this board | Usable? |
|---|---|---|---|---|
| 35 | P2.0 | RXD0 (EUART0 receive) | No track on the top side (photo 32) **[T]** | **Yes**, by a fly wire to the lead |
| 36 | P2.1 | TXD0 (EUART0 transmit) | No track on the top side (photo 32) **[T]** | **Yes**, by a fly wire to the lead |
| 37 | P2.2 | RXD1, MOSI | No track on the top side **[T]** | Only on its own: its partners are taken |
| 38 | P2.3 | TXD1, MISO | LCD pin 7 (SEG12) **[T]** | No |
| 39 | P2.4 | SCK | LCD pin 6 (SEG13) **[T]** | No |
| 40 | P2.5 | SS | LCD pin 5 (SEG14) **[T]** | No |
| 27-30 | P1.0-P1.3 | Debug port (TDO/SWE, TMS, TDI, TCK) | Header J101 through vias (photo 28) **[T]**, J101 to the vias **[I]** | Yes, as a software UART with new firmware |

So the practical choices are:

- **EUART0 on pins 35 and 36.** A real hardware UART on two unused leads.
  They are the 2nd and 3rd leads from the bottom corner on the chip's edge
  facing the LCD, two leads past the one carrying the LCD pin 7 track
  (pin 38). An LQFP pad can only reach the bottom layer through a via, and no
  via is seen beside these two, so they are very likely unconnected **[I]**.
  Tapping them means soldering 0.1 mm enamelled wire to the lead toes, at
  0.8 mm pitch. A bridge to the neighbouring lead is the main risk.
- **J101.** No soldering on the chip, and the header is already there. P1.0
  to P1.3 have no UART, so new firmware would have to bit-bang one, for
  example TX on P1.0 and RX on P1.2. While the debug port is in use these pins
  can't be used for anything else **[DS]**.

What the stock firmware does with pins 35 and 36 is unknown **[I]**. Most
thermostats like this have no serial output, and the pins look unused. The
safe way to find out is to power the board from the adapter (see
[Powering the board](#powering-the-board)) and watch pin 36 with a logic
analyser or the ESP32 at common baud rates. Mains is not needed for that, but
the relay and fans won't run without it.

Using either pathway for two-way communication needs new firmware on U101.
Writing new firmware erases the old, so read and save the original first
(below), and only write once the full image is saved and checked.

## Wiring

The ESP32 is any board with an ESP32-WROOM-32E module and its own USB and
3.3 V regulator (a DevKitC or similar). Use a WROOM, not a WROVER: on a WROVER
GPIO16 and GPIO17 are used by the PSRAM.

| ESP32 | Net | Through | To | U101 pin |
|---|---|---|---|---|
| GPIO18 | TCK_E | R1, 220 Ω | J101 pin 5 (K) | 30, P1.3 |
| GPIO19 | TMS_E | R2, 220 Ω | J101 pin 2 (S) | 28, P1.1 |
| GPIO21 | TDI_E | R3, 220 Ω | J101 pin 4 (I) | 29, P1.2 |
| GPIO22 | TDO_E | R4, 220 Ω | J101 pin 3 (O) | 27, P1.0 |
| GPIO25 | VT_EN_N | Q1 gate | (target power on when low) | |
| GPIO26 | VT_DISCH | Q2 gate | (target power drained when high) | |
| GPIO16 | U_RX | Q3 level shifter | J2 pin 2 (RXI) | 36, TXD0 |
| GPIO17 | U_TX | Q4 level shifter | J2 pin 1 (TXO) | 35, RXD0 |
| 3V3 | VT_SW | Q1, then JP1 | J101 pin 1 (V) | 12, VDD |
| GND | GND | | J101 pin 6 (G), J2 pin 3 | 7, VSS |

J101 pin 1 is the square pad. The J101-to-U101 pin numbers are from the
datasheet **[DS]**; that J101 is wired straight to them is inferred **[I]**
(see [Checks before connecting](#checks-before-connecting)).

The GPIO choices avoid the ESP32's strapping pins (GPIO0, 2, 5, 12 and 15)
and the flash pins. TDO is on GPIO22 rather than one of the input-only pins
(34-39) because those have no internal pull-up, and the debug port reads TDO
with a pull-up (sinodude-serial does the same). GPIO16 and GPIO17 are UART2's
default pins.

The 220 Ω series resistors limit the current if both sides drive a line at
the same time, for example while the target is starting up.

## Powering the board

The debug port can only be entered within a short time after the chip powers
up (see [section 5](sinowealth-debug-protocol.md#5-entering-programming-mode)),
so the adapter has to switch the board's VDD itself:

- **Q1 (AO3401A)** switches the ESP32's 3.3 V to the board. R5 holds it off
  while the ESP32 boots. GPIO25 low turns it on.
- **Q2 (2N7002) and R7 (100 Ω)** drain the board's VDD when GPIO26 is high,
  so each power cycle really resets U101. The board's VDD rail has 470 µF
  (C102) on it **[R]**; through 100 Ω it falls to under 0.1 V in about
  0.2 s **[I]**. R6 keeps Q2 off while the ESP32 boots.
- **JP1** connects the switched 3.3 V to J101's V pin. Fit it only with mains
  unplugged and BT1 removed. Leave it open whenever the board runs from mains:
  otherwise the board's own VDD (about 4.3 V) feeds back through Q1's body
  diode into the ESP32's 3.3 V rail.

Switching on charges C102 from 3.3 V. That inrush can brown out the ESP32 if
its 3.3 V regulator is small; if it does, add a few ohms in series with JP1 or
use a load switch with a controlled rise time **[I]**.

Powering VDD from the header powers everything on the VDD net: the whole
display board and the VDD parts of the power board **[I]**. The relay coil
runs from the unregulated supply, so the relay stays off.

If the chip's low-voltage reset is set to 3.7 V or 4.1 V, it may not start at
3.3 V **[I]**. The fallback is a 5 V target supply and level shifting on the
four debug lines, as on the UART lines.

## The UART level shifters

Q3 and Q4 are the usual BSS138 two-way level shifters. The ESP32 side is
pulled up to 3.3 V (R8, R9) and the board side to the board's VDD (R10, R11).
The board's VDD comes from J101's V pin through VT_BOARD, so the shifters work
both when the adapter powers the board (3.3 V on both sides) and when the
board runs from mains with JP1 open (about 4.3 V on the board side).

A 3.3 V output is enough for U101's input at 3.3 V, but at 4.3 V its input
high threshold is 0.7 × VDD, about 3.0 V **[DS]**, which leaves little margin.
The ESP32's inputs must not see 4.3 V. The shifters cover both.

## Safety

- **Mains.** The power board carries 110 V AC. Do not connect the adapter with
  mains connected unless you have checked that the low-voltage side is
  isolated from mains (below), and then use a USB isolator between the ESP32
  and the computer.
- **Isolation.** The low-voltage side is fed by a transformer **[R]**, so it
  should be isolated from mains **[I]**. Check it before relying on it: with
  mains unplugged, measure the resistance from the board's GND to each mains
  terminal. It should be open circuit.
- **Backup cell.** Remove BT1 before powering the board from the adapter. The
  cell keeps VDD up, stops a clean power cycle, and would be charged through
  R1 from the header.
- **Erasing.** An erase, an "unlock" that erases, or writing new firmware
  destroys the original firmware for good. Use read commands only until a
  full image is saved and has been read twice with the same result. See
  [section 13](sinowealth-debug-protocol.md#13-risks).

## Checks before connecting

With mains unplugged and BT1 removed, a meter settles the inferred parts of
the wiring:

1. J101 pin 1 to U101 pin 12 (VDD), and pin 6 to pin 7 (VSS).
2. J101 S, O, I and K to U101 pins 28, 27, 29 and 30.
3. U101 pins 35 and 36 to anything else on the board. They should connect to
   nothing.
4. The board's GND to each mains terminal: open circuit.

## Firmware plan

The ESP32 firmware follows the outline in
[section 12 of the protocol notes](sinowealth-debug-protocol.md#12-esp32-port-outline).
In short:

1. **Bring-up.** Check Q1 and Q2 with a scope and no board connected: GPIO25
   switching, the rise time, and the drain-down time.
2. **Debug port, read only.** Port the entry sequence and the JTAG and ICP
   reads from gashtaan's sinowealth-8051-dumper and carlossless's sinodude.
   Expose them over USB with the sinodude-serial command set (115200 baud),
   so the sinodude host tool can drive the ESP32 with
   `--programmer sinodude-serial`. The first build answers every write, erase
   and key command with an error, and its ICP layer refuses to send the
   erase and write opcodes listed in section 12.
3. **Identify the chip.** Read the JTAG ID and part number. Stop if they are
   not the SH79F3283's.
4. **Read the custom block**, then the flash twice, and compare. If the part
   is read-protected the reads come back as 0xFF.
5. **Serial link.** Only after the original firmware is saved: new firmware
   for U101 that keeps the thermostat working and adds a command protocol on
   EUART0 (pins 35 and 36), with the ESP32 bridging it to Wi-Fi or USB.

## Parts

| Ref | Part | Job |
|---|---|---|
| U1 | ESP32-WROOM-32E dev board | Host |
| Q1 | AO3401A, SOT-23 | Target power switch |
| Q2 | 2N7002, SOT-23 | Target power drain |
| Q3, Q4 | BSS138, SOT-23 | UART level shifters |
| R1-R4 | 220 Ω, 0805 | Debug line series resistors |
| R5, R8-R11 | 10 kΩ, 0805 | Pull-ups |
| R6 | 100 kΩ, 0805 | Q2 gate pull-down |
| R7 | 100 Ω, 1206 | Drain resistor |
| JP1 | 2-pin header and jumper | Connects target power |
| J1 | 1×6 2.54 mm header | To J101 |
| J2 | 1×3 2.54 mm header | Fly wires to U101 pins 35 and 36 |

## Regenerating

The schematic is generated by
[tools/gen_esp32_adapter.py](../tools/gen_esp32_adapter.py) from KiCad's
standard symbol libraries:

```
python3 -I tools/gen_esp32_adapter.py /usr/share/kicad/symbols .
kicad-cli sch erc --severity-all -o adapter/erc.rpt adapter/esp32-adapter.kicad_sch
kicad-cli sch export pdf -o adapter/esp32-adapter.pdf adapter/esp32-adapter.kicad_sch
```
