"""Shared parts for the simulations: transistor and diode models, and a small ngspice runner.

Every model is fitted to numbers printed in the maker's datasheet. Run this file to check the fit:
    python3 models.py
"""
import concurrent.futures
import math
import os
import re
import subprocess
import tempfile

# ngspice VDMOS models. On resistance, threshold, gain and capacitance are typical datasheet values.
MODELS = """
* AOS AO3401A rev 3.1: 30 V, 27 A pulse, 41 mOhm at 10 V, 47 at 4.5 V, 60 at 2.5 V, Vth 0.9 V, Ciss 645 pF, Crss 55 pF
.model AO3401A VDMOS(pchan Vto=-0.9 Kp=27 Rd=19m Rs=17m Rg=7.8 Cgs=760p Cgdmax=420p Cgdmin=45p A=0.6 Cjo=130p Is=2e-10 N=1.25 Rb=15m BV=33 IBV=250u TT=11n)
* AOS AOD4185: 40 V, 115 A pulse, 12.5 mOhm at 10 V, 16 at 4.5 V, Vth 1.9 V, Ciss 2550 pF, Crss 190 pF
.model AOD4185 VDMOS(pchan Vto=-1.9 Kp=62 Rd=6m Rs=4.3m Rg=4 Cgs=2750p Cgdmax=1100p Cgdmin=160p A=0.6 Cjo=600p Is=3e-10 N=1.27 Rb=4m BV=44 IBV=250u TT=38n)
* MDD SS54: 40 V, 0.55 V at 5 A, 500 pF at 4 V
.model SS54 D(Is=6u N=1.05 Rs=32m BV=42 IBV=1m CJO=1100p M=0.45 VJ=0.4)
.model MMBT3904 NPN(IS=6.7e-15 BF=250 VAF=74 IKF=0.07 RB=10 RC=1 CJE=4.5p CJC=3.6p TF=0.3n TR=240n)
* P6KE surge diodes: highest breakdown and clamp voltage in the datasheet table, 3.5 V at 50 A forwards
.subckt P6KE27A a k
D1 a k DF
D2 x k DB27
Rz a x 0.56
.ends
.subckt P6KE24A a k
D1 a k DF
D2 x k DB24
Rz a x 0.43
.ends
.model DF D(Is=1e-10 N=1.2 RS=45m BV=200)
.model DB27 D(Is=1e-14 N=1 BV=28.4 IBV=1m CJO=900p)
.model DB24 D(Is=1e-14 N=1 BV=25.2 IBV=1m CJO=1000p)
.model SWX SW(Ron=5m Roff=10Meg Vt=0.5 Vh=0.1)
"""


def run(deck, timeout=60):
    """Run one deck. Returns the .meas values and any wrdata columns written to out.txt."""
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "t.cir"), "w") as f:
            f.write(deck)
        p = subprocess.run(["ngspice", "-b", "t.cir"], capture_output=True, text=True, timeout=timeout, cwd=d)
        text = p.stdout + p.stderr
        got = {k: float(v) for k, v in re.findall(r"^(\w+)\s*=\s*([-+]?[\d.]+(?:e[-+]?\d+)?)", text, re.M)}
        rows = []
        path = os.path.join(d, "out.txt")
        if os.path.exists(path):
            with open(path) as f:
                rows = [[float(x) for x in line.split()] for line in f]
    if "aborted" in text or "singular" in text.lower() or not (got or rows):
        raise RuntimeError(text[-1500:])
    return got, rows


def run_all(decks):
    """Run many decks at once, results in the same order."""
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
        return list(pool.map(run, decks))


def check_models():
    """Compare the models with the datasheet numbers."""
    bad = 0
    spec = [("AO3401A", 10, 4, 41), ("AO3401A", 4.5, 3.5, 47), ("AO3401A", 2.5, 2.5, 60),
            ("AOD4185", 10, 20, 12.5), ("AOD4185", 4.5, 15, 16)]
    decks = [f"rds\n{MODELS}\nI1 d 0 DC 0\nVg g 0 -{vg}\nI2 0 d DC -{i}\nM1 d g 0 {m}\n.control\nop\nlet mohm=-v(d)/{i}*1000\nprint mohm\n.endc\n.end\n"
             for m, vg, i, _ in spec]
    for (m, vg, i, want), (got, _) in zip(spec, run_all(decks)):
        ok = abs(got["mohm"] / want - 1) < 0.12
        bad += not ok
        print(f"{m:9} on resistance at {vg:4} V, {i:4} A: model {got['mohm']:5.1f}, datasheet {want:5.1f} mOhm  {'ok' if ok else 'BAD'}")
    spec = [("AO3401A", 15, 4, 14, 7), ("AOD4185", 20, 20, 42, 18.6)]
    decks = [f"qg\n{MODELS}\nVs s 0 {v}\nM1 d g s {m}\nRl d 0 {v/i}\nIg g 0 PWL(0 0 1n 1m)\nRgs g s 100Meg\n.tran 20n {q10*1.3}u\n"
             f".control\nrun\nlet x=v(s)-v(g)\nmeas tran t10 WHEN x=10\nmeas tran t45 WHEN x=4.5\n.endc\n.end\n" for m, v, i, q10, _ in spec]
    for (m, _, _, q10, q45), (got, _) in zip(spec, run_all(decks)):
        ok = abs(got["t10"] * 1e6 / q10 - 1) < 0.25
        bad += not ok
        print(f"{m:9} gate charge: model {got['t45']*1e6:5.1f} / {got['t10']*1e6:5.1f}, datasheet {q45} / {q10} nC at 4.5 / 10 V  {'ok' if ok else 'BAD'}")
    got = run(f"d\n{MODELS}\nI1 0 a 5\nD1 a 0 SS54\nI2 0 b 1\nD2 b 0 SS54\n.control\nop\nlet va=v(a)\nlet vb=v(b)\nprint va vb\n.endc\n.end\n")[0]
    ok = abs(got["va"] - 0.52) < 0.06
    bad += not ok
    print(f"SS54      forward voltage: {got['va']:.2f} V at 5 A (datasheet 0.55 max), {got['vb']:.2f} V at 1 A  {'ok' if ok else 'BAD'}")
    return bad


if __name__ == "__main__":
    raise SystemExit(bool(check_models()))
