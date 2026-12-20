# Related work

A web search on 20 Dec 2026 found no public teardown, schematic or firmware
dump of this controller. This page lists what was searched and the nearest
related material.

## The controller itself

- **Board and maker:** no page found mentions "LF5390B", "LF5390" or "Laifa"
  (the maker's name on the silkscreen), in English or in Chinese.
- **Sysracks:** the controller is assumed to be the factory fan controller of
  a Sysracks server cabinet (see the [README](../README.md#where-it-comes-from)).
  The [SRF 42.6.8 product page](https://sysracks.com/product/42u32-depth-it-telecom-cabinet-srf-42-6-8/)
  says only that the cabinet has "4 fans in the roof" and a "Preinstalled Air
  Controller- you just need to set a temperature". No manual for the
  controller was found. Sysracks also sells separate thermostat panels (TCP-4,
  TCP-2), and no specifications for them were found either.
- **Similar units:** other 110 V rack-mount temperature controllers exist, such
  as the Raising Electronics SA4902-0001 and the TOTEN SA.0039.112, but none was
  clearly this board.

## The microcontroller family

The microcontroller is probably a Sino Wealth SH79F3283 (see the README). Work
on related Sino Wealth 8051 parts:

- [gashtaan/sinowealth-8051-dumper](https://github.com/gashtaan/sinowealth-8051-dumper):
  an open-source firmware dumper that runs on an ATmega328P (for example an
  Arduino) wired to the chip's JTAG pins. Its README reports success only on an
  SH68F881W and calls it a proof of concept. It says nothing about read
  protection.
- [EEVblog forum: "Read/write flash from SH79F1619"](https://www.eevblog.com/forum/microcontrollers/readwrite-flash-from-sh79f1619/):
  someone trying to copy the firmware of a sister chip. Replies point to the
  dumper above and to Sino Wealth's own debugger with its ProWriter software,
  and suggest the chip's code protection was probably set. The poster gave up.
