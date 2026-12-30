#!/usr/bin/env python3
"""Every power path on the board, draft 2 next to draft 3. Needs ngspice.

    python3 power_paths.py

Sheets 1 and 2 are modelled part by part. The two converters are constant-power loads here,
because these events are slower than their switching; converters.py looks inside them.
Each line is compared with the maker's limit. Nothing here has been measured on a real board.
"""
import re

from battery_fault import DRAFT2, FIXED
from models import MODELS, run_all

FULL = (2.9, 9.9)   # watts from VSYS: ESP32 at its 0.5 A peak, siren plus speaker at full power
STROBE = 5.8        # draft 3 can add 0.5 A at 10.6 V for a strobe or second siren
IDLE = (1.0, 0.05)
NEW, OLD = (12.8, 0.052), (12.2, 0.25)      # battery volts and ohms, wire and blade fuse included


def board(fix, tstop, step="2u", adapter=19.5, plug="0 1", polarity=1, batt=NEW, batt_sw="0 1", batt_v=None,
          load=FULL, charge=True, test="0 0", extra="", meas="", running=True):
    fet, r214, r215, c205, esr, clamp, rpin = FIXED if fix else DRAFT2
    tvs = "P6KE24A" if fix else "P6KE27A"
    q207 = "AOD4185" if fix else "AO3401A"
    if fix and load is FULL:
        load = (FULL[0], FULL[1] + STROBE)
    # The cutoff needs about 25 ms and 12.7 V to switch on. So a running board gets 60 ms with a full battery and
    # no load before the case starts, and every time written in milliseconds moves with it.
    ramp = "min(max(time-64m,0)/4m,1)" if running else "1"
    if running:
        tstop, plug, batt_sw, test, meas, extra = (
            re.sub(r"(\d+(?:\.\d+)?)m\b", lambda t: f"{float(t[1]) + 60:.4f}m", x) for x in (tstop, plug, batt_sw, test, meas, extra))
    batt_v = batt_v or (f"13.4-({13.4 - batt[0]})*{ramp}" if running else batt[0])
    return f"""power path
{MODELS}
* --- adapter: 1.5 A one for draft 2, 2 A one for draft 3, its own output capacitor, 1.5 m cable
Bad ad 0 V={polarity * adapter}
Dad1 ad a1 DI
Dad2 a1 ad DI
.model DI D(Is=1e-9 N=0.05)
Bcc a1 a2 I={2.2 if fix else 1.7}*tanh((v(a1)-v(a2))/0.2)
Cad a2 a3 680u
Rad a3 0 0.04
Rcab a2 a4 0.08
Lcab a4 a5 1.5u
Splug a5 dcin cp 0 SWX
Vcp cp 0 PWL({plug})
Rdc dcin 0 1Meg
* --- sheet 1
VF101 dcin dcf 0
RF101 dcf vin 0.03
XD101 0 vin {tvs}
C101 vin c1 470u
Rc1 c1 0 0.03
C102 vin c1b 6u
Rc1b c1b 0 5m
Rs1 vin 0 110k
VD102 vin vind 0
D102 vind vsys SS54
C104 vsys c4 470u
Rc4 c4 0 0.03
C105 vsys c4b 14u
Rc4b c4b 0 5m
* converters: constant power above 4.5 V
B5v vsys 0 I={ramp}*{load[0]}/max(v(vsys),4)*(0.5+0.5*tanh((v(vsys)-4.5)*8))
B10v vsys 0 I={ramp}*{load[1]}/max(v(vsys),4)*(0.5+0.5*tanh((v(vsys)-4.5)*8))
* --- charger: constant current then constant voltage, needs VIN above the battery
Bch vbat 0 I={'0' if not charge else '-0.48/(1+exp((v(vbat)-13.55)*30))*(0.5+0.5*tanh((v(vin)-v(vbat)-0.8)*8))'}
Bcv vin 0 I={'0' if not charge else '0.55/(1+exp((v(vbat)-13.55)*30))*(0.5+0.5*tanh((v(vin)-v(vbat)-0.8)*8))*max(v(vbat),1)/max(v(vin),5)'}
* --- sheet 2
Bbat b0 0 V={batt_v}
Rbat b0 b1 {batt[1]}
Lbat b1 b2 0.8u
Sbat b2 term cb 0 SWX
Vcb cb 0 PWL({batt_sw})
Rterm term 0 1Meg
RF201 term bf 0.03
VQ205 bf bfd 0
MQ205 bfd g5 vbat {fet}
R214 vbat g5 {r214}
R215 g5 q6 {r215}
Q206 q6 b6 0 MMBT3904
R216 bf b6 100k
R217 b6 0 22k
{'D207 0 vbat SS54' if clamp else ''}
C205 vbat c5 {c205}
Rc5 c5 0 {esr}
C204 vbat c5b 6.5u
Rc5b c5b 0 5m
Rdiv vbat 0 118k
Rtest vbat lt 50
Stest lt 0 ct 0 SWX
Vct ct 0 PWL({test})
* low-voltage cutoff
R219 vbat ref 39k
R220 ref 0 10k
C207 ref 0 1u
R223 vsw ref 200k
R221 vbat k 4.7k
BU202 k 0 I=0.05*(0.5+0.5*tanh((v(ref)-2.5)*400))*(0.5+0.5*tanh((v(k)-1.9)*10))
R222 k g7 47k
R218 vbat g7 100k
VQ207 vbat vq7 0
MQ207 vsw g7 vq7 {q207}
R224 vsw 0 10k
D206 vsw vsys SS54
{extra}
.options method=gear reltol=3e-3 abstol=1e-7 gmin=1e-11 itl4=60
.tran {step} {tstop}
.control
run
{meas}
.endc
.end
"""


