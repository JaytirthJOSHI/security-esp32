#!/usr/bin/env python3
"""Battery connected backwards, shorted or correctly while the charger is running.

Needs ngspice. Run: python3 battery_fault.py

Rough model, not a datasheet model: the transistors are generic parts set to about
the right threshold, resistance and gate charge. Trust the ranking of the options and
the size of the current, not the last digit. Nothing here has been measured.
"""
import os
import re
import subprocess
import tempfile

# (gain, threshold V, on resistance ohm, gate-source F, gate-drain F, breakdown V)
AO3401A = (24, -0.9, 0.03, 645e-12, 75e-12, 33)
BIG_FET = (60, -1.9, 0.008, 2500e-12, 190e-12, 44)   # a typical 40 V part in a DPAK

# Extra PNP that shorts gate to source once the battery terminal falls about 5 V
# below VBAT_P. An idea to check, not part of the board.
CLAMP = """.model QPP PNP(IS=1e-14 BF=180 TF=0.6n TR=60n CJE=10p CJC=5p RB=5)
.model DZ D(IS=1e-12 N=1 BV=4.7 RS=2 CJO=50p)
Q9 g c9 vp QPP
R9 vp c9 10k
R10 c9 k9 1k
DZ9 bf k9 DZ
.ic v(c9)=14.8 v(k9)=14.8
"""


def netlist(fet, r214, r215, c205, battery, extra):
    gain, vto, rds, cgs, cgd, bv = fet
    volts, ohms = {"reversed": (-12.6, 0.045), "shorted": (0, 0.02), "correct": (12.6, 0.045)}[battery]
    return f"""battery fault
VB b0 0 {volts}
RB b0 b1 {ohms}
LB b1 b2 0.8u
SW b2 term ctl 0 SW1
.model SW1 SW(Ron=5m Roff=10Meg Vt=0.5 Vh=0.1)
Vc ctl 0 PULSE(0 1 100u 100n 100n 10 20)
* F201, too slow to open in this time
RF term bf 0.06
Rterm term 0 1Meg
* Q205: drain at the battery, source at VBAT_P
M1 bf g vp vp PF
.model PF PMOS(Level=1 Vto={vto} Kp={gain} RD={rds/2} RS={rds/2} LAMBDA=0.01)
Dbody bf vp DB
.model DB D(IS=1e-9 N=1.1 RS=0.02 TT=30n BV={bv} IBV=1m)
Cgs g vp {cgs}
Cgd g bf {cgd}
R214 vp g {r214}
R215 g q {r215}
Q206 q b 0 QN
.model QN NPN(IS=1e-14 BF=200 TF=0.4n TR=50n CJE=8p CJC=4p)
R216 bf b 100k
R217 b 0 22k
* CN3768 as a 0.48 A source that stops at 14.8 V
Bchg 0 vp I=0.48*(1/(1+exp((v(vp)-14.8)*40)))
* C205 and C204
Cb vp x {c205}
Resr x 0 0.05
Cc vp y 10u
Rc y 0 5m
Rload vp 0 100
{extra}
.ic v(vp)=14.8 v(bf)=14.8 v(term)=14.8 v(g)={14.8*r215/(r214+r215)} v(x)=0 v(y)=0 v(b)=0.65 v(q)=0.05
.options reltol=1e-3 method=gear gmin=1e-10 cshunt=1p
.tran 50n 1.5m 0 50n uic
.control
run
let i=abs(i(VB))
let vds=abs(v(vp)-v(bf))
let p=vds*i
let over=i gt 27
meas tran peak_a MAX i from=100u to=1.5m
meas tran peak_vds MAX vds from=100u to=1.5m
meas tran joules INTEG p from=100u to=1.5m
meas tran over27 INTEG over from=100u to=1.5m
.endc
.end
"""


CASES = [
    ("As drawn: AO3401A, 100k/47k", AO3401A, 100e3, 47e3, "470u", ""),
    ("AO3401A, 10k/10k", AO3401A, 10e3, 10e3, "470u", ""),
    ("Bigger FET, 100k/47k", BIG_FET, 100e3, 47e3, "470u", ""),
    ("Bigger FET, 22k/22k", BIG_FET, 22e3, 22e3, "470u", ""),
    ("Bigger FET, 22k/22k, C205 47u", BIG_FET, 22e3, 22e3, "47u", ""),
    ("Bigger FET + clamp", BIG_FET, 100e3, 47e3, "470u", CLAMP),
    ("Bigger FET + clamp, 47u", BIG_FET, 100e3, 47e3, "47u", CLAMP),
]


def main():
    print(f"{'Circuit':32}{'Battery':10}{'Peak A':>8}{'Over 27 A, us':>15}{'Peak V':>8}{'Heat mJ':>9}")
    failed = False
    for name, fet, r214, r215, c205, extra in CASES:
        for battery in ("reversed", "shorted", "correct"):
            with tempfile.TemporaryDirectory() as d:
                path = os.path.join(d, "t.cir")
                with open(path, "w") as f:
                    f.write(netlist(fet, r214, r215, c205, battery, extra))
                out = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True, timeout=120, cwd=d)
            text = out.stdout + out.stderr
            v = {k: float(x) for k, x in re.findall(r"^(peak_a|peak_vds|joules|over27)\s*=\s*([-+\d.e]+)", text, re.M)}
            if len(v) != 4 or "aborted" in text:
                failed = True
                print(f"{name:32}{battery:10}  simulation did not finish")
                continue
            print(f"{name:32}{battery:10}{v['peak_a']:8.0f}{v['over27']*1e6:15.0f}{v['peak_vds']:8.1f}{v['joules']*1e3:9.1f}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
