# Fans driven by this controller

The controller switches 110 V AC to its fan terminal P4 through relay K1
(traced on the power board, photo 9). It has no low-voltage fan output, so
only a fan rated for 110-120 V AC can run from it.

The album that photographs this unit also shows several 12 V DC fans. They
can't run from P4, so they are not part of this project and are left out of
this repo. The one AC fan in the album is the Jinyuda FD1238A1HS below.

## How the fans are wired

Four fans are wired to the controller, all in parallel on the one fan output,
P4 (Tim, 21 Dec 2026). P4 has a single pair of wires (brown and blue, photos
9 and 10), so the four fans are joined off the board.

Only one fan was photographed. That the other three are also Jinyuda
FD1238A1HS is inferred from it and from P4's 110 V AC output; the photos
don't show their labels.

Load on the controller, assuming all four match the photographed one:

| | Figure | Source |
|---|---|---|
| One fan | 0.197 A at 50 Hz, 0.187 A at 60 Hz | Fan label (photo 51) |
| Four fans | about 0.79 A at 50 Hz, 0.75 A at 60 Hz (about 90 W at 115 V) | 4 × the label figure |
| Relay K1 contact | 10 A at 125 V AC | Relay label, SRD-12VDC-SL-A (photos 31, 32) |
| P4 copper | wide copper areas on the solder side, not measured | Traced on photo 9 |

So the fans use under a tenth of the relay's rating, and the copper feeding P4
is wide areas rather than thin tracks. Starting current of a fan motor is
higher than its running current for a moment, but four small fans stay well
inside 10 A. The screw terminal's own rating isn't marked.

## Jinyuda (Kingsky) FD1238A1HS

<img src="fans/jinyuda-fd1238a1hs.jpg" width="300" alt="Jinyuda FD1238A1HS 120 mm AC fan with its label">

| | |
|---|---|
| **Model (label)** | FD1238A1HS |
| **Maker** | Kingsky Electric (Deqing) Co., Ltd., brand Jinyuda |
| **Size** | 120 × 120 × 38 mm |
| **Supply** | 110-120 V AC, 50/60 Hz |
| **Current (label)** | 0.197 A at 50 Hz, 0.187 A at 60 Hz |
| **Protection** | "Impedance protected" (label) |
| **Wires and connector** | not seen in the photos |
| **Speed, airflow, noise, pressure** | not published; none found from the maker or resellers |
| **Markings** | CE; sticker on the side reads CHECK KA2021B2; airflow and rotation arrows on the frame |
| **Photos** | 50-53 |

The first letter of the model reads like E or F in the photos; resellers list
it as FD1238A1HS. No datasheet was found (see
[datasheets/README.md](datasheets/README.md)).