def m(*lines):
    return "\n".join(lines)


VSYS_MIN = "meas tran vmin MIN v(vsys) from=5m"
I205 = "let i5=abs(i(VQ205))\nmeas tran i205 MAX i5"

RPTC = "(0.13*(1+min(exp(min((v(heat)-1.5)/0.05,12)),3000))+0.03)"
SHORT = f"""Vhs hs 0 PWL(0 0 20m 0 20.001m 1)
Shs vsys px hs 0 SWX
Bpx px 0 I=v(px)/{RPTC}
Bheat 0 heat I=v(px)*v(px)/{RPTC}
Cheat heat 0 1
Rheat heat 0 10"""
SHORT_MEAS = m("let i7=i(VQ207)", "let p7=i7*(v(vbat)-v(vsw))", "meas tran ipk MAX i7 from=18m", "meas tran e7 INTEG p7 from=18m",
               "meas tran tlo WHEN v(vsys)=6 RISE=LAST", "let gap=max(tlo-0.08,0)*1000", "print gap", "meas tran vend FIND v(vsys) AT=199m")
SHORT_CHECKS = [("peak, Q207", "ipk", "A", 27, 115, "max", "transistor pulse"), ("energy in Q207", "e7", "J", None, 1.5, "max", "about 25 C of heating"),
                ("5 V gone for", "gap", "ms", None, None, "max", ""), ("VSYS afterwards", "vend", "V", 11, 11, "min", "back to normal")]

