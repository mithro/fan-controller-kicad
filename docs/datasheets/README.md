# Part datasheets

Datasheets for the identifiable parts on the two boards. Confidence follows the
same scale as the rest of the repo (see [../netlist.md](../netlist.md)): the
part marking was **Read** off a photo, or the part type is **Inferred**.

Only parts with a real manufacturer part number and a public datasheet are
here. Generic passives (resistors, capacitors, wire links, tabs, terminals),
the unmarked SOT-23 transistors and MiniMELF diodes, the buzzer, LED, segment
LCD, push-buttons and the Ni-MH backup cell have no specific datasheet and are
left out.

| File | Ref | Device | Confidence | Source |
|---|---|---|---|---|
| [`sh79f3283-sinowealth.pdf`](sh79f3283-sinowealth.pdf) | U101 | Sino Wealth SH79F3283 (8051 MCU with segment-LCD driver, LQFP-44) | Inferred — unmarked chip; best guess, see the [README](../../README.md#the-microcontroller) | [LCSC](https://datasheet.lcsc.com/datasheet/pdf/26cf5e8bcce345e4a5a802bbc5cd96f6.pdf) (the copy cited in the README; in Chinese) |
| [`srd-12vdc-sl-a-songle-relay.pdf`](srd-12vdc-sl-a-songle-relay.pdf) | K1 | Ningbo Songle SRD series relay (SRD-12VDC-SL-A: 12 V coil, SPST-NO, 10 A) | Read — "SRD-12VDC-SL-A" on the part | [Songle](https://www.songle.com) SRD-series datasheet |
| [`mb10f-diodes-bridge-rectifier.pdf`](mb10f-diodes-bridge-rectifier.pdf) | BD1 | Diodes Inc MB10F (0.8 A, 1000 V glass-passivated bridge rectifier, MBF SMD) | Read (marking low confidence) — "MB10F?" | [Diodes Incorporated](https://www.diodes.com), document DS39046 |
| [`78l05-ti-ua78l05.pdf`](78l05-ti-ua78l05.pdf) | U2 | 78L05 100 mA 5 V regulator, TO-92 (TI UA78L series; exact maker unknown) | Inferred — TO-92 package labelled "78L05?" | [Texas Instruments](https://www.ti.com/lit/ds/symlink/ua78l.pdf) |

## Translations

The SH79F3283 datasheet is only published in Chinese. An unofficial English
machine translation (Claude Fable 5.2, page by page from the PDF's text layer)
is provided as:

- [`sh79f3283-sinowealth-en.pdf`](sh79f3283-sinowealth-en.pdf) — the translation
  rendered to a paginated PDF, to sit alongside the original.
- [`sh79f3283-sinowealth-en.txt`](sh79f3283-sinowealth-en.txt) — the same text,
  the source the PDF is rendered from.

It follows the original line by line, so tables and formulas are in the PDF's
text-extraction order and source typos are carried over; it is an aid to reading
the original, not a replacement for it.

## Parts with no datasheet found

- **T1** — transformer "TDB-1-10 110V:12V 1W" by Cixi City Xiangshun Electric
  Appliances Factory. A custom magnetics part; no datasheet is published online.

The datasheets above are the manufacturers' documents for the identified or
most-likely part. Where a part is inferred or its marking was uncertain (U101,
U2, BD1), the datasheet is the best match rather than a confirmed fit — confirm
against the board before relying on it.
