#!/bin/bash
# route.sh name passes threads
cd "$(dirname "$(readlink -f "$0")")"
docker run --rm --network none --name fr_$1 -e FREEROUTING__USAGE_AND_DIAGNOSTIC_DATA__DISABLE_ANALYTICS=true -v $PWD:$PWD -v $PWD/fr:/fr:ro -w $PWD eclipse-temurin:25-jre java -Xmx3g -jar /fr/fr.jar --gui.enabled=false -de $1.dsn -do $1.ses -mp $2 -mt 1 -da > $1.log 2>&1