# title, options, measurements, [(name, measurement, unit, limit in draft 2, limit when fixed, 'max' or 'min', what the limit is)]
CASES = [
    ("Adapter plugged in, no battery, ESP32 starting", dict(tstop="30m", step="1u", plug="0 0 5m 0 5.001m 1", batt_sw="0 0", load=(2.9, 0), running=False),
     m("meas tran vpk MAX v(vin)", "meas tran ipk MAX i(VF101)", "meas tran id MAX i(VD102)"),
     [("highest VIN", "vpk", "V", 30, 30, "max", "charger 30 V"), ("inrush, F101", "ipk", "A", None, None, "max", ""),
      ("inrush, D102", "id", "A", 120, 120, "max", "diode 120 A surge")]),
    ("Adapter plugged in, battery already on", dict(tstop="90m", step="1u", plug="0 0 20m 0 20.001m 1"),
     m("meas tran vpk MAX v(vin)", "meas tran vmin MIN v(vsys) from=18m"),
     [("highest VIN", "vpk", "V", 30, 30, "max", "charger 30 V"), ("lowest VSYS", "vmin", "V", 6, 6, "min", "5 V converter")]),
    ("Adapter pulled at full load, new battery", dict(tstop="60m", plug="0 1 20m 1 20.001m 0"),
     m("meas tran vmin MIN v(vsys) from=15m", "let ib=-i(VQ205)\nlet iq=i(VQ207)\nmeas tran iq7 MAX iq from=15m"),
     [("lowest VSYS", "vmin", "V", 6, 6, "min", "5 V converter"), ("peak, Q207", "iq7", "A", 27, 115, "max", "transistor pulse")]),
    ("Adapter pulled at full load, old battery", dict(tstop="60m", plug="0 1 20m 1 20.001m 0", batt=OLD),
     m("meas tran vmin MIN v(vsys) from=15m"),
     [("lowest VSYS", "vmin", "V", 6, 6, "min", "5 V converter")]),
    ("Adapter pulled, no battery: time to 6 V", dict(tstop="80m", plug="0 1 20m 1 20.001m 0", batt_sw="0 0"),
     m("meas tran t6 WHEN v(vsys)=6 FALL=1", "let hold=(t6-0.08)*1000\nprint hold"),
     [("runs on for", "hold", "ms", None, None, "min", "")]),
    ("Battery fitted first, no wall power", dict(tstop="40m", plug="0 0", batt_sw="0 0 5m 0 5.0001m 1", batt=(13.0, 0.052), step="1u", load=(2.9, 0), running=False),
     m("let i5=abs(i(VQ205))\nmeas tran i205 MAX i5", "let iq=i(VQ207)\nmeas tran iq7 MAX iq", "meas tran vend FIND v(vsys) AT=39m"),
     [("inrush, Q205", "i205", "A", 27, 115, "max", "transistor pulse"), ("inrush, Q207", "iq7", "A", 27, 115, "max", "transistor pulse"),
      ("VSYS after", "vend", "V", 6, 6, "min", "board starts")]),
    ("Battery pulled while charging", dict(tstop="60m", batt_sw="0 1 20m 1 20.001m 0", load=IDLE),
     m("meas tran vpk MAX v(vbat) from=18m", "meas tran vt FIND v(term) AT=59m"),
     [("highest VBAT_P", "vpk", "V", 28, 28, "max", "charger pins 28 V"), ("battery screws stay at", "vt", "V", None, None, "max", "")]),
    ("Load test, battery missing, charger off", dict(tstop="80m", batt_sw="0 1 15m 1 15.001m 0", charge=False, test="0 0 20m 0 20.001m 1", load=IDLE),
     m("meas tran v5 FIND v(vbat) AT=40m"),
     [("VBAT_P 20 ms later", "v5", "V", 8, 8, "max", "reads as missing")]),
    ("Siren wire shorted, on battery", dict(tstop="80m", plug="0 0", load=(2.9, 0),
                                              extra="Vh h 0 PULSE(0 1 20m 1u 1u 2000u 18000u)\nBh vsys 0 I=v(h)*0.35"),
     m("meas tran vmin MIN v(vsys) from=15m", "let ib=i(VQ205)\nmeas tran ibp MAX ib from=15m"),
     [("lowest VSYS", "vmin", "V", 6, 6, "min", "5 V converter"), ("battery current", "ibp", "A", 5, 5, "max", "blade fuse")]),
    ("Adapter fitted backwards, battery on", dict(tstop="60m", polarity=-1, plug="0 0 20m 0 20.001m 1"),
     m("meas tran vlo MIN v(vin)", "meas tran vmin MIN v(vsys) from=18m", "let i1=abs(i(VF101))\nmeas tran ie FIND i1 AT=59m", "meas tran vs FIND v(vin) AT=59m"),
     [("VIN, first 0.1 ms", "vlo", "V", None, None, "min", ""), ("VIN, steady", "vs", "V", -1, -1, "min", "C101 backwards voltage"), ("lowest VSYS", "vmin", "V", 6, 6, "min", "5 V converter"),
      ("steady, D101", "ie", "A", None, None, "max", "")]),
    ("Surge on the adapter wire, 15 A for 1 ms", dict(tstop="40m", step="1u", extra="Isur 0 vin EXP(0 15 20m 10u 20.02m 1000u)"),
     m("meas tran vpk MAX v(vin)"),
     [("highest VIN", "vpk", "V", 30.4, 30.4, "max", "30 V parts, less D201")]),
    ("Adapter sags slowly to zero, old battery", dict(tstop="250m", step="5u", adapter="(19.5-min(max(time-80m,0),0.195)*100)", batt=OLD),
     m("meas tran vmin MIN v(vsys) from=10m"),
     [("lowest VSYS", "vmin", "V", 6, 6, "min", "5 V converter")]),
    # F301, 0.75 A: heats up as it carries current and trips after 1.5 J, which matches 0.2 s at 8 A in its datasheet.
    ("Expansion supply shorted, on battery", dict(tstop="200m", step="10u", plug="0 0", load=IDLE, extra=SHORT), SHORT_MEAS, SHORT_CHECKS),
    ("Expansion supply shorted, on wall power", dict(tstop="200m", step="10u", load=IDLE, extra=SHORT), SHORT_MEAS, SHORT_CHECKS),
    ("Battery runs flat, then recovers", dict(tstop="2", step="50u", plug="0 0", batt=(13.4, 0.1), load=IDLE, batt_v="(13.4-3.6*min(time,1)+3.6*max(time-1,0))"),
     m("meas tran toff WHEN v(vsw)=8 FALL=1", "meas tran ton WHEN v(vsw)=8 RISE=LAST", "let voff=13.4-3.6*toff\nlet von=9.8+3.6*(ton-1)\nprint voff von",
       "meas tran nf WHEN v(vsw)=8 FALL=LAST", "let chatter=(nf-toff)*1000\nprint chatter"),
     [("switches off at", "voff", "V", 10.2, 10.2, "min", "about 10.7 V"), ("back on at", "von", "V", 13.1, 13.1, "max", "about 12.7 V"),
      ("chatter", "chatter", "ms", 1, 1, "max", "switches once")]),
]


