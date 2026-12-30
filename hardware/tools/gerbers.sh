#!/bin/sh
# Board files for a direct JLCPCB upload, a backup for the EasyEDA import. Writes ../fab/alarm-gerbers.zip
set -e
cd "$(dirname "$(readlink -f "$0")")"; T=$PWD; H=$(dirname "$T"); D=$(mktemp -d "$T/out/gerber-XXXXXX"); chmod 777 "$D"
CLI="docker exec -w $H kc kicad-cli pcb export"
$CLI gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,F.Paste,Edge.Cuts --subtract-soldermask -o "$D/" alarm.kicad_pcb > /dev/null 2>&1
$CLI drill --format excellon --excellon-units mm --excellon-separate-th -o "$D/" alarm.kicad_pcb > /dev/null 2>&1
(cd "$D" && zip -X -q new.zip alarm-*.g* alarm-*.drl && mv new.zip "$H/fab/alarm-gerbers.zip"); echo "$D"
