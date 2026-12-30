cd "$(dirname "$(readlink -f "$0")")"/gen && python3 build.py $PWD/../out && cd ../out && ../bin/kicad-cli sch export pdf alarm.kicad_sch -o s.pdf >/dev/null && ../bin/kicad-cli sch export netlist alarm.kicad_sch --format kicadsexpr -o net.net >/dev/null; ../bin/kicad-cli sch erc --severity-all --format json -o erc.json alarm.kicad_sch >/dev/null; python3 - <<'P'
import json,collections
d=json.load(open('erc.json'));c=collections.Counter()
for s in d['sheets']:
    for v in s['violations']:
        c[v['type']]+=1
        if v['type'] not in('endpoint_off_grid',): print(s['path'],v['severity'],v['type'],'|',' ; '.join(i['description']+str(i['pos']) for i in v['items'])[:230])
print(c)
P