def main():
    jobs = [(c, fix) for c in CASES for fix in (False, True)]
    out = run_all([board(fix, meas=c[2], **c[1]) for c, fix in jobs])
    res, failed = {(c[0], fix): got for (c, fix), (got, _) in zip(jobs, out)}, 0
    print(f"{'':44}{'Draft 2':>10}{'Draft 3':>10}  Limit")
    for title, _, _, checks in CASES:
        print(title)
        for name, key, unit, lim_a, lim_b, kind, why in checks:
            cells, flags = [], []
            for fix, lim in ((False, lim_a), (True, lim_b)):
                v = res[title, fix][key]
                bad = lim is not None and (v > lim if kind == "max" else v < lim)
                failed += bad and fix
                cells.append(f"{v:10.1f}")
                flags.append(("FAIL " + ("draft 3" if fix else "draft 2")) if bad else "")
            lims = "" if lim_b is None else f"{kind} {lim_b} {unit}" + (f" (draft 2: {lim_a})" if lim_a not in (lim_b, None) else "")
            print(f"  {name + ', ' + unit:42}{cells[0]}{cells[1]}  {lims}{', ' + why if why else ''}  {' '.join(filter(None, flags))}")
    return bool(failed)


if __name__ == "__main__":
    raise SystemExit(main())
