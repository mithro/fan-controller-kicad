# Fans

The album of this unit also shows six types of fan, photographed on 20 Dec 2026
(photos 1-5 and 50-58). None of the photos show where each fan sits in the
cabinet, so their positions are not recorded here.

Only one type, the Jinyuda FD1238A1HS, runs from 110-120 VAC. The controller's
fan output P4 is switched 110 VAC, so that is the only type here that the
controller could drive directly (inferred; the wiring between them was not
photographed). The others are 12 V DC fans.

Ratings come from the fan labels. Performance figures come from the maker's
datasheet for the exact model where one exists; otherwise from the closest
model the maker publishes, or from a reseller, as the **Specs from** row says.
Blank cells mean nothing was found. Links to the fan datasheets are in
[datasheets/README.md](datasheets/README.md).

## Summary

| | Sunon | Y.S. Tech | Delta | Jinyuda (Kingsky) | Cooler Master | Jamicon |
|---|---|---|---|---|---|---|
| **Model (label)** | EF40201BX-Q110-S99 | FD122510LL-N | FFB0412SHN-CX25 | FD1238A1HS | A12025-12CB-3BN-F1 | KF1225S1LSBR |
| **How many** | 4 | 1 | 1 | 1 | 1 | 1 |
| **Size (mm)** | 40 × 40 × 20 | 25 × 25 × 10 | 40 × 40 × 28 | 120 × 120 × 38 | 120 × 120 × 25 | 120 × 120 × 25 |
| **Supply** | 12 V DC | 12 V DC | 12 V DC | 110-120 V AC, 50/60 Hz | 12 V DC | 12 V DC |
| **Current (label)** | 1.66 W (about 0.14 A) | 0.06 A | 0.60 A | 0.197 A (50 Hz) / 0.187 A (60 Hz) | 0.16 A | 0.14 A |
| **Wires** | 4: black, red, yellow, blue | 3: red, black, yellow | red, blue and more inside a black sheath | not seen | 3: red (+), black (-), yellow (tach) | black (count not seen) |
| **Connector** | white 4-pin | white 3-pin | not seen | not seen | not seen | not seen |
| **Bearing** | ball | sleeve | ball | not stated | sleeve | sleeve (label) |
| **Speed (RPM)** | 8,200 | 7,000 | 13,000 | | 1,200 | 1,800 |
| **Airflow (CFM)** | 10.8 | 2.0 | 24.0 | | 45.0 | 59.6 |
| **Noise (dBA)** | 28.5 | 18.0 | 54.5 | | | 32.4 |
| **Pressure (inH2O)** | 0.320 | 0.150 | 1.075 | | | 0.111 |
| **PWM input** | likely (4-wire) | no | unknown | no | no | no |
| **Tach output** | likely | likely | likely | no | yes (yellow FG) | unknown |
| **Specs from** | Sunon EF40201BX-1000U-F99, the closest standard model (the -S99 suffix is a custom variant) | Y.S. Tech FD122510LB-N, a sibling model | Delta FFB0412SHN-F00, the base model | none published | reseller listings only | Jamicon JF1225-1L, a sibling series |
| **Photos** | 1, 2 | 3 | 4, 5 | 50-53 | 54-56 | 57, 58 |

## Each fan

### Sunon EF40201BX-Q110-S99 (four fitted)

<img src="fans/sunon-ef40201bx-q110-s99.jpg" width="300" alt="Four Sunon EF40201BX-Q110-S99 fans with their labels">

40 mm, 12 V DC, 1.66 W, four wires to a white 4-pin connector. The label also
reads F85269, EP and CLX. "-S99" marks a customer-specific variant, so its
exact performance is not published; the figures above are for the standard
EF40201BX-1000U-F99.

### Y.S. Tech FD122510LL-N

<img src="fans/ystech-fd122510ll-n.jpg" width="300" alt="Y.S. Tech FD122510LL-N fan with its label">

25 mm, 12 V DC, 0.06 A, three wires (red, black, yellow) to a white 3-pin
connector. Made in Taiwan. Figures are for the sibling FD122510LB-N.

### Delta FFB0412SHN-CX25

<img src="fans/delta-ffb0412shn-cx25.jpg" width="300" alt="Delta FFB0412SHN fan with its label">

40 × 40 × 28 mm, 12 V DC, 0.60 A: the most powerful of the small fans. The
label reads FFB0412SHN with the suffix -CX25 and date code 8605G 32R. The
leads run in a black sheath. Figures are for the base FFB0412SHN-F00.

### Jinyuda (Kingsky) FD1238A1HS

<img src="fans/jinyuda-fd1238a1hs.jpg" width="300" alt="Jinyuda FD1238A1HS 120 mm AC fan with its label">

120 × 120 × 38 mm AC fan, 110-120 V, 50/60 Hz, 0.197/0.187 A, "impedance
protected", made by Kingsky Electric (Deqing). The first letter of the model
reads like E or F in the photos; resellers list it as FD1238A1HS. A sticker on
the side reads CHECK KA2021B2, and the frame has airflow and rotation arrows
(photos 52, 53). No speed, airflow or noise figures were found anywhere.

### Cooler Master A12025-12CB-3BN-F1

<img src="fans/coolermaster-a12025-12cb-3bn-f1.jpg" width="300" alt="Cooler Master A12025-12CB-3BN-F1 fan label">

120 × 120 × 25 mm, 12 V DC, 0.16 A, with a clear frame and blades. The label
gives the wiring (+ red, - black, FG yellow) and the OEM model DF1202512SELN CF.
Its 1,200 RPM and 45 CFM come from reseller listings; Cooler Master publishes
no datasheet for it.

### Jamicon KF1225S1LSBR

<img src="fans/jamicon-kf1225s1lsbr.jpg" width="300" alt="Jamicon KF1225S1LSBR fan label">

120 × 120 × 25 mm, 12 V DC, 0.14 A, sleeve bearing, made by Kaimei Electronic.
Figures are for the JF1225-1L in Jamicon's JF1225 datasheet; another reseller
lists 1,500 RPM and 54 CFM, so treat them as approximate.
