#!/usr/bin/env python3
"""What happens to Q205 when a battery is connected the right way, backwards or shorted.

Needs ngspice. Run: python3 battery_fault.py
Transistor models are fitted to the datasheets, see models.py. The battery is a new 7 Ah one, the
worst case. Nothing here has been measured on a real board.
"""
from models import MODELS, run_all

# part: (pulse current limit A, voltage limit V, junction rise for 1 W after 10 us, start temperature 25, max junction)
LIMITS = {"AO3401A": (27, 30, 0.28, 150), "AOD4185": (115, 40, 0.024, 175)}

# transistor, R214, R215, C205 farad, its series resistance ohm, clamp diode D207, R226/R227 at the charger pins
DRAFT2 = ("AO3401A", 100e3, 47e3, 470e-6, 0.03, False, 0)
FIXED = ("AOD4185", 10e3, 10e3, 47e-6, 0.38, True, 330)
VARIANTS = [
    ("Draft 2: AO3401A, 100k/47k, 470 uF", DRAFT2),
    ("Only a bigger transistor", ("AOD4185", 100e3, 47e3, 470e-6, 0.03, False, 0)),
    ("Only a smaller C205", ("AO3401A", 100e3, 47e3, 47e-6, 0.38, False, 0)),
    ("Plan in the old status page: AOD4185, 22k/22k, 47 uF", ("AOD4185", 22e3, 22e3, 47e-6, 0.38, False, 0)),
    ("Same with 10k/10k, D207 and 330 ohm, but 470 uF", ("AOD4185", 10e3, 10e3, 470e-6, 0.03, True, 330)),
    ("Same, 22k/22k, 47 uF", ("AOD4185", 22e3, 22e3, 47e-6, 0.38, True, 330)),
    ("CHOSEN: AOD4185, 10k/10k, 47 uF, D207, 330 ohm", FIXED),
]
PIN_MA = 10  # the CN3768 datasheet only says -0.3 V. 10 mA into a pin's own clamp is the usual design limit.
CASES = {
    # name: (charger on, battery volts, battery + wire + fuse ohm)
    "correct, charging": (1, 12.8, 0.052),
    "correct, no wall power": (0, 12.8, 0.052),
    "reversed, charging": (1, -12.8, 0.052),
    "reversed, no wall power": (0, -12.8, 0.052),
    "shorted, charging": (1, 0, 0.02),
}


def deck(variant, case, loop_uh=0.8, vth=None):
    fet, r214, r215, c205, esr, clamp, rpin = variant
    charging, volts, ohms = case
    # A good battery is fitted from 0 to 1 ms and then pulled, so the charger is left holding Q205 on.
    good = "Vg0 g0 0 12.8\nRg0 g0 g1 0.05\nS0 g1 term c0 0 SWX\nVc0 c0 0 PWL(0 1 1m 1 1.001m 0)" if charging else ""
    charger = "Bchg 0 csp I=0.48/(1+exp((v(vp)-14.8)*20))" if charging else ""
    models = MODELS if vth is None else MODELS.replace("Vto=-1.9", f"Vto={vth}")
    return f"""battery fault
{models}
{good}
VB b0 0 {volts}
RB b0 b1 {ohms}
LB b1 b2 {loop_uh}u
S1 b2 term c1 0 SWX
Vc1 c1 0 PWL(0 0 6m 0 6.0001m 1)
Cterm term 0 1n
Rterm term 0 1Meg
* F201, too slow to open in this time
RF term bf 0.03
Vq bf bfd 0
M1 bfd g vp {fet}
R214 vp g {r214}
R215 g q {r215}
Q206 q b 0 MMBT3904
R216 bf b 100k
R217 b 0 22k
* charger output: sense resistors, coils and the freewheel diode, which can also carry a fault
{charger}
D203 0 sw SS54
Rsw sw 0 1Meg
Lc sw l2 94u
Rl l2 csp 0.4
Rs csp vp 0.25
C205 vp x {c205}
Resr x 0 {esr}
C204 vp y 6.5u
Resr2 y 0 5m
{'D207 0 vp SS54' if clamp else ''}
Rload vp 0 40k
.options method=gear reltol=2e-3 gmin=1e-11 abstol=1e-8
.tran 100n 6.6m 5.95m 100n
.control
run
let cur=i(Vq)
let drop=v(vp)-v(bf)
let heat=-drop*cur
let vbat=v(vp)
let vcsp=v(csp)
wrdata out.txt cur drop heat vbat vcsp
.endc
.end
"""


