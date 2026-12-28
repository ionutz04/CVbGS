# Test of one MG995 with a full bottle

**Not done yet.** Do it before buying the second motor and the other parts. It checks M-3 and M-4 of the [requirements](requirements/README.md).

## What you need

- one MG995 with a round metal horn, and its screws (see the [parts list](BOM.md))
- the printed fork, cradle, plate and hinge bushing (`models/step`). Compare the motor with the model before printing
- a supply of 6 V that can give at least 3 A, and any controller that sends servo pulses
- a full 0.5 L bottle, a full 0.33 L can, a phone with slow motion video, a kitchen or luggage scale

Clamp the fork to a table. Keep fingers away from the plate.

## 1. Torque at standstill

Fix a lever to the horn and pull at 100 mm from the axis with the scale, for at most 2 seconds. Write down the largest value before the motor gives way.
**Pass: at least 0.9 kg** (0.59 N m needed, times 1.5). The calculation uses 1.0 kg.

## 2. Speed without load

Film a move of 120 degrees. The calculation uses 346 °/s at 6 V.

## 3. Movement with load

Send the angle in small steps, for example every 20 ms: 50 degrees in 0.55 s, a third of the time speeding up, a third at 136 °/s, a third braking.
Do each row 20 times, 10 to each side. For the holding test, tape the object to the plate and stay at 50 degrees for 5 s.

| Object | Pass | Result |
|---|---|---|
| full bottle, lies along the plate | reaches 50 ± 5 degrees in at most 0.6 s, 20 of 20 | |
| full can at the end that goes up | the same | |
| full bottle, taped, held at 50 degrees | does not sink by more than 5 degrees | |

Also write down: the lowest voltage during the movement (it should stay above 5.5 V), and if the motor gets too hot to touch.

## If it fails

First make the tilt slower: up to 0.70 s still fits into the 2.0 s. If that is not enough, use a stronger motor of the same size.

## Afterwards

Put the measured torque and speed into `requirements/tools/mechanism_check.py` and run it again.
