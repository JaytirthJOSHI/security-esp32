#!/usr/bin/env python3
"""Inside the two AP63200 converters: loop stability, start-up, load steps and a shorted output.

    python3 converters.py

Uses the internals printed in the AP63200 datasheet (figure 3 and page 5): 18k and 7.6 nF compensation,
0.2 V/A current sense, 0.84 V slope, 2.8 A peak limit, 4 ms soft start, 2 ms on / 16 ms off in a short.
The datasheet does not give the error amplifier's gain, so the whole plausible range is swept and the
maker's own reference designs are run next to ours.
"""
import cmath
import math

RT, SLOPE, FSW, RC, CC, VREF = 0.2, 0.84, 500e3, 18e3, 7.6e-9, 0.8
GMS = (50e-6, 100e-6, 200e-6, 400e-6, 800e-6)
# name: volts, top R, bottom R, feedforward F, coil H, real output farad after voltage derating, load ohm, input V
DESIGNS = {
    "Datasheet 5 V": (5.0, 157e3, 30e3, 100e-12, 10e-6, 32e-6, 5, 19),
    "U111 5.2 V": (5.24, 150e3, 27e3, 100e-12, 10e-6, 32e-6, 10, 19),
    "Datasheet 12 V": (12.0, 249e3, 18e3, 56e-12, 10e-6, 16e-6, 12, 19),
    "U121 10.6 V, wall": (10.6, 220e3, 18e3, 47e-12, 10e-6, 46e-6, 12, 19),
    "U121 10.6 V, battery": (10.6, 220e3, 18e3, 47e-12, 10e-6, 46e-6, 12, 12.6),
}


def loop(design, gm, f):
    v, r1, r2, cff, coil, cout, load, vin = design
    s = 2j * math.pi * f
    zt = r1 / (1 + s * r1 * cff)
    fb = r2 / (r2 + zt)
    comp = gm * (RC + 1 / (s * CC))
    # peak current mode: current source into the output, with the sampling poles at half the switching rate
    duty = v / vin
    sn, sf = (vin - v) / coil * RT, v / coil * RT
    se = SLOPE * FSW
    mc = 1 + se / sn
    q = 1 / (math.pi * (mc * (1 - duty) - 0.5))
    wn = math.pi * FSW
    he = 1 / (1 + s / (wn * q) + (s / wn) ** 2)
    rl = 1 / (1 / load + (mc * (1 - duty) - 0.5) / (coil * FSW))
    out = rl / (1 + s * rl * cout) * (1 + s * 0.003 * cout)
    return fb * comp * out / RT * he


def margin(design, gm):
    last = None
    for k in range(4000):
        f = 100 * 10 ** (k / 1100)
        t = loop(design, gm, f)
        if last and abs(last) >= 1 > abs(t):
            phase = math.degrees(cmath.phase(t))
            return f, 180 + (phase if phase <= 0 else phase - 360)
        last = t
    return 0, 0


def switch(design, load, ms, gm=200e-6, extra_c=0.0, steps=40):
    """Cycle by cycle. load(t, v) returns amps. Returns a list of (t, vout, coil amps, input amps)."""
    vset, r1, r2, _, coil, cout, _, vin = design
    cout += extra_c
    dt = 1 / FSW / steps
    v = i = vc = 0.0
    trace, t, start, limited, off_until = [], 0.0, 0.0, 0, -1.0
    ratio = r2 / (r1 + r2)
    for _ in range(int(ms * 1e-3 * FSW)):
        on, qin, hit = t >= off_until, 0.0, False
        ref = min(VREF, (t - start) / 4e-3 * VREF) if on else 0
        for k in range(steps):
            err = ref - v * ratio
            if off_until <= t:
                vc = min(max(vc + gm * err / CC * dt, 0), 2.2)
            cmd = vc + gm * err * RC
            if on and i >= 2.8:
                on, hit = False, True
            if on and k > 1 and i * RT + SLOPE * k / steps > cmd:
                on = False
            r = 0.125 + 0.062 if on else 0.068 + 0.062
            i += ((vin if on else 0) - v - i * r) / coil * dt
            if i < 0:
                i = 0.0
            qin += i * dt if on else 0
            v = max(v + (i - load(t, v)) / cout * dt, 0)
            t += dt
        limited = limited + 1 if hit else 0
        if limited >= 1000:                       # 2 ms in the current limit
            limited, off_until, vc = 0, t + 16e-3, 0.0
            start = off_until
        trace.append((t, v, i, qin * FSW))
    return trace