def analyse(rows, limits, rpin):
    imax, vmax, z10, tj = limits
    t = [r[0] for r in rows]
    i, vds, p, bat, csp = ([r[c] for r in rows] for c in (1, 3, 5, 7, 9))
    over = sum(t[k] - t[k - 1] for k in range(1, len(t)) if abs(i[k]) > imax)
    joule = sum((t[k] - t[k - 1]) * p[k] for k in range(1, len(t)))
    # junction temperature: the datasheet curves rise with the square root of time below 1 ms
    keep = [k for k in range(1, len(t)) if p[k] > 1]
    hot = 0
    if keep:
        a, b = keep[0], min(keep[-1], len(t) - 1)
        for n in range(1, 61):
            end = t[a] + (t[b] - t[a]) * n / 60
            rise = sum(p[k] * z10 * ((max(end - t[k - 1], 0) / 1e-5) ** .5 - (max(end - t[k], 0) / 1e-5) ** .5)
                       for k in range(a, b + 1) if t[k] <= end)
            hot = max(hot, rise)
    return dict(amps=max(map(abs, i)), over=over * 1e6, volts=max(vds), mj=joule * 1e3, temp=25 + hot,
                low=min(min(bat), min(csp)), pin=max(0, -0.6 - min(min(bat), min(csp))) / rpin * 1e3 if rpin else None)


def main():
    jobs = [(vn, v, cn, c) for vn, v in VARIANTS for cn, c in CASES.items()]
    out = run_all([deck(v, c) for _, v, _, c in jobs])
    print(f"{'':25}{'Peak A':>8}{'over limit us':>15}{'Peak V':>8}{'mJ':>7}{'Junction C':>12}{'VBAT_P min V':>14}{'U201 pin mA':>13}")
    last, worst = None, {}
    for (vn, v, cn, _), (_, rows) in zip(jobs, out):
        if vn != last:
            print(vn)
            last = vn
        lim = LIMITS[v[0]]
        r = analyse(rows, lim, v[6])
        fail = [n for n, bad in (("current", r["amps"] > lim[0]), ("voltage", r["volts"] > lim[1]),
                                 ("heat", r["temp"] > lim[3]), ("U201 pins", r["low"] < -0.3 if r["pin"] is None else r["pin"] > PIN_MA)) if bad]
        worst.setdefault(vn, []).extend(fail)
        print(f"  {cn:23}{r['amps']:8.0f}{r['over']:15.0f}{r['volts']:8.1f}{r['mj']:7.1f}{r['temp']:12.0f}{r['low']:14.1f}{'-' if r['pin'] is None else round(r['pin'], 1):>13}  {'FAIL: ' + ', '.join(fail) if fail else 'ok'}")
    # the chosen fix again: 42 mOhm is a new battery (25) and its 5 A blade fuse (17) with no wire at all,
    # then long wires, a used battery, and the extreme transistor thresholds
    print("\nCHOSEN fix, corners (all while charging)")
    corners = [(f"{n}, {r*1000:.0f} mOhm, {uh} uH, Vth {vth}", (1, v, r), uh, vth) for n, v in (("reversed", -12.8), ("shorted", 0))
               for r, uh in ((0.042, 0.4), (0.042, 2), (0.1, 0.8)) for vth in (-1.7, -3)]
    for (name, *_), (_, rows) in zip(corners, run_all([deck(FIXED, c, uh, vth) for _, c, uh, vth in corners])):
        r = analyse(rows, LIMITS["AOD4185"], FIXED[6])
        bad = r["amps"] > 115 or r["temp"] > 175 or r["pin"] > PIN_MA
        worst[VARIANTS[-1][0]] += [name] * bad
        print(f"  {name:40}{r['amps']:6.0f} A{r['temp']:6.0f} C{r['low']:7.1f} V{r['pin']:6.1f} mA  {'FAIL' if bad else 'ok'}")
    return bool(worst[VARIANTS[-1][0]])


if __name__ == "__main__":
    raise SystemExit(main())
