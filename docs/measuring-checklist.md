# NX-6 measuring checklist

Do this before any board outline is drawn. Do not remove parts from the NX-6.

**Safety:** unplug the transformer from the wall, then disconnect the battery, before touching the board. Steps marked LIVE need power back on.

## 1. Board, power off

- [ ] Photo of every terminal strip with wires still attached, labels readable
- [ ] Straight-down photos of both sides with a ruler in frame

| Measure | Estimate | Real |
|---|---|---|
| Length | ~265 mm | |
| Height | ~85 mm | |
| Thickness (calipers) | 1.6 mm | |
| Each hole: diameter, and X and Y from the bottom-left corner | | |
| Edge notch: position, width, depth | | |
| Groove depth in the plastic guides | | |
| Which edges sit in the guides | | |
| Back of board to closed door | | |
| Tallest part on the NX-6 | | |
| Terminal strip: distance from the board edge, and which edge | | |

The two big capacitors on the draft are 31.5 mm tall standing up. If the door is closer than about 35 mm they must lie flat or change.

## 2. Terminal order

Copy the printed labels left to right, exactly as they appear.

- [ ] Zones and COM: ______
- [ ] Keypad POS, COM, DATA: ______
- [ ] Siren, AUX, AC, battery: ______
- [ ] Is there an EARTH terminal, and is a wire on it? ______

## 3. Power

- [ ] Transformer label: volts ______ VA ______ (AC or DC? ______)
- [ ] LIVE: AC volts across the transformer with **nothing connected** to it: ______ VAC

This one decides the charger. Multiply the reading by 1.41. If the result is over 31 V, stop: draft 1 is not designed for it.

- [ ] Battery label: volts ______ Ah ______ date ______
- [ ] Siren label: volts ______ amps ______

## 4. Zones

- [ ] End-of-line resistor value, normally 3.3k (orange orange red): ______
- [ ] Resistor at the sensor or at the panel? ______
- [ ] LIVE: volts from each zone to COM with doors shut, then open: ______

## 5. Keypad line, LIVE

- [ ] Keypad model: ______ how many: ______
- [ ] POS to COM: ______ V
- [ ] DATA to COM, idle: ______ V
- [ ] DATA to COM with a 10k resistor from DATA to COM: ______ V

The last two give the panel's pull-up value, which is a guess on sheet 8.

## 6. Radio

- [ ] CC1101 module: photo of both sides, pin names in order: ______
- [ ] Label on the blue or green board or the seller page: 315, 433 or 868 MHz? ______
- [ ] Wireless sensor models (SiX sensors are encrypted and will not work): ______
