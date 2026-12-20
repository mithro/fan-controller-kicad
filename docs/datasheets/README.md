# Datasheets

Datasheets for the parts in the controller. For the identifiable parts a copy
of the datasheet is committed in this folder; for parts without a confirmed
number no file is committed and the table links to the document instead. The committed files
are the manufacturers' own (copyrighted) documents, kept here for reference and
repair, not for resale or redistribution.

"Exact" means the document covers the part number read on the board.
"Nearest" means the closest public document for a part whose exact number has
none. "Representative" means a common maker's version of a generic part whose
marking was not read. The board-confidence tags (Read / Traced / Inferred) used
elsewhere in the repo are in [../netlist.md](../netlist.md).

Links checked on 20 Dec 2026.

## Controller

| Ref | Part | Maker | Match | In this folder | Source / alternates |
|---|---|---|---|---|---|
| U101 | SH79F3283 8051 MCU with LCD driver (identity inferred, chip unmarked) | Sino Wealth | Exact, if the guess is right | [`sh79f3283-sinowealth.pdf`](sh79f3283-sinowealth.pdf) (V2.0, Chinese); English translation [`.pdf`](sh79f3283-sinowealth-en.pdf) / [`.txt`](sh79f3283-sinowealth-en.txt) — see [Translation](#translation) | Committed copy from [LCSC](https://datasheet.lcsc.com/datasheet/pdf/26cf5e8bcce345e4a5a802bbc5cd96f6.pdf). Also [LCSC C182002](https://www.lcsc.com/datasheet/lcsc_datasheet_Sinowealth-SH79F3283P_C182002.pdf), [manualslib](https://www.manualslib.com/manual/2904573/Sino-Wealth-Sh79f3283.html). See [../sinowealth-debug-protocol.md](../sinowealth-debug-protocol.md) |
| U101 (family) | SH79F6488, same ICP and code-protection scheme, Chinese | Sino Wealth | Sibling part, for the ICP and protection chapters | — (linked) | <https://file.elecfans.com/web1/M00/80/88/o4YBAFwq6rGAAy7FADKyXwHAmCQ553.pdf> |
| K1 | SRD-12VDC-SL-A relay, SPST-NO, 12 V coil | Ningbo Songle Relay | Exact (series sheet) | [`srd-12vdc-sl-a-songle-relay.pdf`](srd-12vdc-sl-a-songle-relay.pdf) | Committed copy of the SRD series sheet as [hosted by a reseller](https://cdn.shopify.com/s/files/1/0695/1347/8453/files/SRDsongle.pdf). Also [LCSC C93716](https://www.lcsc.com/datasheet/lcsc_datasheet_Ningbo-Songle-Relay-SRD-12VDC-SL-A_C93716.pdf) |
| BD1 | MB10F bridge rectifier (marking not read) | Diodes Inc. (many makers make MB10F) | Representative | [`mb10f-diodes-bridge-rectifier.pdf`](mb10f-diodes-bridge-rectifier.pdf) (Diodes Inc., DS39046, Mar 2017) | Rectron REV:G (18 Dec 2021) via [Mouser](https://www.mouser.com/datasheet/2/345/mb1f_mb10f-1395947.pdf) is an alternate maker's version |
| U2 | 78L05 regulator, TO-92 (marking hidden) | TI (UA78L series) | Representative | [`78l05-ti-ua78l05.pdf`](78l05-ti-ua78l05.pdf) (TI UA78L) | Committed copy from [TI](https://www.ti.com/lit/ds/symlink/ua78l.pdf). onsemi's equivalent [MC78L00A](https://www.onsemi.com/pdf/datasheet/mc78l00a-d.pdf) is an alternate |
| Q3, Q4, Q101 | NPN, SOT-23 (markings not read) | unidentified | Example only: MMBT3904 | — (linked) | Maker: <https://www.onsemi.com/pdf/datasheet/mmbt3904lt1-d.pdf>. S8050 is the other common choice; neither is confirmed |
| BT1 | Ni-MH 3.6 V 40 mAh pack (no part number) | unidentified | Example only: VARTA 3/V40H | — (linked) | Example listing: <https://au.element14.com/varta/3-v40h-km-slf/battery-nimh-pcb-mount-3-6v/dp/854610> |

K1: the relay number follows Songle's SRD scheme (S sealed, L 0.36 W coil, A
SPST-NO; 400 Ohm, 30 mA at 12 V DC per the series sheet). Sanyou names its
SRD relays differently (for example SRD-S-112D). The KiCad symbol name
`SANYOU_SRD_Form_A` is only a pin-compatible symbol.

No datasheet found:

- **T1**, transformer marked TDB-1-10, 110 V to 12 V, 1 W (Cixi City Xiangshun
  Electric Appliances Factory): no maker datasheet found; a custom part.
- **BZ1** buzzer, **DS101** 15-pin segment LCD (custom glass), **D4**, **D5**
  SMD diodes, **D101** LED and the **NTC probe** on P3: no part numbers read.

## Fan

No datasheet was found for the fan this controller drives, the Jinyuda
(Kingsky) FD1238A1HS (110-120 V AC, 120 × 120 × 38 mm); see
[../fans.md](../fans.md).

Notes:

- Rectron also has REV:F (18 Mar 2019) of the MB10F sheet on Mouser:
  <https://www.mouser.com/datasheet/2/345/mb1f-mb10f-1395947.pdf>.

## Translation

The SH79F3283 datasheet is only published in Chinese. An unofficial English
machine translation (Claude Fable 5.2) is provided as:

- [`sh79f3283-sinowealth-en.pdf`](sh79f3283-sinowealth-en.pdf) — the original PDF
  with its Chinese text replaced **in place** by the English translation, so the
  pages, figures, tables and layout match the original. Each line is translated
  on its own and shrunk to fit, so line sizes vary and wrapped sentences read as
  separate fragments. Text baked into bitmap figures stays in Chinese.
- [`sh79f3283-sinowealth-en.txt`](sh79f3283-sinowealth-en.txt) — the plain text
  extracted from that PDF, for searching.

It is an aid to reading the original, not a replacement for it; datasheet typos
and the odd fragment are carried over.
