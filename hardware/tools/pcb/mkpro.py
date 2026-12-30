import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import json,sys
S=(ROOT+'/')
p=json.load(open(S+'out/alarm.kicad_pro')); 
def nc(n,w,c=0.2,v=0.6,d=0.3,pr=0): return dict(name=n,track_width=w,clearance=c,via_diameter=v,via_drill=d,microvia_diameter=0.3,microvia_drill=0.1,diff_pair_gap=0.25,diff_pair_width=0.2,bus_width=12,wire_width=6,line_style=0,pcb_color='rgba(0, 0, 0, 0.000)',schematic_color='rgba(0, 0, 0, 0.000)',priority=pr)
PW='VIN /power/DC_IN VSYS +5V /power/V5_RAW /battery/BATT_IN /battery/BATT_F /battery/VBAT_P /battery/VBAT_SW /battery/VCHG /battery/CHG_CSP /battery/SW_CHG /battery/LOAD_SW Net-(D201-K) Net-(L201-Pad2) /power/SW_111 /power/SW_121 /sound/SIREN_OUT /extras/STROBE_OUT /extras/VSYS_FUSED +10V6'.split()
MD='+3V3 /brain/3V3_RF'.split(); SP='/sound/OUT_AN /sound/OUT_AP /sound/SPK_N /sound/SPK_P'.split()
cl=[nc('Default',0.25,pr=2147483647),nc('Power',0.8,v=0.8,d=0.4,pr=0),nc('Medium',0.5,v=0.7,d=0.3,pr=1),nc('Speaker',0.3,pr=2)]
p['net_settings']=dict(classes=cl,meta=dict(version=4),net_colors=None,netclass_assignments=None,netclass_patterns=[dict(netclass=c,pattern=n) for c,l in(('Power',PW),('Medium',MD),('Speaker',SP)) for n in l])
b=p.setdefault('board',{}); ds=b.setdefault('design_settings',{})
ds['rules']=dict(min_clearance=0.15,min_track_width=0.2,min_via_diameter=0.5,min_through_hole_diameter=0.3,min_hole_clearance=0.25,min_hole_to_hole=0.25,min_copper_edge_clearance=0.3,min_via_annular_width=0.13,min_connection=0.0,min_silk_clearance=0.0,min_text_height=0.8,min_text_thickness=0.08,use_height_for_length_calcs=True,solder_mask_to_copper_clearance=0.0,min_resolved_spokes=2,min_microvia_diameter=0.2,min_microvia_drill=0.1,max_error=0.005,min_groove_width=0.0)
b.setdefault('layer_presets',[])
json.dump(p,open(sys.argv[1],'w'),indent=2)
