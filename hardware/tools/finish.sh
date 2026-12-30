#!/bin/sh
# From a routed board to every file in the repo. Run after run.sh, check.py and fpcheck.py are clean.
#     sh finish.sh NAME      uses pcb/NAME.kicad_pcb and the router's result pcb/NAME.ses
set -e
cd "$(dirname "$(readlink -f "$0")")"; T=$PWD; H=$(dirname "$T"); N=$1
K="docker exec -w $T/pcb kc"; CLI="docker exec -w $H kc kicad-cli"
$K python3 fin.py $N.kicad_pcb $N.ses $N.1.kicad_pcb
$K python3 fix2.py $N.1.kicad_pcb $N.2.kicad_pcb
$K python3 labels.py $N.2.kicad_pcb $N.3.kicad_pcb
cp out/*.kicad_sch out/Alarm.kicad_sym "$H"/; cp pcb/$N.3.kicad_pcb "$H"/alarm.kicad_pcb; cp pcb/$N.kicad_pro "$H"/alarm.kicad_pro
cp out/s.pdf "$H"/../docs/schematic.pdf
$CLI pcb drc --schematic-parity --severity-all --format json -o $T/out/drc.json alarm.kicad_pcb
docker exec -w "$T" kc python3 jlc/make_order_files.py "$H"/alarm.kicad_pcb out/net.net "$H"/fab
echo "now run: sh easyeda.sh"