def main():
    bad = 0
    print("Loop: crossover in kHz and phase margin in degrees, for each possible amplifier gain (uA/V)")
    print(f"  {'':22}" + "".join(f"{g*1e6:>13.0f}" for g in GMS))
    for name, d in DESIGNS.items():
        res = [margin(d, g) for g in GMS]
        print(f"  {name:22}" + "".join(f"{f/1e3:7.1f} /{p:4.0f}" for f, p in res))
        if name.startswith("U"):
            bad += any(p < 40 for _, p in res)
    u5, wall, batt = DESIGNS["U111 5.2 V"], DESIGNS["U121 10.6 V, wall"], DESIGNS["U121 10.6 V, battery"]

    tr = switch(u5, lambda t, v: 0.15 if t < 8e-3 or t > 10e-3 else 0.6, 12)
    lo, hi = min(v for t, v, _, _ in tr if t > 7e-3), max(v for t, v, _, _ in tr)
    print(f"\nU111, ESP32 Wi-Fi burst 0.15 to 0.6 A: {lo:.2f} to {hi:.2f} V, so the ESP32 board gets at least {lo - 0.4:.2f} V")
    bad += lo - 0.4 < 4.5
    # a siren with a big capacitor inside, switched on while the speaker plays
    for uf in (100, 470, 1000):
        cs = [0.0]

        def siren(t, v, cs=cs, c=uf * 1e-6):
            if t < 8e-3:
                return 0.37
            amps = max((v - cs[0]) / 0.12, 0)
            cs[0] += (amps - (0.5 if cs[0] > 5 else 0)) / c * 5e-8
            return 0.37 + amps
        tr = switch(batt, siren, 80)
        up = next((t for t, v, _, _ in tr if t > 9e-3 and cs[0] > 9 and v > 10.2), None)
        gaps = sum(1 for a, b in zip(tr, tr[1:]) if a[2] > 0 and b[2] == 0 and b[1] < 9)
        print(f"U121, siren with {uf} uF inside: lowest {min(v for t, v, _, _ in tr if t > 7e-3):.1f} V, "
              f"{'settles' if tr[-1][1] > 10.2 else 'DOES NOT SETTLE'} at {tr[-1][1]:.1f} V after 72 ms")
        bad += tr[-1][1] < 10.2
    # draft 3: the strobe is switched on 90 ms after the siren, while the speaker plays. After a trip the converter
    # must refill both in one go. Up to about 220 uF inside the strobe works. More can leave both of them dead.
    for vin, uf, name in ((19.0, 220, "wall power"), (11.3, 220, "old battery"), (19.0, 470, "wall power")):
        cs = [0.0, 0.0]

        def both(t, v, cs=cs, size=(470e-6, uf * 1e-6)):
            total = 0.35
            for n, on in enumerate((8e-3, 100e-3)):
                if t >= on:
                    amps = max((v - cs[n]) / 0.12, 0)
                    cs[n] += (amps - (0.5 if cs[n] > 5 else 0)) / size[n] * 5e-8
                    total += amps
            return total
        tr = switch(batt[:7] + (vin,), both, 180)
        end = tr[-5000:]
        ok = min(x[1] for x in end) > 9.5
        print(f"U121, siren with 470 uF, speaker, and a strobe with {uf} uF, on {name}: "
              f"{'runs at %.1f V' % end[-1][1] if ok else 'KEEPS RESTARTING, so do not connect one'}")
        bad += ok != (uf <= 220)
    tr = switch(batt, lambda t, v: 0.37 if t < 8e-3 else v / 0.15, 60)
    late = [x for x in tr if x[0] > 24e-3]
    print(f"U121, siren wire shorted: coil peak {max(x[2] for x in tr):.1f} A, average from the battery side "
          f"{sum(x[3] for x in late)/len(late)*1000:.0f} mA, average into the short {sum(x[2] for x in late)/len(late):.2f} A")
    tr = switch(batt, lambda t, v: 0.37 if t < 8e-3 else v / 5.5, 40)
    end = tr[-2000:]
    print(f"U121, bad half-short of 5.5 ohm: {sum(x[1] for x in end)/2000:.1f} V, {sum(x[2] for x in end)/2000:.2f} A, "
          f"{sum(x[3] for x in end)/2000:.2f} A from the battery side")
    return bool(bad)


if __name__ == "__main__":
    raise SystemExit(main())
