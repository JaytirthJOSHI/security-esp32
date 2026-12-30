# Cost, draft 2

Prices from jlcpcb.com on 2026-12-30, in US dollars. JLCPCB assembles at least 2 boards, so this buys **two** boards: one to use, one spare. Every part was in stock that day.

## The JLCPCB order

| Item | Cost |
|---|---|
| 5 bare boards, 2 layers, up to 100 x 100 mm | 2.00 |
| Surface-mount parts for 2 boards | 16.88 |
| Through-hole parts for 2 boards | 7.02 |
| Loading fee for 5 special parts, 3.07 each | 15.35 |
| Assembly setup, stencil, parts check | 10.16 |
| Machine soldering, about 580 joints | 0.93 |
| Hand soldering, about 166 joints | 6.30 |
| **Order total** | **about 59** |

A board larger than 100 x 100 mm costs more. JLCPCB's cart is the only final price.

## The rest

| Item | Cost | Price source |
|---|---|---|
| 24 V 1.5 A wall adapter, 5.5 x 2.1 mm plug | 8 | [Waveshare](https://www.waveshare.com/product/raspberry-pi/psu-24v1.5a-5.5-2.1.htm) |
| 5 A blade fuse and inline holder | 4 | guess |
| Lid tamper switch, optional | 2 | guess |
| Standoffs, battery terminal covers, rubber grommet | 4 | guess |
| **Subtotal** | **18** | |
| ESP32 board with an antenna socket and Wi-Fi antenna, only if Wi-Fi does not get out of the box | 8 | [Waveshare](https://www.waveshare.com/esp32-dev-kit-wroxx.htm) |

Reused, so not counted: ESP32 board, CC1101 radio, 345 MHz antenna, siren, speaker, box. Battery not counted.

## Against the 80 dollar target

| | Without credit | With the 130 dollar JLCPCB credit |
|---|---|---|
| JLCPCB order | 59 | 0 |
| The rest | 18 | 18 |
| **Before shipping and import tax** | **77** | **18** |
| JLCPCB shipping, a guess | 15 to 20 | probably 0 |
| US import tax at 35 %, a guess | about 21 | probably 0 |
| **All in** | **113 to 118** | **18** |

Add 8 if you need the other ESP32 board. Shipping on the small items is not included. Check that the credit can pay for shipping and tax: that part is not confirmed.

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
| Use an old laptop-style adapter, 18 to 24 V DC, 1.5 A or more | 8 | check its plug and that the centre is positive |
| Leave out the speaker amplifier | about 7 | no voice or beeps |
