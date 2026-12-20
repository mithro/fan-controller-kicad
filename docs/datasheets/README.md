# Datasheets

Datasheets for the parts in the controller and for the fans photographed with
it. For the identifiable controller parts a copy of the datasheet is committed
in this folder; for parts without a confirmed number, and for the fans, no file
is committed and the table links to the document instead. The committed files
are the manufacturers' own (copyrighted) documents, kept here for reference and
repair, not for resale or redistribution.

"Exact" means the document covers the part number read on the board or fan.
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

## Fans

No fan datasheet file is committed; the table links to each document.

| Fan | Maker | Match | Revision / date | Source |
|---|---|---|---|---|
| EF40201BX-Q110-S99 (x4), 40 x 40 x 20 mm, 12 V | Sunon (Sunonwealth) | Nearest: EF40201BX-1000U-A99 (same frame, motor and speed code; the -Q110-S99 suffix is a customer code with no public sheet) | D04159270G-00, Rev 0, 27 Oct 2020 | Maker (Sunon USA): <https://www.sunonusa.com/wp-content/uploads/2026/05/EF40201BX-1000U-A99-D04159270G-00-0.pdf> |
| FFB0412SHN (-CX25), 40 x 40 x 28 mm, 12 V | Delta Electronics | Exact base model; -CX25 is a customer suffix | none shown | Maker: <https://www.delta-fan.com/Download/Spec/FFB0412SHN-F00.pdf> |
| FD122510LL-N, 25 x 25 x 10 mm, 12 V | Y.S. Tech (Yen Sun) | Nearest: NYW02510012BL-6, a current 25 x 25 x 10 mm 12 V part | RS080216, Ed. 2, 11 Apr 2008 (preliminary) | Distributor copy (DigiKey): <https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5337/NYW02510012BL-6.pdf> |
| KF1225S1LSBR, 120 x 120 x 25 mm, 12 V 0.14 A | Jamicon | Nearest: JF1225 series, row JF1225-1L | undated, page 2-30 | Distributor copy (Promelec): <https://www.promelec.ru/fs/sources/41/91/a7/91/a541871133c9fb54777bb9d5.pdf>; Jamicon catalogue (Rutronik): <https://www.rutronik.com/fileadmin/Rutronik/Downloads/printmedia/products/03_electromechanical/fans_final_jamicon_en.pdf> |
| FD1238A1HS, AC 110-120 V, 120 x 120 x 38 mm | Jinyuda / Kingsky | none found | | |
| A12025-12CB-3BN-F1 (OEM DF1202512SELN), 12 V | Cooler Master | none found | | |

Notes:

- DigiKey lists the Sunon EF40201BX-1000U-A99 at 0.650 A; Sunon's own sheet
  gives 0.065 A rated (0.085 A max). Sunon's figure is the one to use.
- Rectron also has REV:F (18 Mar 2019) of the MB10F sheet on Mouser:
  <https://www.mouser.com/datasheet/2/345/mb1f-mb10f-1395947.pdf>.

## Translation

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
