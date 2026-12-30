# Cost, draft 2

Real JLCPCB cart from 2026-12-30, in US dollars, for PCB draft 2. JLCPCB assembles at least 2 boards, so this buys 5 bare boards with **two** of them assembled: one to use, one spare. **Nothing has been ordered.**

## The JLCPCB cart

| Item | Cost |
|---|---|
| 5 bare boards, 2 layers, 100 x 100 mm, green | 2.00 |
| Parts for 2 boards, 47 kinds | 20.09 |
| Loading fee for special parts | 15.45 |
| Assembly setup | 8.24 |
| Stencil | 1.55 |
| Machine soldering | 0.99 |
| Hand soldering labor | 3.61 |
| Manual assembly | 2.44 |
| Nitrogen soldering | 0.86 |
| Confirm parts placement | 0.45 |
| **Boards and assembly** | **55.68** |
| UPS Express Saver (DDP), 2 to 4 business days | 30.43 |
| **Cart total** | **86.11** |
| Coupon | -86.11 |
| **To pay in the cart** | **0.00** |

- DDP normally means import tax is included. The checkout page has the final word.
- Cheapest shipping was 23.93, 8 to 10 business days, only for orders up to 59 dollars.
- Build time shown: 24 hours for the boards, 3 to 4 days for assembly.
- The coupon showed up in the cart. Its rules ask for a project made in EasyEDA and saved online. Whether an imported project counts is not confirmed.
- The surface finish in this quote was OSP. Lead-free HASL keeps better and is easier to rework by hand, so check its price.
- The board will change before ordering, so this price will too.

## The rest

| Item | Cost | Price source |
|---|---|---|
| 19 to 20 V, 1.5 A or more, wall adapter, 5.5 x 2.1 mm plug, centre positive | 8 | guess |
| 5 A blade fuse and inline holder | 4 | guess |
| Lid tamper switch, optional | 2 | guess |
| Standoffs, battery terminal covers, rubber grommet | 4 | guess |
| **Subtotal** | **18** | |

Reused, so not counted: ESP32 board, CC1101 radio, 345 MHz antenna, siren, speaker, box. Battery not counted.

## Against the budget

| | Without credit | With the 130 dollar JLCPCB credit |
|---|---|---|
| JLCPCB cart, shipped | 86.11 | 0 |
| The rest | 18 | 18 |
| **All in** | **about 104** | **about 18** |

The credit has **43.89** left after this cart. It may only work on one order, so use it once, on the final board.

## What brought it down

- Your own ESP32 and radio sit in sockets instead of buying new ones.
- The antenna screws straight onto the radio through the hole in the side of the box, so no cable or adapter is needed.
- The charger chip is a 0.44 CN3768. The LT3652HV was about 10.
- No USB, buttons, buzzer, keypad port, zones or extra outputs.
- 32 of the 37 surface-mount part types have no loading fee.
- Through-hole parts are soldered by JLCPCB for about 6. Buying them separately would cost more in shipping.

## Ways to go lower

| Change | Saves | Cost to you |
|---|---|---|
| JLCPCB assembly coupon, if your account has one | up to 8 | nothing |
| Use an old laptop-style adapter, 19 to 20 V DC, 1.5 A or more | 8 | check its plug and that the centre is positive |
| Leave out the speaker amplifier | about 7 | no voice or beeps |
