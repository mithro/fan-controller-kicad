# Datasheets

Datasheets for the parts in the controller and for the fans photographed with
it. None of the documents below grants a licence to redistribute it (the
onsemi sheets say they are "subject to all applicable copyright laws and
[are] not for resale"; the rest carry no licence), so this repository links to
them instead of copying them.

"Exact" means the document covers the part number read on the board or fan.
"Nearest" means the closest public document for a part whose exact number has
none. "Representative" means a common maker's version of a generic part whose
marking was not read.

Links checked on 20 Dec 2026.

## Controller

| Ref | Part | Maker | Match | Revision / date | Source |
|---|---|---|---|---|---|
| U101 | SH79F3283 8051 MCU with LCD driver (identity inferred, chip unmarked) | Sino Wealth | Exact, if the guess is right | V2.0, original Jun. 2021 | Distributor copy (LCSC): <https://www.lcsc.com/datasheet/lcsc_datasheet_Sinowealth-SH79F3283P_C182002.pdf>; readable online at <https://www.manualslib.com/manual/2904573/Sino-Wealth-Sh79f3283.html>. See [../sinowealth-debug-protocol.md](../sinowealth-debug-protocol.md) |
| U101 (family) | SH79F6488, same ICP and code-protection scheme, Chinese | Sino Wealth | Sibling part, for the ICP and protection chapters | V2.0 | <https://file.elecfans.com/web1/M00/80/88/o4YBAFwq6rGAAy7FADKyXwHAmCQ553.pdf> |
| K1 | SRD-12VDC-SL-A relay, SPST-NO, 12 V coil | Ningbo Songle Relay | Exact (series sheet) | none shown | Distributor copy (LCSC): <https://www.lcsc.com/datasheet/lcsc_datasheet_Ningbo-Songle-Relay-SRD-12VDC-SL-A_C93716.pdf>; series sheet as hosted by a reseller: <https://cdn.shopify.com/s/files/1/0695/1347/8453/files/SRDsongle.pdf> |
| BD1 | MB10F bridge rectifier (marking not read) | Rectron | Representative | REV:G, 18 Dec 2021 | Distributor copy (Mouser): <https://www.mouser.com/datasheet/2/345/mb1f_mb10f-1395947.pdf> |
| U2 | 78L05 regulator, TO-92 (marking hidden) | onsemi (MC78L00A series) | Representative | Rev. 21, Jul 2025 | Maker: <https://www.onsemi.com/pdf/datasheet/mc78l00a-d.pdf> |
| Q3, Q4, Q101 | NPN, SOT-23 (markings not read) | unidentified | Example only: MMBT3904 | Rev. 15, Sep 2026 | Maker: <https://www.onsemi.com/pdf/datasheet/mmbt3904lt1-d.pdf>. S8050 is the other common choice; neither is confirmed |
| BT1 | Ni-MH 3.6 V 40 mAh pack (no part number) | unidentified | Example only: VARTA 3/V40H | none | Example listing: <https://au.element14.com/varta/3-v40h-km-slf/battery-nimh-pcb-mount-3-6v/dp/854610> |

K1: the relay number follows Songle's SRD scheme (S sealed, L 0.36 W coil, A
SPST-NO; 400 Ohm, 30 mA at 12 V DC per the series sheet). Sanyou names its
SRD relays differently (for example SRD-S-112D). The KiCad symbol name
`SANYOU_SRD_Form_A` is only a pin-compatible symbol.

No datasheet found:

- **T1**, transformer marked TDB-1-10, 110 V to 12 V, 1 W: no maker found.
- **BZ1** buzzer, **DS101** 15-pin segment LCD (custom glass), **D4**, **D5**
  SMD diodes, **D101** LED and the **NTC probe** on P3: no part numbers read.

## Fans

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
