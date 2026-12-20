# Sino Wealth SH79F3283 and its debug / ICP interface

This page collects what is publicly known about the microcontroller that is
probably on the display board (U101), and about the 4-wire and single-wire
interface behind the unfitted G K I O S V header (J101). The goal is to read
the firmware out without changing anything, and possibly to do it from an
ESP32.

Research date: 20 Dec 2026. Nothing on this page has been tried on the real
board yet.

How sure each statement is:

- **[DS]**: from a Sino Wealth datasheet.
- **[CODE]**: from open-source code that is reported to work on real chips (it
  has not been tested on this board).
- **[INF]**: inferred: a reasonable reading of the sources that nothing
  confirms yet.
- **[?]**: unknown or contradictory.

Sources are listed at the end with the exact versions read; the numbers in
square brackets, such as [S1], refer to them.

## Contents

1. [Which chip this is](#1-which-chip-this-is)
2. [Pins on this board](#2-pins-on-this-board)
3. [Electrical requirements](#3-electrical-requirements)
4. [Memory map seen through ICP](#4-memory-map-seen-through-icp)
5. [Entering programming mode](#5-entering-programming-mode)
6. [ICP mode: framing and command set](#6-icp-mode-framing-and-command-set)
7. [JTAG mode](#7-jtag-mode)
8. [Single-wire (SWE) mode](#8-single-wire-swe-mode)
9. [Reading the flash, step by step](#9-reading-the-flash-step-by-step)
10. [Code protection](#10-code-protection)
11. [Tools](#11-tools)
12. [ESP32 port outline](#12-esp32-port-outline)
13. [Risks](#13-risks)
14. [Open questions](#14-open-questions)
15. [Sources](#15-sources)

## 1. Which chip this is

U101 is an unmarked LQFP-44. It is probably a Sino Wealth SH79F3283 **[INF]**
(see the README for why). The best non-destructive way to confirm it is to
connect through the header and read two identity values:

| Value | Expected for SH79F3283 | Where it comes from |
|---|---|---|
| JTAG ID (16 bits) | `0x3283` | sinodude part table [S5] **[CODE]** |
| Part number, 5 bytes at custom-block address `0x0A09` | `79 F3 28 30 00` | sinodude part table and reader [S5] **[CODE]** |

The JTAG ID alone does not settle it: sinodude lists `0x3283` for the
SH79F3283, SH79F3284, SH79F3285 and SH79F3214 too. The SH79F3283A reports
`0x283A`. The 5-byte part number tells them apart. A locked or blank part may
answer the part-number read with all `0x00` or all `0xFF` [S5] **[CODE]**.

### SH79F3283 summary

| Item | Value | Source |
|---|---|---|
| Core | Enhanced 8051 (1T class), "Enhanced 8051 microcontroller with 12bit ADC" | [S1] **[DS]** |
| Flash | 32 KB; ICP and SSP (self-programming) | [S1] **[DS]** |
| Flash sector | 1 KB | [S5] **[CODE]** |
| Data "EEPROM-like" | 1024 bytes per the datasheet; sinodude's part file says 2048 **[?]** | [S1] **[DS]**, [S5] |
| RAM | 256 B internal, 1280 B external, 28 B LCD RAM | [S1] **[DS]** |
| Supply | 2.0 to 5.5 V | [S1], [S3] **[DS]** |
| Oscillators | 32.768 kHz crystal, 2-16 MHz crystal or ceramic, internal 12 MHz RC (+/-2 %) and 128 kHz RC; chosen by code option OP_OSC | [S1] **[DS]** |
| LCD | up to 8 x 24 (1/8 duty, 1/4 bias) or 4 x 28 (1/4 duty, 1/3 bias) | [S1] **[DS]** |
| LED | 3-8 x 8 dots | [S1] **[DS]** |
| ADC | 12-bit, 9 channels, plus comparator | [S1] **[DS]** |
| Other | buzzer output, 2 EUARTs, SPI, PWM, CRC unit, WDT, LVR | [S1] **[DS]** |
| Packages | TQFP48, LQFP44, LQFP32 | [S1] **[DS]** |
| Debug | 4-wire JTAG-style ICP on P1.0-P1.3, single-wire "SWE" on P1.0 | [S1], [S3] **[DS]** |
| Datasheet version | V2.0, "Original Jun. 2021" in the change notice | [S1] **[DS]** |
| Programming voltages supported by the vendor tools | 5 V and 3.3 V | [S5] **[CODE]** |

## 2. Pins on this board

LQFP-44 pin numbers are from datasheet table 4.1 [S2] **[DS]**. That the
header is wired straight to these pins is **[INF]**: the display board's
underside can't be photographed, because the two boards are soldered
together. On the top side, pins 27, 28 and 29 each run to a via (photo 28);
pin 30 has no visible track.

| J101 pin | Silkscreen | Signal | MCU pin | LQFP-44 pin | Direction (MCU side) |
|---|---|---|---|---|---|
| 1 (square) | V | VDD | VDD | 12 | power |
| 2 | S | TMS | P1.1 | 28 | input |
| 3 | O | TDO, also SWE | P1.0 | 27 | output (SWE: both ways) |
| 4 | I | TDI | P1.2 | 29 | input |
| 5 | K | TCK | P1.3 | 30 | input |
| 6 | G | GND | VSS | 7 | ground |

Other pins worth knowing about: RST/P5.2 is pin 10 (active low, internal pull-up
of about 30 kOhm; can be turned into an I/O pin by code option OP_RST), BUZ/P5.3
is pin 11 [S2], [S3] **[DS]**.

"When P1.0-1.3 used as debug interface, functions of P1.0-1.3 are blocked"
[S3] **[DS]**. In normal use P1.0-P1.3 are also SEG1-SEG4 for the LCD. This
board doesn't use them for the LCD: all 15 LCD lines are traced to COM1-8 and
SEG12-18 (pins 19-26 and 38-44), so the debug lines carry no LCD load
**[INF]** (traced on the top side; see the README).

The datasheet advises isolating the six programming pins from the application
circuit with jumpers while programming, because "the programming signals are
very sensitive" [S4] **[DS]** (wording from the sibling SH79F6488; the SH79F3283
manual says the same in English on page 26 [S1]).

## 3. Electrical requirements

- **Target supply.** The programmer supplies the target and must be able to
  switch it, because programming mode can only be entered within a short time
  after power-up (section 5). sinodude-serial switches target VCC with a
  P-channel MOSFET on a GPIO [S5] **[CODE]**. The vendor tools offer 3.3 V,
  5 V or external supply for this part [S5] **[CODE]**.
- **This board's VDD rail is hard to switch.** On this board VDD is also fed by
  the 78L05 through D4, held up by C102 (470 uF) and E5, and backed by the
  Ni-MH cell BT1 through R1 (see the README) **[INF]**. Before connecting a
  programmer: disconnect mains, and disconnect BT1. The SinoLink driver notes
  that some boards' VDD capacitors need about 1.5 s to drain far enough for the
  chip to reset [S5] **[CODE]**; with 470 uF and little load this board may need
  longer, or a bleed resistor across VDD during programming **[INF]**.
- **Load on the rail.** Powering VDD from the header powers everything on the
  VDD net (the whole display board, plus the parts of the power board on VDD)
  **[INF]**. Budget for C102's inrush when switching on.
- **Logic levels.** The pins run at VDD. Driving them from a 3.3 V host is
  simplest with the target also at 3.3 V **[INF]**. For a 5 V target the input
  high threshold should be checked in the datasheet's DC characteristics before
  driving it from 3.3 V logic **[?]**.
- **Low-voltage reset.** If the firmware's code options enable LVR at 4.1 V or
  3.7 V (OP_LVREN, OP_LVRLE), the chip may hold itself in reset at 3.3 V
  [S5] **[CODE]** for the option bits. Whether LVR blocks ICP entry is not known
  **[?]**; if 3.3 V entry fails, try 5 V.
- **TDO pull.** sinodude-serial reads TDO with the AVR's internal pull-up on
  [S5] **[CODE]**.
- **SWE stability.** If VDD rises or falls more slowly than 500 ms/V, the
  datasheet recommends a 47 kOhm to 1 MOhm resistor from the SWE pin (P1.0) to
  GND or VDD [S3] **[DS]**.
- **Keep TCK high while idle.** In the READY state TCK must stay high; if it
  goes low (for example while the host resets) the target leaves programming
  mode [S6] **[CODE]**.

## 4. Memory map seen through ICP

ICP sees two address spaces: the code flash, and a "custom block" that holds
identity, code options and protection. Addresses below are custom-block
addresses for this part (chip type 2, custom block type 2) [S5] **[CODE]**.

| Custom address | Size | Contents |
|---|---|---|
| `0x0800` | 4 | Customer ID |
| `0x0804` | 2 | Operation number |
| `0x0806` | 4 | Code options (option bytes 0-3) |
| `0x080A` | 25 (`0x19`) | Protection record (section 10) |
| `0x083C` | 4 | Serial number |
| `0x0A00` | 16 | Product block; part number in bytes 9-13 (`0x0A09`-`0x0A0D`) |

gashtaan's dumper reads the same places: for custom block type 2 it reads the
part number at `0x0A00 + 9` and 64 bytes of options at custom `0x0800`
[S6] **[CODE]**.

Code flash: `0x0000`-`0x7FFF`. Address `0x0000` should hold the reset vector,
usually `LJMP` (`0x02`) [S6], [S7] **[CODE]**.

### Code option bits

From sinodude's SH79F3283 table, which it generated from the vendor's part
description files [S5] **[CODE]**. Factory default bytes are
`02 00 00 8C`; editable-bit mask `FB E9 CF 5F`.

| Byte | Bits | Name | Meaning |
|---|---|---|---|
| 0 | 7 | OP_WDT | 0 WDT on, 1 WDT off |
| 0 | 6 | OP_WDTPD | 1 WDT also runs in power-down |
| 0 | 5 | OP_RST | 0 P5.2 is RST, 1 P5.2 is I/O |
| 0 | 4-3 | OP_WMT | oscillator warm-up time, 0 longest to 3 shortest |
| 0 | 1-0 | OP_OSCRFB | crystal feedback resistor 2M / 1M / 500K / 300K |
| 1 | 7 | OP_LVREN | 1 LVR on |
| 1 | 6-5 | OP_LVRLE | LVR level 4.1 / 3.7 / 2.8 / 2.1 V |
| 1 | 3 | OP_SCM | clock monitor during warm-up |
| 1 | 0 | OP_MODSW | LCD/LED counter behaviour |
| 2 | 7 | OP_PORTDRIVE | port drive strength (not P3) |
| 2 | 6 | OP_P1DRIVE | P1 drive strength |
| 2 | 3-0 | OP_OSC | oscillator selection (12M/8M/16M RC, 128K RC, 32.768K crystal, 2-12M crystal, in combinations) |
| 3 | 7 | OP_ISP | ISP (bootloader) enable; not editable |
| 3 | 6 | OP_TF3 | TF3 cleared by hardware or software |
| 3 | 4-2 | OP_OSCDRIVE | crystal or ceramic drive for the chosen frequency |
| 3 | 1 | OP_P33-P30 | P3.0-P3.3 sink strength |
| 3 | 0 | OP_P37-P34 | P3.4-P3.7 sink strength |

## 5. Entering programming mode

The datasheet only says: "Only after the four pins are inputted the specified
waveform, the CPU will enter the programming mode", and refers to the Flash
Programmer user guide, which is not public [S1] **[DS]**. The sequence below is
what two independent open implementations use [S5], [S6] **[CODE]**. Neither
says where it came from; it is presumably copied from captures of the vendor
programmer **[INF]**.

All timing is from the AVR code; half-periods are 2 us, so the lines toggle at
about 125-250 kHz.

1. Power the target off and let VDD fall far enough for a reset.
2. Power the target on. gashtaan: "The host has to communicate with target MCU
   within few tens of milliseconds since powering up" [S6]. sinodude-serial
   waits 5 ms after switching power on [S5].
3. Set TCK, TDI and TMS high. Wait 3 ms (sinodude) or 500 us (gashtaan).
4. TCK low for 1-2 us, then high; wait 50 us.
5. 165 pulses on TMS (low 2 us, high 2 us).
6. 105 pulses on TDI (low 2 us, high 2 us).
7. 90 pulses on TCK (low 2 us, high 2 us).
8. A long run of TMS pulses (low 2 us, high 2 us): 25,600 in gashtaan's
   dumper, 20,480 in sinodude.
9. Wait 8 us, then set TMS low.
10. Send the **mode byte** for ICP, 150 (`0x96`) (framing below).
11. Clock TCK (high 2 us, low 2 us): 25,600 times in the dumper, 1,644 times in
    sinodude.
12. Go to READY (see "reset" below).
13. Check the link (section 6): set the instruction-buffer offset to `0x69`,
    read it back, and expect `0x69`.

**Mode byte framing.** TCK low, 2 us. Then 8 bits MSB first: put the bit on
TDI, TCK high 2 us, TCK low 2 us. Then two more TCK pulses (high 2 us, low
2 us) with TDI unchanged.

| Mode byte | Mode |
|---|---|
| 150 (`0x96`) | ICP |
| 165 (`0xA5`) | JTAG |

**Reset to READY.** From ICP: TCK high (sinodude then waits 8 us), TMS high
2 us, TMS low 2 us. From JTAG: 35 clocks with TMS high, then TCK high and TMS
low. Switching between modes always goes through READY and then sends the new
mode byte. After the ICP mode byte both tools wait 800 us and send a ping
(`0x49 0xFF`).

## 6. ICP mode: framing and command set

**Sending a byte.** MSB first. For each bit: set TDI, wait 1-2 us, TCK high,
wait 1-2 us, TCK low. Then one more TCK pulse (a 9th clock), then TDI low
[S5], [S6] **[CODE]**.

**Receiving a byte.** LSB first. For each bit: TCK high, TCK low, then sample
TDO. Then one more TCK pulse [S5], [S6] **[CODE]**.

**Status byte after an erase.** As receiving, but with TDI held high for the
whole byte; sinodude says sampling TDO once instead gives the wrong answer
[S5] **[CODE]**.

**Exchanging a byte while writing.** Bits go out MSB first on TDI while TDO is
sampled into the reply LSB first, on the same clocks [S5] **[CODE]**.

### Commands

| Byte | Name used in code | Arguments | Notes | Changes the chip? |
|---|---|---|---|---|
| `0x40` | SET_IB_OFFSET_L | address low byte | instruction-buffer offset | no |
| `0x41` | SET_IB_OFFSET_H | address high byte | | no |
| `0x42` | SET_IB_DATA | 1 data byte | used before write and erase | sets up a write |
| `0x43` | GET_IB_OFFSET | then read 2 bytes | link check: first byte must equal what `0x40` set | no |
| `0x44` | READ_FLASH | then read N bytes | streams code flash from the offset | no |
| `0x46` | select space | 2 bytes | `0xFE 0xFF` before reads (chip types other than 1); `0xF0 0xFF` before writes and erases on chip types 2, 4, 6 and 7 | no on its own |
| `0x49` | PING | `0xFF` | sent after entering ICP | no |
| `0x4A` | READ_CUSTOM_BLOCK | then read N bytes | streams the custom block | no |
| `0x4B` | send key | 8 bytes | 6-byte customer password plus 2 bytes padding; unlock (section 10) | not known **[?]** |
| `0x4C` | SET_XPAGE | address bits 16-23 | only chip types 4 and 7; not this part | no |

Sources: gashtaan's dumper and bootloader updater [S6], [S7] and sinodude
[S5] **[CODE]**.

### Write and erase framing (for reference only: do not send these)

These are documented so that a read-only tool can block them.

**Program flash** (sinodude and gashtaan's updater) [S5], [S7] **[CODE]**:
`46 F0 FF`, `40 lo`, `41 hi`, `42 data[0]`, then `6E` (code flash) or `A5`
(custom block), then the fixed bytes `15 0A 09 06`, then `data[1]`; wait 10 us;
send `00` and check TDO is high. For each further byte, exchange it (the reply
must equal the byte sent two places earlier), wait 5 us, send `00` and check
TDO is high. End with `00 AA` (TDO must be high), then `00 00`. The meaning of
`15 0A 09 06` is not known; it looks like a fixed confirmation key **[INF]**.

**Erase** [S5] **[CODE]**: `46 F0 FF`, `40 lo`, `41 hi`, `42 00`, an erase
opcode, `15 0A 09 06 FF`, wait 150 ms (chip type 2) or 30 ms, then read the
status byte; `0x00` means success.

| Erase opcode (chip type 2) | Effect according to sinodude |
|---|---|
| `0xE6` | sector erase |
| `0x55` | data EEPROM page erase |
| `0xAA` | mass erase |
| `0xDA` | "protected mass" erase |
| `0x5E` | erases the product-identity record, "which no write path can restore" |
| `0x2D` | wider erase (ISP and E2 size changes) |
| `0xC3` | code, ISP area and EEPROM |

The datasheet's self-programming (SSP) section uses the same values: `0xE6`
sector erase and `0x6E` sector programming [S1] **[DS]**. That matches the ICP
opcodes and supports the open tools' reading of them.

## 7. JTAG mode

Besides the byte-oriented ICP mode, the same four pins carry a JTAG-like debug
port, entered with mode byte 165 (`0xA5`) [S5], [S6] **[CODE]**.

- The TAP state machine is driven in the usual way: TMS is set, TCK goes high,
  TDO is sampled while TCK is high, TCK goes low.
- The instruction register is **4 bits**, shifted LSB first.
- **IDCODE is instruction 14**; it returns a 16-bit value (`0x3283` expected).
- Setup after entering the mode, in both tools: 8 clocks with TMS high; IR 2,
  DR(4) = 4; IR 3, DR(23) = `0x403000`, wait 50 us, DR(23) = `0x402000`, then
  `0x400000`; IR 2, DR(4) = 1; IR 12. gashtaan's dumper also writes
  DR(23) = `0x630000`, `0x670000` ... `0x7F0000` (step `0x040000`), which he
  describes as "most likely breakpoints initialization" [S6].
- **Flash read through JTAG** (gashtaan's fallback method): IR 0; then for each
  address one DR scan of 16 address bits (MSB first), the six bits `0 0 0 1 0
  0` ("meaning of this sequence is unknown to me"), then 8 data bits with TMS
  high on the last. The byte that comes back belongs to the address shifted in
  the previous scan, so the first result is discarded [S6] **[CODE]**.
- Banked parts over 64 KB load PBANK with `MOV direct,#data` opcodes shifted in
  as 8-bit DR values. This is not needed for a 32 KB part, but it shows that
  the JTAG path feeds 8051 instructions to the core [S6] **[CODE]**. A read
  through JTAG therefore probably goes through the CPU, and is likely blocked by
  the MOVC-inhibit protection bits **[INF]**.

## 8. Single-wire (SWE) mode

The SH79F3283 also has a single-wire debug pin, SWE, which shares P1.0 (header
pin O) [S3] **[DS]**, and the datasheet says the part supports "SWE simulation,
write and read" [S1] **[DS]**.

The protocol is not public. What is known comes from the SinoLink driver in
sinodude, which can use it [S5] **[CODE]**:

- The genuine SinoLink drives single-wire on the same line it uses for TDO.
- It is offered only for parts whose vendor description has the single-wire
  capability bit (`0x80000` in "writer capacity"); this part has it
  (`0xCD7FF`).
- Its error codes mention a sync step in which the target answers with a pulse
  that must be 32-512 us long, and separate address, receive and write
  frames.

The 4-wire mode is the one to use; SWE is listed for completeness.

## 9. Reading the flash, step by step

This is the read-only sequence, built from the two tools [S5], [S6]
**[CODE]**:

1. Disconnect mains and the backup cell; connect G, V, K, I, O, S.
2. Power-cycle the target and run the entry sequence (section 5).
3. Link check: `40 69`, `41 FF` (sinodude also sends an extra `FF`), `43`,
   read 2 bytes; the first must be `0x69`.
4. JTAG ID: switch to JTAG, IR 14, read 16 bits; switch back to ICP.
5. Part number: `46 FE FF`, `40 00`, `41 0A`, `4A`, read 16 bytes and take bytes
   9-13 (sinodude's method); then reset to READY.
6. Identity, options and protection: `46 FE FF`, `40 00`, `41 08`, `4A`, read 64
   bytes; reset to READY. Decode with section 4 and section 10.
7. Flash: for each chunk, `46 FE FF`, `40 lo`, `41 hi`, `44`, read N bytes,
   reset to READY. gashtaan reads 16 bytes at a time; sinodude reads 1 KB.
8. Read everything twice and compare. Check that `0x0000` holds a plausible
   reset vector.

If step 7 returns all `0xFF` while the protection record shows protected
groups, the code is read-protected (section 10). gashtaan's dumper reports
"The flash memory is blank or protected by security bits" when the first four
bytes read as zero by both methods [S6] **[CODE]**.

## 10. Code protection

### What the datasheet says

- Mass erase "will erase all programs, code options, the code protection bit",
  but not the EEPROM-like data area [S1] **[DS]**.
- For the sibling SH79F6488 the datasheet describes two protection modes:
  mode 0 allows or blocks any programmer's write and read operations (except
  mass erase); mode 1 allows or blocks MOVC reads from other sectors and SSP
  erase or write. The protection bits are set by the programmer in ICP mode;
  SSP cannot change them [S4] **[DS]**. The SH79F3283's own wording was not
  readable in the copies available here **[?]**.

### The protection record

sinodude models the 25-byte record at custom address `0x080A` for this part
(security level 5, chip type 2) [S5] **[CODE]**:

| Offset | Size | Contents |
|---|---|---|
| `0x00`-`0x0F` | 16 | Bitmap, 4 bits per protection group |
| `0x10` | 1 | `0x33` if any group is write-protected, else `0x00` |
| `0x11`-`0x16` | 6 | Customer password |

- A group is 2 sectors = 2 KB on this part, so 32 KB is 16 groups.
- In each 4-bit group field: read protection sets `0b0011`; write protection
  sets `0b1100`. The SinoLink driver describes the four bits as "lock, lock,
  MOVC inhibit, MOVC inhibit".
- An all-zero record means unprotected; after a mass erase sinodude writes
  zeros here.
- Protection can be added but not removed: the SinoLink driver refuses to
  clear a bit that is "already burnt" without a mass erase first.

### What a protected part looks like

- Reads of a read-protected area return all `0xFF` [S5] **[CODE]**.
- A locked part may answer the identity read with all `0x00` or `0xFF`
  [S5] **[CODE]**, and sinodude treats a JTAG ID of `0xFFFF` after a key
  attempt as "key rejected" [S5] **[CODE]**.
- Whether the protection record itself can be read on a locked part is not
  known **[?]**.

### Unlocking

- ICP `0x4B` followed by 8 bytes, which are the 6-byte customer password padded
  with two zero bytes [S5] **[CODE]**. sinodude then reads the custom block at
  `0x0806` and the JTAG ID to see whether the key worked.
- The password is set by whoever programmed the chip. Without it the only
  documented way to clear protection is a mass erase, which destroys the
  firmware [S1] **[DS]**, [S5] **[CODE]**.
- Because sinodude blanks the record (password included) to zeros after a mass
  erase, a factory that set read protection without choosing a password might
  have left the password as six zero bytes. This is a guess **[INF]**, and
  untested.
- Whether wrong keys are counted, or lock the part further, is not known **[?]**.

### What might defeat it

No public bypass of Sino Wealth 8051 read protection was found (web search
on 20 Dec 2026). An EEVblog thread about reading an SH79F1619 ended without a
read [S9]. Generic routes that are known to work on other microcontrollers,
such as voltage or clock glitching during the protection check, or decapping,
have not been reported for these parts **[INF]**.

## 11. Tools

| Tool | What it is | Status for this chip |
|---|---|---|
| Sino Wealth SinoLink (USB `258a:5063`, bootloader `258a:5007`) with ProWriter | Vendor dongle and software; 4-wire and single-wire; 3.3 V, 5 V or external supply | SH79F3283 listed by the vendor's part files [S5]; vendor tools page [S10]. An EEVblog poster said the debugger with ProWriter "would certainly work" [S9] |
| [carlossless/sinodude](https://github.com/carlossless/sinodude) | Open-source host tool (Rust) with two back ends: "sinodude-serial" (Arduino Nano firmware, 4-wire, 5 V only) and the genuine SinoLink | Has an SH79F3283 part entry; read, write, erase, protection and key unlock; not tested on this board [S5] |
| [gashtaan/sinowealth-8051-dumper](https://github.com/gashtaan/sinowealth-8051-dumper) | Arduino (ATmega328P) read-only dumper; ICP read with a JTAG fallback | Written for the SH68F881W; for this part set `CHIP_TYPE 2`, `CHIP_FLASH_SIZE 32768`, `CHIP_PRODUCT_BLOCK 1` and `CHIP_CUSTOM_BLOCK 2` in `config.h` (the shipped value is 3) [S6] |
| [gashtaan/sinowealth-8051-bl-updater](https://github.com/gashtaan/sinowealth-8051-bl-updater) | ICP read, write and sector erase for keyboard chips | Reference for the write sequence only [S7] |
| sinowealth-kb-tool | Uses the USB HID ISP bootloader of keyboard and mouse chips | Not applicable: this board has no USB, and this part's factory default option byte 3 (`0x8C`) has OP_ISP = 1, ISP disabled [S5], [S8] |

The two Arduino tools are 5 V. Arduino boards with a bootloader start too
slowly for the power-up timing; gashtaan recommends Optiboot, or a shorter
ATmega start-up delay [S6].

Licences: sinodude's LICENSE file is GPL-3.0 (its `Cargo.toml` says MIT
**[?]**); gashtaan's dumper and updater are GPL-3.0. Code ported from them
would be under GPL-3.0.

## 12. ESP32 port outline

Nothing here has been built **[INF]**. A schematic for one, with the wiring,
power switching and safety checks, is in [esp32-adapter.md](esp32-adapter.md).

### Hardware

- Four GPIOs for TCK, TMS, TDI (outputs) and TDO (input, internal pull-up),
  each through a 100-330 Ohm series resistor. Avoid the ESP32 strapping pins
  (GPIO0, 2, 5, 12, 15); GPIO 34-39 are input-only and suit TDO.
- One GPIO switching target VDD through a high-side P-MOSFET with a gate
  pull-up (as sinodude-serial does), or a load switch with controlled rise
  time to limit C102's inrush.
- A way to pull VDD down quickly when off: for example a small N-MOSFET with a
  100 Ohm resistor across VDD, driven when the supply is off, so each power
  cycle really resets the chip.
- Target at 3.3 V from a supply that can take the inrush without browning out
  the ESP32. If 3.3 V entry fails (for example because of LVR), run the
  target at 5 V and add level shifting.

### Firmware

- Bit-bang with direct GPIO register writes (`GPIO.out_w1ts` and
  `GPIO.out_w1tc`) and `esp_rom_delay_us()`, keeping the 2 us half-periods.
- Run the entry sequence (about 90-110 ms) on one core with interrupts off,
  feeding or pausing the task watchdog, and start it within about 5 ms of
  switching the supply on.
- The simplest route to a full tool: implement the same serial command set as
  the sinodude-serial firmware v3.0 (115200 baud; PING `0x01`, GET_VERSION
  `0x02`, CONNECT `0x03`, DISCONNECT `0x04`, GET_ID `0x05`, SET_CONFIG
  `0x06`, GET_CONFIG `0x07`, READ_FLASH `0x08`, READ_CUSTOM_REGION `0x0C`;
  replies `0x00` OK, `0x01` data, `0xFF` error) [S5]. The sinodude host tool
  can then drive the ESP32 with `--programmer sinodude-serial`.
- For a first, safe build, implement only the read commands and make the ICP
  layer refuse to send `0x42`, `0x4B`, `0x6E`, `0xA5` (as an ICP data byte),
  `0xAA`, `0xDA`, `0xE6`, `0x55`, `0x5E`, `0x2D` and `0xC3`. Answer the write,
  erase and key commands (`0x09`, `0x0A`, `0x0B`, `0x0D`, `0x0E`, `0x0F`) with
  an error.

### Bring-up order

1. Check power switching and discharge on the bench with a scope, without the
   board.
2. Connect the board (mains and BT1 disconnected). Run the entry sequence and
   the `0x69` link check.
3. Read the JTAG ID and the part number.
4. Read the 64-byte custom block and decode options and protection.
5. Read the flash twice and compare.

## 13. Risks

- **Mains.** The power board carries 110 V AC. Never connect a programmer with
  mains connected.
- **Backup cell.** BT1 keeps VDD live and stops a clean power cycle; disconnect
  it.
- **Erase destroys the firmware.** Mass erase clears code, code options and
  protection [S1]. The only documented way to remove protection without the
  password is a mass erase, so an "unlock" that erases leaves nothing to read.
  Sending the key itself (`0x4B`) does not erase according to sinodude [S5].
- **`0x5E` cannot be undone.** sinodude warns that erase mode 3 (`0x5E`) erases
  the product-identity record "which no write path can restore" [S5].
- **Same byte, other meaning.** `0x4B` is the key command for this part but a
  mass-erase opcode on chip type 7 parts [S5]. Only send commands for the part
  confirmed in step 3 of section 12.
- **Wrong part guess.** If the JTAG ID or part number does not match, stop:
  chip type, custom-block layout and addresses all depend on the part.
- **Write paths.** The vendor and sinodude write tools may write the custom
  block after an erase (blanking the protection record and restoring option
  defaults) [S5]. Use read commands only until a full image is saved.

## 14. Open questions

- Is U101 an SH79F3283? Read the JTAG ID and part number to settle it.
- Is the header wired straight to P1.0-P1.3? Check with a meter; the display
  board's underside can't be photographed.
- Does entry work at 3.3 V, or does the firmware's LVR setting need 5 V?
- Is the firmware read-protected, and was a password set?
- Can the protection record be read on a locked part?
- What are the fixed bytes `15 0A 09 06`, and the six JTAG bits `0 0 0 1 0 0`?
- Is the data EEPROM 1 KB (datasheet) or 2 KB (sinodude)?
- What do the SH79F3283 datasheet's own code-protection pages say? (The copies
  readable here cut off before them.)

## 15. Sources

All read on 20 Dec 2026.

- [S1] Sino Wealth, *SH79F3283 Enhanced 8051 microcontroller with 12bit ADC*,
  datasheet V2.0, original Jun. 2021, 144 pages, as hosted by ManualsLib:
  <https://www.manualslib.com/manual/2904573/Sino-Wealth-Sh79f3283.html>
  (features p. 1; ICP and mass erase pp. 24-26; SSP commands p. 28; code
  options p. 124). The official distributor copy is at
  <https://www.lcsc.com/datasheet/lcsc_datasheet_Sinowealth-SH79F3283P_C182002.pdf>.
- [S2] The same datasheet, table 4.1 (pin numbers by package), page 6, as
  hosted by alldatasheet:
  <https://www.alldatasheet.com/html-pdf/1440785/SINOWEALTH/SH79F3283/4241/6/SH79F3283.html>
- [S3] The same datasheet, pin description, page 9:
  <https://www.alldatasheet.com/html-pdf/1440785/SINOWEALTH/SH79F3283/6365/9/SH79F3283.html>
- [S4] Sino Wealth, *SH79F6488* datasheet V2.0 (Chinese), sections on code
  protection (p. 22) and ICP mode (p. 23):
  <https://file.elecfans.com/web1/M00/80/88/o4YBAFwq6rGAAy7FADKyXwHAmCQ553.pdf>
- [S5] carlossless, *sinodude*, commit `2419ec1` (30 Oct 2026):
  <https://github.com/carlossless/sinodude>. Files read: `firmware/src/main.rs`,
  `firmware/README.md`, `src/parts/sh79f3283.rs`, `src/parts/mod.rs`,
  `src/programmer/sinodude_serial.rs`, `src/programmer/sinolink.rs`,
  `docs/sinolink.md`.
- [S6] Michal Kovacik (gashtaan), *sinowealth-8051-dumper*, commit `922e9d4`
  (2 Mar 2023): <https://github.com/gashtaan/sinowealth-8051-dumper>. Files:
  `dumper/jtag.cpp`, `dumper/jtag.h`, `dumper/dumper.ino`, `dumper/config.h`,
  `README.md`.
- [S7] gashtaan, *sinowealth-8051-bl-updater*, commit `97869cf` (2 Jan 2024):
  <https://github.com/gashtaan/sinowealth-8051-bl-updater> (`updater/icp.cpp`).
- [S8] *sinowealth-kb-tool* crate page: <https://lib.rs/crates/sinowealth-kb-tool>
- [S9] EEVblog forum, "Read/Write flash from SH79F1619" (23 Mar 2024 to 9 Aug
  2025): <https://www.eevblog.com/forum/microcontrollers/readwrite-flash-from-sh79f1619/>
- [S10] Sino Wealth tools and documents (programmers category):
  <https://en.sinowealth.com/seach?type_id=62&a_v_type=1>
- Sibling part with the same debug pins and an SWE note: Sino Wealth
  *SH79F3281A* user manual, as hosted by manuals.online:
  <https://manuals.online/sino-wealth/microcontroller/sh79f3281a/user-manual/pnzg>
