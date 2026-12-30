#!/usr/bin/env python3
"""The strobe output and the watchdog's reset line, sheet 5. Needs ngspice.

    python3 extras.py

The strobe must stay off through power-up, reset, short twitches on GPIO5 and a missing ESP32 board.
"""
from models import MODELS, run_all


def strobe(vcc, pin, rpin, tstop="200m", load=21):
    """vcc and pin are PWL lists; rpin is the ESP32 pin's resistance, 10Meg = floating as in reset."""
    return f"""strobe
{MODELS}
V10 rail 0 PWL(0 0 2m 10.6)
V3 v33 0 PWL({vcc})
Vpin pn 0 PWL({pin})
Rpin pn gp {rpin}
R409 v33 gp 10k
R408 gp b5 10k
Q405 on b5 0 MMBT3904
R407 v33 on 10k
C402 on 0 4.7u
Q404 g1 on 0 MMBT3904
R406 g3 g1 1k
R405 rail g3 10k
MQ403 out g3 rail AO3401A
Rload out 0 {load}
.options method=gear reltol=1e-3
.tran 20u {tstop}
.control
run
meas tran peak MAX v(out)
meas tran last FIND v(out) AT=195m
let heat=i(V10)*0+(v(rail)-v(out))*v(out)/{load}
meas tran joule INTEG heat
.endc
.end
"""


def reset_line(pullup, cap):
    """The watchdog's open-drain output (about 100 ohm) pulls EN through R343. The ESP32 needs EN under 0.8 V."""
    return f"""reset
V3 v33 0 3.3
Rp v33 en {pullup}
Cen en 0 {cap}
R343 en wd 1k
S1 wd 0 c 0 SWR
.model SWR SW(Ron=100 Roff=1e9 Vt=0.5 Vh=0.1)
Vc c 0 PWL(0 0 10m 0 10.001m 1 330m 1 330.001m 0)
.tran 20u 500m
.control
run
meas tran low MIN v(en)
meas tran tlow WHEN v(en)=0.8 FALL=1
let delay=(tlow-0.01)*1000
print delay
let idrain=(v(en)-v(wd))
meas tran ima MAX idrain
meas tran after FIND v(en) AT=499m
.endc
.end
"""


UP = "0 0 5m 0 6m 3.3"
CASES = [  # name, deck, should be on at the end, may it ever switch on
    ("power-up, pin floating", strobe(UP, "0 0", "10Meg"), False),
    ("power-up, GPIO5 driven high", strobe(UP, "0 0 50m 0 50.01m 3.3", "10Meg"), False),
    ("5 ms low twitch while booting", strobe(UP, "0 0 6m 3.3 80m 3.3 80.01m 0 85m 0 85.01m 3.3", 40), False),
    ("no ESP32 board plugged in", strobe("0 0", "0 0", "10Meg"), False),
    ("3.3 V lost while the strobe is on, after 50 ms", strobe("0 0 5m 0 6m 3.3 100m 3.3 101m 0", "0 0 6m 3.3 50m 3.3 50.01m 0", 40), None),
    ("firmware drives GPIO5 low", strobe(UP, "0 0 6m 3.3 50m 3.3 50.01m 0", 40), True),
]


def main():
    bad = 0
    for (name, _, want), (got, _) in zip(CASES, run_all([c[1] for c in CASES])):
        if want is None:
            ok = got["last"] < 0.1
        else:
            ok = (got["last"] > 10 and got["joule"] < 0.05) if want else got["peak"] < 0.1
        bad += not ok
        print(f"strobe, {name:48} highest {got['peak']:5.1f} V, at the end {got['last']:5.1f} V  {'ok' if ok else 'FAIL'}")
    combos = [("10k", "100n"), ("12k", "1u"), ("4.7k", "10u")]
    for (r, c), (got, _) in zip(combos, run_all([reset_line(*x) for x in combos])):
        ok = got["low"] < 0.8 and got["after"] > 2.5
        bad += not ok
        print(f"reset line, ESP32 board with {r:>4} and {c:>4}: EN falls to {got['low']:.2f} V in {got['delay']:5.1f} ms, "
              f"peak {got['ima']:.1f} mA, back at {got['after']:.1f} V  {'ok' if ok else 'FAIL'}")
    return bool(bad)


if __name__ == "__main__":
    raise SystemExit(main())
