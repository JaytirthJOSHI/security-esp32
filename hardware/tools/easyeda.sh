#!/bin/sh
# The EasyEDA version of the finished board: one flat page, with a name on every net.
set -e
cd "$(dirname "$(readlink -f "$0")")"; T=$PWD; H=$(dirname "$T")
cd eda; cp "$H"/sym-lib-table "$H"/Alarm.kicad_sym "$H"/alarm.kicad_pro .
E="docker exec -w $T/eda kc"
(cd ../gen && python3 flat.py $T/eda); $E kicad-cli sch export netlist alarm.kicad_sch -o net.net; python3 names.py
(cd ../gen && python3 flat.py $T/eda $T/eda/names.json); $E kicad-cli sch export netlist alarm.kicad_sch -o net.net
$E python3 pcb.py; python3 ../pcb/uniq.py; $E kicad-cli sch export netlist alarm.kicad_sch -o net.net; python3 ../pcb/verify.py
rm -f "$H"/easyeda/alarm-easyeda.zip; zip -X -q "$H"/easyeda/alarm-easyeda.zip Alarm.kicad_sym alarm.kicad_pcb alarm.kicad_pro alarm.kicad_sch sym-lib-table
