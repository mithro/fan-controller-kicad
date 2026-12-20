# Fan driven by this controller

The controller switches 110 V AC to its fan terminal P4 through relay K1
(traced on the power board, photo 9). It has no low-voltage fan output, so
only a fan rated for 110-120 V AC can run from it.

The album that photographs this unit also shows several 12 V DC fans. They
can't run from P4, so they are not part of this project and are left out of
this repo. The one AC fan in the album is the Jinyuda FD1238A1HS below.

What the photos don't show:

- **The wiring:** no photo shows the fan cable on P4, so "attached" rests on
  the voltage rating, not on a photographed connection.
- **How many:** the album shows one Jinyuda fan. Sysracks lists "4 fans in
  the roof" for the SRF 42.6.8 cabinet this controller is assumed to come
  from, so P4 may feed more than one. Four of these fans draw about 0.8 A,
  well inside the 10 A relay.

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
