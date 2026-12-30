#!/bin/sh
# One time: start a KiCad 9 container called "kc" that can see the repo, and copy KiCad's symbols here.
set -e
cd "$(dirname "$(readlink -f "$0")")"; REPO=$(git rev-parse --show-toplevel)
docker inspect kc >/dev/null 2>&1 || docker run -d --name kc --user root -v "$REPO:$REPO" kicad/kicad:9.0 sleep infinity
mkdir -p symbols out; docker cp kc:/usr/share/kicad/symbols/. symbols/
cp ../alarm.kicad_pro ../sym-lib-table out/; chmod -R a+rwX symbols out
