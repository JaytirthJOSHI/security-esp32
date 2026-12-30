import sys; from sheets import *
OUTD=sys.argv[1]; DATE='2026-12-30'
sh=[s1(),s2(),s3(),s4(),s5()]
os.makedirs(OUTD,exist_ok=True)
rid=uid('root'); seen={}
for s in sh:
    for c in s.syms:
        assert c.ref not in seen,(c.ref,s.name,seen[c.ref]); seen[c.ref]=s.name
    open(f'{OUTD}/{s.name}.kicad_sch','w').write(s.dump(None,rid,6,DATE))
mm=lambda v:f'{v*U:.2f}'
o=[f'(kicad_sch\n\t(version 20250114)\n\t(generator "eeschema")\n\t(generator_version "9.0")\n\t(uuid "{rid}")\n\t(paper "A4")\n\t(title_block (title "Alarm Rescue Board: overview") (date "{DATE}") (rev "draft 3") (company "Alarm Rescue Board"))\n\t(lib_symbols)']
desc=['Adapter in, 5 V and 10.6 V','Charger, protection, cutoff, test','ESP32 and CC1101 sockets, inputs','Siren and speaker','Reset, strobe, expansion']
for i,s in enumerate(sh):
    x,y=14+54*(i%4),52+27*(i//4); u=uid('sheetsym',s.name)
    o.append(f'\t(sheet (at {mm(x)} {mm(y)}) (size {mm(46)} {mm(18)}) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (stroke (width 0.2) (type solid)) (fill (color 0 0 0 0)) (uuid "{u}") (property "Sheetname" "{s.name}" (at {mm(x)} {mm(y-.6)} 0) (effects (font (size 1.8 1.8) (bold yes)) (justify left bottom))) (property "Sheetfile" "{s.name}.kicad_sch" (at {mm(x)} {mm(y+18.6)} 0) (effects (font (size 1.27 1.27)) (justify left top))) (instances (project "alarm" (path "/{rid}" (page "{i+2}")))))')
    o.append(f'\t(text {q(desc[i])} (exclude_from_sim no) (at {mm(x+1.5)} {mm(y+9)} 0) (effects (font (size 1.27 1.27)) (justify left)) (uuid "{uid("rt",i)}"))')
t='''Alarm Rescue Board: one board in a locked metal box, with battery backup

Wall adapter, 19 to 20 V  ->  VIN  ->  diode  ->  VSYS  ->  5 V  ->  your ESP32 board  ->  3.3 V  ->  radio, inputs
                                          |                              |->  10.6 V  ->  siren, speaker amplifier
                                          |->  charger  ->  12 V lead-acid battery  ->  cutoff  ->  diode  ->  VSYS

Signals join between sheets by global label. The field Assembly says whether a part is surface-mount or through-hole. JLCPCB can solder both.'''
o.append(f'\t(text {q(t)} (exclude_from_sim no) (at {mm(14)} {mm(16)} 0) (effects (font (size 1.8 1.8)) (justify left top)) (uuid "{uid("rt","t")}"))')
o.append('\t(sheet_instances (path "/" (page "1")))\n\t(embedded_fonts no)\n)')
open(f'{OUTD}/alarm.kicad_sch','w').write('\n'.join(o)+'\n')
