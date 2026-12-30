#!/usr/bin/env python3
"""How hot each power part gets, worked out from datasheet numbers. No tools needed.

    python3 heat.py

Watts come from simple loss formulas, degrees from the maker's thermal resistance on a small copper area.
The air inside the closed box is taken as 45 C: a 30 C room plus 15 C. This is an estimate, good to
about 30 %. Measure the real board with a thermometer before trusting it.
"""
AIR = 45


def buck(vin, vout, amps, rl=0.06):
    """AP63200: 125 and 68 mOhm switches (40 % more when hot), 500 kHz, about 20 ns of switching. Watts in the chip."""
    d = min(vout / vin, 1)
    return amps ** 2 * 1.4 * (0.125 * d + 0.068 * (1 - d)) + 0.5 * vin * amps * 20e-9 * 500e3 + 0.05


ALL = 0.5 + 0.35 + 0.5                        # siren, speaker, strobe at 10.6 V
W5, W10 = 5.24 * 0.5 / 0.88, 10.6 * ALL / 0.92
WALL = (W5 + W10) / 19.1                      # amps through D102
BATT = (W5 + W10) / 11.8                      # amps through D206 and the battery transistors
CHG = 0.48

PARTS = [  # part, when, watts, C per watt, highest allowed C, note
    ("U121 10.6 V converter", "siren, speaker and strobe", buck(19.1, 10.6, ALL), 89, 125),
    ("U121 10.6 V converter", "same, on battery", buck(11.8, 10.6, ALL), 89, 125),
    ("U111 5 V converter", "ESP32 0.5 A + expansion 0.5 A", buck(19.1, 5.24, 1.0), 89, 125),
    ("D103 5 V diode", "same", 0.42 * 1.0, 80, 125),
    ("D102 wall diode", "siren, speaker and strobe", 0.42 * WALL, 80, 125),
    ("D206 battery diode", "same, on battery", 0.45 * BATT, 80, 125),
    ("Q205, Q207 battery switches", "same, on battery, each", BATT ** 2 * 0.022, 50, 175),
    ("Q401, Q403 siren and strobe", "on, each", 0.5 ** 2 * 0.065, 125, 150),
    ("Q203 charger switch", "charging", CHG ** 2 * 0.065 * 0.7 + 0.5 * 19 * CHG * 40e-9 * 300e3 + 0.02, 125, 150),
    ("D203 charger diode", "charging a flat battery", 0.4 * CHG * 0.45, 80, 125),
    ("D201 charger input diode", "charging", 0.38 * CHG * 0.75, 80, 125),
    ("R205 to R208, 1206", "charging, each", (CHG / 4) ** 2 * 1.0, 250, 155),
    ("R212, R225 load test", "stuck on, each", 14.8 ** 2 / 100, 30, 200),
    ("U401 amplifier", "3.3 W into 16 ohm", 3.3 * 0.12 + 0.25, 45, 150),
    ("F301 expansion fuse", "0.5 A", 0.5 ** 2 * 0.3, 90, 85),
]


def main():
    bad = 0
    print(f"Air in the box: {AIR} C. Current from the battery with everything on: {BATT:.2f} A, from the adapter {WALL + 0.38:.2f} A")
    for name, when, watts, theta, limit in PARTS:
        t = AIR + watts * theta
        ok = t < limit - 15
        bad += not ok
        print(f"{name:30}{when:32}{watts:5.2f} W  {t:4.0f} C  limit {limit} C  {'ok' if ok else 'TOO HOT'}")
    return bool(bad)


if __name__ == "__main__":
    raise SystemExit(main())
