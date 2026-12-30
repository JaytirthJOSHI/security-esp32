# Cost, draft 3

**Ordered on 2026-12-30.** 5 boards, 2 of them assembled, OSP finish, DHL with duties included. In US dollars.

| | Paid order |
|---|---|
| Boards | 4.00 |
| Assembly and parts | 67.25 |
| Shipping | 37.59 |
| Credit used | -107.34 |
| Duty handling fee, customs, sales tax and payment fee | 8.50 |
| **Paid** | **10.00** |

The credit did not cover the duty handling fee. Before the credit, customs was 24.95. With it, 0.36.

## The estimate before ordering

The real draft 2 cart plus the change in parts, at live JLCPCB prices from 2026-12-30, for 2 assembled boards.

| Change | Adds, about |
|---|---|
| Automatic reset (TPL5010) | 3.90 |
| Plain power light | 0.05 |
| Screw terminal and zip-tie holes, barrel jack removed | -0.45 |
| Room for the USB cable | 0 |
| Bigger expansion header with its own fuse | 3.30 |
| Strobe output (second spare input removed) | 0.60 |
| Bigger battery transistors and their protection | 4.00 |
| New surge diode D101 | 0 |
| **All changes** | **about 11.50** |

| | Draft 2, real | Draft 3, estimate |
|---|---|---|
| Boards and assembly | 55.68 | about 67 |
| Shipping | 30.43 | 30.43 |
| **Cart** | **86.11** | **about 98** |
| **Left of the 130 credit** | 43.89 | **about 32** |

A second estimate from live part prices on 2026-12-30, for draft 3.1, gives about 28 for the parts and 8 loading fees, so a cart of about **103**. Expect 98 to 103. Only JLCPCB's own cart is a real price.

Most of it is JLCPCB's loading fee, about 3.09 for each special part kind: the watchdog, the header's fuse and the bigger transistor. All 51 part kinds were in stock. The scarcest is the radio socket, C55160383, with 290 left.

# The old quote, draft 2

**No longer valid.** Real JLCPCB cart from 2026-12-30, for PCB draft 2. JLCPCB assembles at least 2 boards, so this buys 5 bare boards with **two** of them assembled: one to use, one spare. This one was never ordered.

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
- The coupon showed up in the cart. Its rules ask for a project made in EasyEDA and saved online. The owner says an imported project counts.
- The surface finish in this quote was OSP. Lead-free HASL keeps better and is easier to rework by hand, so check its price.
- The board will change before ordering, so this price will too.

## The rest

| Item | Cost | Price source |
|---|---|---|
| 19 to 20 V DC, 2 A wall adapter. The plug gets cut off | 10 | guess |
| 5 A blade fuse and inline holder | 4 | guess |
| Lid tamper switch, optional | 2 | guess |
| Standoffs, battery terminal covers, rubber grommet, a longer box screw with a spacer | 4 | guess |
| **Subtotal** | **20** | |

Reused, so not counted: ESP32 board, CC1101 radio, 345 MHz antenna, siren, speaker, box. Battery not counted.

## Against the budget

| | Without credit | With the 130 dollar JLCPCB credit |
|---|---|---|
| JLCPCB cart, shipped, draft 3 estimate | about 98 | 0 |
| The rest | 20 | 20 |
| **All in** | **about 118** | **about 20** |

The credit would have about **32** left. It may only work on one order, so use it once, on the final board.

## What brought it down

- Your own ESP32 and radio sit in sockets instead of buying new ones.
- The antenna screws straight onto the radio through the hole in the side of the box, so no cable or adapter is needed.
- The charger chip is a 0.44 CN3768. The LT3652HV was about 10.
- No USB, buttons, buzzer, keypad port or zones.
- 34 of the 42 surface-mount part types have no loading fee.
- Through-hole parts are soldered by JLCPCB for about 6. Buying them separately would cost more in shipping.

## Ways to go lower

| Change | Saves | Cost to you |
|---|---|---|
| JLCPCB assembly coupon, if your account has one | up to 8 | nothing |
| Use an old laptop adapter, 19 to 20 V DC, 2 A or more | 10 | measure which wire is + |
| Leave out the speaker amplifier | about 7 | no voice or beeps |
