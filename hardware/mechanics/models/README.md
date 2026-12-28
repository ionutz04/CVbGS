# Models

The STEP files in `step/` open in any CAD program. The `.sc` files are the editable SolidCraft originals. After a change, export the STEP file again.

| STEP file | Part | Original | Quantity |
|---|---|---|---|
| `mechanism_assembly.step` | whole mechanism with motors and screws | `Mecanism/mecanism_ansamblu.sc` | |
| `hub.step` | hub, stands on the separators | `Mecanism/butuc.sc` | 1 |
| `guide_ring.step` | guide ring | `Mecanism/inel.sc` | 1 |
| `turning_disc.step` | turning disc | `Mecanism/disc.sc` | 1 |
| `fork.step` | fork, holds the tilt motor | `Mecanism/furca.sc` | 1 |
| `cradle.step` | cradle under the plate | `Mecanism/leagan.sc` | 1 |
| `plate.step` | plate, open at both ends | `Mecanism/farfurie.sc` | 1 |
| `hinge_bushing.step` | hinge bushing | `Mecanism/bucsa.sc` | 1 |
| `mg995.step` | MG995 servo motor, outer shape only | `Mecanism/mg995.sc` | 2, bought |
| `separators_assembly.step` | both separators | `Separatoare/separatoare_ansamblu.sc` | |
| `separator_long.step` | long separator | `Separatoare/perete_lung.sc` | 1 |
| `separator_short.step` | short separator | `Separatoare/perete_scurt.sc` | 1 |

## The MG995 in the model

| Size | Value | From |
|---|---|---|
| body | 40.7 x 19.7 mm, 38 mm high | [datasheet](https://www.electronicoscaldas.com/datasheet/MG995_Tower-Pro.pdf) |
| length over the ears | 54 mm | datasheet |
| base to the lower side of the ears | 28 mm | datasheet |
| base to the end of the shaft | 42.9 mm | datasheet |
| base to the top of the horn | 47.2 mm | datasheet, for its plastic horn |
| cable | leaves on the side of the shaft | drawing in the datasheet |
| holes in the ears | 49.5 x 10 mm | **not in the datasheet**, usual for this size |
| shaft to the middle of the body | 10 mm | **not in the datasheet**, read from its drawing |
| teeth of the shaft | 25 | **not in the datasheet**, usual for this motor |

For it, the hub has a second cable channel, the seat of the horn in the turning disc is 1.2 mm lower, and the fork has a groove for the cable.
