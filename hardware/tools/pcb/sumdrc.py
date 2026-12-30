import json,collections,sys
d=json.load(open(sys.argv[1]))
for k in('violations','unconnected_items','schematic_parity'):
    print(k,dict(collections.Counter(v['severity']+' '+v['type'] for v in d[k])))
    for v in [v for v in d[k] if v['severity']=='error'][:8]: print('  ',v['type'],v['description'][:120],'|',' ; '.join(i['description'][:70]+str((i['pos']['x'],i['pos']['y'])) for i in v['items']))
