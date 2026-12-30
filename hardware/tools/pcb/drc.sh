cd "$(dirname "$(readlink -f "$0")")"; docker exec -w $PWD kc kicad-cli pcb drc --severity-all --format json -o $1.drc.json $1.kicad_pcb | tail -3; python3 - $1 <<'P'
import json,sys,collections
d=json.load(open(sys.argv[1]+'.drc.json')); c=collections.Counter((v['severity'],v['type']) for v in d['violations']); print(c,'unconnected',len(d['unconnected_items']))
n=collections.Counter()
for v in d['violations']+d['unconnected_items']:
    n[v['type']]+=1
    if n[v['type']]<=5 and v['type'] not in('silk_overlap','silk_over_copper','lib_footprint_issues','lib_footprint_mismatch'): print(v['severity'],v['type'],v['description'][:110],'|',' ; '.join(i['description'][:60]+str((i['pos']['x'],i['pos']['y'])) for i in v['items']))
P
