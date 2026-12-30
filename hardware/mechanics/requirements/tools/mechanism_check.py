#!/usr/bin/env python3
"""Torque and time of the turning and tilting plate, on paper. Writes the result into README.md.
A motor has less torque the faster it turns, so both are compared at every moment of the movement."""
import math
import pathlib
import re

G = 9.81
# from the CAD model (mechanics/models/Mecanism), in metres. The tilt axis crosses the turning axis
FLOOR = 0.034               # height of the plate above the tilt axis, in the middle
HALF_PLATE = 0.090          # middle to open end
FLOOR_SLOPE = math.radians(6)   # both halves of the plate fall towards the middle
# MG995 at 6 V. Shop page: 10 kg cm; 60 degrees in 0.20 s at 4.8 V and in 0.16 s at 6.6 V, between them a straight line. Not measured
STALL = 10 * G / 100        # N m, when the motor stands still
FREE_SPEED = math.radians(60) / (0.20 - (6.0 - 4.8) / (6.6 - 4.8) * 0.04)   # rad/s, without load
# assumptions, to be replaced by measured values
PLATE_MASS, PLATE_INERTIA = 0.19, 0.0006    # kg, kg m2 around the tilt axis
TURNING_INERTIA = 0.002     # kg m2, plate, fork and motor around the turning axis
FRICTION, FALL = 0.4, 0.44  # -, m from the open end to the bottom of the bucket
SLIDE = 2 * HALF_PLATE      # worst case: from one end to the other
# the movement: speed goes up evenly, stays, goes down evenly
TILT, T_TILT = math.radians(50), 0.55       # s
TURN, T_TURN = math.radians(90), 0.60       # s, from one pair of compartments to the other
FIRMWARE_TILT = math.radians(80)     # what the firmware uses now (170 and 10, level at 90), in the same time
RAMP = 1 / 3                # part of the time for speeding up, and the same for braking
T_SETTLE = 0.1              # s
LIMIT, RESERVE = 2.0, 1.5   # s (M-3), - (M-4)
# name, kg, distance of its centre from the middle (m), height of its centre above the plate (m), length (m)
OBJECTS = [("full 0.5 L bottle, lies along the plate", 0.55, 0.0, 0.035, 0.23),
           ("full 0.33 L can at an open end", 0.35, 0.057, 0.033, 0.115),
           ("compact object of 0.55 kg at an open end", 0.55, 0.055, 0.035, 0.07),
           ("2 kg at an open end (final product)", 2.0, 0.055, 0.035, 0.07)]


def movement(angle, time, steps=600):
    """Angle, speed and acceleration at each moment."""
    top, up = angle / (time * (1 - RAMP)), RAMP * time
    acc = top / up
    for i in range(steps + 1):
        t = time * i / steps
        if t < up:
            yield acc * t * t / 2, acc * t, acc
        elif t <= time - up:
            yield top * (t - up / 2), top, 0.0
        else:
            left = time - t
            yield angle - acc * left * left / 2, acc * left, -acc


def available(speed, torque):
    """Driving: less torque with more speed. Braking: counted as the torque at standstill."""
    return STALL * (1 - speed / FREE_SPEED) if torque > 0 else STALL


def worst(load, inertia, angle, time):
    """The moment with the smallest reserve. load(a): torque of the weight against the movement. The movement starts and ends with a hold."""
    points = [(0.0, 0.0, 0.0), *movement(angle, time), (angle, 0.0, 0.0)]
    result = []
    for a, speed, acc in points:
        need = load(a) + inertia * acc
        have = available(speed, need)
        result.append((have / max(abs(need), 1e-9), abs(need), have, speed))
    return min(result)


def check(mass, x, up, length):
    h, own = FLOOR + up, mass * length ** 2 / 12
    inertia = mass * (x * x + h * h) + own + PLATE_INERTIA
    # the object lies at the end that goes up, or at the end that goes down; it does not slide yet
    tilt = min(worst(lambda a: G * mass * (s * x * math.cos(a) - h * math.sin(a)) - G * PLATE_MASS * FLOOR * math.sin(a), inertia, TILT, T_TILT) for s in (1, -1))
    turn = worst(lambda a: 0.0, mass * x * x + own + TURNING_INERTIA, TURN, T_TURN)
    return tilt, turn


def cell(w):
    return f"{w[1]:.2f} of {w[2]:.2f} N m at {math.degrees(w[3]):.0f} °/s | {w[0]:.1f}{'' if w[0] >= RESERVE else ' **(too little)**'}"


def main():
    global TILT
    slope = TILT - FLOOR_SLOPE      # of the half of the plate that the object leaves over
    slide = math.sqrt(2 * SLIDE / (G * (math.sin(slope) - FRICTION * math.cos(slope))))
    fall = math.sqrt(2 * FALL / G)
    total = T_TURN + T_SETTLE + T_TILT + slide + fall
    top = lambda angle, time: math.degrees(angle / (time * (1 - RAMP)))      # noqa: E731
    rows = [f"The table shows the worst moment of each movement: torque needed, torque that the motor has at that speed, and the reserve. It should be at least {RESERVE} (M-4).", "",
            "| Object | Tilt | Reserve | Turn | Reserve |", "|---|---|---|---|---|"]
    for name, *o in OBJECTS:
        tilt, turn = check(*o)
        rows.append(f"| {name} | {cell(tilt)} | {cell(turn)} |")
    rows += ["", "| Step | Time | Top speed |", "|---|---|---|", f"| turn by {math.degrees(TURN):.0f} degrees | {T_TURN:.2f} s | {top(TURN, T_TURN):.0f} °/s |", f"| come to rest | {T_SETTLE:.2f} s | |",
             f"| tilt by {math.degrees(TILT):.0f} degrees | {T_TILT:.2f} s | {top(TILT, T_TILT):.0f} °/s |", f"| object slides off the plate | {slide:.2f} s | |",
             f"| object falls to the bottom | {fall:.2f} s | |", f"| **total** (limit {LIMIT} s) | **{total:.2f} s** | |"]
    design, TILT = TILT, FIRMWARE_TILT
    least = {name: check(*o)[0][0] for name, *o in OBJECTS[:3]}
    TILT = design
    rows += ["", f"The firmware tilts by {math.degrees(FIRMWARE_TILT):.0f} degrees in the same time: top speed {top(FIRMWARE_TILT, T_TILT):.0f} °/s, reserve "
             + ", ".join(f"{r:.1f} ({name})" for name, r in least.items()) + "."]
    print("\n".join(rows))
    page = pathlib.Path(__file__).resolve().parent.parent / "README.md"
    new, n = re.subn(r"(<!-- generated by tools/mechanism_check.py -->\n).*?(<!-- end calculation -->)", lambda k: k[1] + "\n".join(rows) + "\n\n" + k[2], page.read_text(), flags=re.S)
    assert n == 1 and total <= LIMIT
    page.write_text(new)


if __name__ == "__main__":
    main()
