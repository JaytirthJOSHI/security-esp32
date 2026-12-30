import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# writes symbols/Alarm.kicad_sym : CN3768 and the two header rows of a 30-pin ESP32 DevKit V1 board
U=1.27
def pin(n,nm,t,x,y,r): return f'\t\t\t(pin {t} line (at {x*U:.2f} {-y*U:.2f} {r}) (length 2.54) (name "{nm}" (effects (font (size 1.27 1.27)))) (number "{n}" (effects (font (size 1.27 1.27)))))'
def sym(name,ref,desc,fp,x1,y1,x2,y2,pins):
    pr=lambda k,v,x,y,h='':f'\t\t(property "{k}" "{v}" (at {x*U:.2f} {-y*U:.2f} 0) (effects (font (size 1.27 1.27)){h}))'
    return '\n'.join([f'\t(symbol "{name}" (exclude_from_sim no) (in_bom yes) (on_board yes)',pr('Reference',ref,x1,y1-3),pr('Value',name,x1,y1-1),pr('Footprint',fp,0,0,' (hide yes)'),pr('Datasheet','~',0,0,' (hide yes)'),pr('Description',desc,0,0,' (hide yes)'),
     f'\t\t(symbol "{name}_0_1" (rectangle (start {x1*U:.2f} {-y1*U:.2f}) (end {x2*U:.2f} {-y2*U:.2f}) (stroke (width 0.254) (type default)) (fill (type background))))',f'\t\t(symbol "{name}_1_1"',*[pin(*p) for p in pins],'\t\t)','\t)'])
o=['(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor") (generator_version "9.0")']
o.append(sym('CN3768','U','12 V lead-acid charger, 14.8 V / 13.55 V','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',-8,-8,8,8,
 [(7,'VCC','power_in',-10,-4,0),(3,'~{CHRG}','open_collector',-10,4,0),(1,'VG','passive',-4,-10,270),(8,'DRV','output',4,-10,270),(6,'CSP','input',10,-2,180),(5,'BAT','input',10,2,180),(4,'COM','passive',10,6,180),(2,'GND','power_in',0,10,90)]))
J2=['EN','IO36/VP','IO39/VN','IO34','IO35','IO32','IO33','IO25','IO26','IO27','IO14','IO12','IO13','GND','VIN']
J3=['IO23','IO22','IO1/TX0','IO3/RX0','IO21','IO19','IO18','IO5','IO17/TX2','IO16/RX2','IO4','IO2','IO15','GND','3V3']
def ty(n): return {'3V3':'power_out','GND':'power_in','VIN':'power_in','EN':'input'}.get(n,'input' if n in('IO36/VP','IO39/VN','IO34','IO35') else 'bidirectional')
SK='Connector_PinSocket_2.54mm:PinSocket_1x15_P2.54mm_Vertical'
o.append(sym('ESP32_DevKitV1_Left','J','30-pin ESP32 DevKit V1, left row, antenna end up',SK,-6,-16,8,16,[(i+1,n,ty(n),10,-14+2*i,180) for i,n in enumerate(J2)]))
o.append(sym('ESP32_DevKitV1_Right','J','30-pin ESP32 DevKit V1, right row, antenna end up',SK,-8,-16,6,16,[(i+1,n,ty(n),-10,-14+2*i,0) for i,n in enumerate(J3)]))
o.append(')')
open((ROOT+'/symbols/Alarm.kicad_sym'),'w').write('\n'.join(o)+'\n')
