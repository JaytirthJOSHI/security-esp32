from k import *; from parts import *
IN,OUT,BI='input','output','bidirectional'
def buck(s,x,y,n,rtop,cff,cn,net,ncout,rbot='18k'):
    "AP63200 step-down. n = ref hundreds, cn = first capacitor number"
    c=lambda i:f'C{cn+i}'
    s.pwr('VSYS',x,y-2); s.wire((x,y-2),(x,y),(x+32,y))
    C(s,c(0),'10uF/50V',x+8,y+8); s.wire((x+8,y),(x+8,y+5)); s.pwr('GND',x+8,y+11)
    C(s,c(1),'100nF/50V',x+19,y+8); s.wire((x+19,y),(x+19,y+5)); s.pwr('GND',x+19,y+11)
    s.place('Regulator_Switching:AP63200WU',f'U{n}','AP63200WU',x+40,y+2,lcsc='C2071868',mpn='AP63200WU-7',rp=(x+36,y-3.5),vp=(x+44,y-3.5))
    s.wire((x+30,y),(x+30,y+4),(x+32,y+4)); s.pwr('GND',x+40,y+8)
    s.wire((x+48,y),(x+62,y)); s.label(f'SW_{n}',x+50,y); s.wire((x+48,y+2),(x+54,y+2),(x+54,y+4)); C(s,c(2),'100nF/50V',x+54,y+7,rp=(x+55.5,y+5.8),vp=(x+55.5,y+8.2),just='left'); s.wire((x+54,y+10),(x+61,y+10),(x+61,y))
    L(s,f'L{n}','10uH',x+65,y); s.wire((x+68,y),(x+80+12*ncout+10,y)); s.label(net,x+69,y) if net else None
    s.wire((x+48,y+4),(x+50,y+4),(x+50,y+18),(x+78,y+18),(x+90,y+18)); s.label(f'FB_{n}',x+58,y+18)
    R(s,f'R{n}',rtop,x+78,y+11); s.wire((x+78,y),(x+78,y+8)); s.wire((x+78,y+14),(x+78,y+18),(x+78,y+21)); R(s,f'R{n+1}',rbot,x+78,y+24); s.pwr('GND',x+78,y+27)
    C(s,c(3),cff,x+90,y+11); s.wire((x+90,y),(x+90,y+8)); s.wire((x+90,y+14),(x+90,y+18))
    for i in range(ncout): X=x+103+12*i-1; C(s,c(4+i),'22uF/25V',X,y+8); s.wire((X,y),(X,y+5)); s.pwr('GND',X,y+11)
    e=x+80+12*ncout+10; s.wire((e,y),(e+16,y)); s.pwr('FLAG',e+4,y); return e+16
def s1():
    s=Sheet('power','1. Power in, 5 V and 10.6 V supplies',1)
    s.box(10,12,318,72,'A. Wall adapter in, 19 to 20 V DC, 2 A. NOT 24 V. The adapter stays OUTSIDE the box.')
    y=36; TERM(s,2,'J101','DC IN + / -',26,y); s.wire((30,y),(46,y)); s.wire((30,y+2),(34,y+2),(34,60)); s.pwr('GND',34,60)
    for i in(0,1): s.place('Mechanical:MountingHole',f'H{5+i}','ZIP TIE',18+10*i,48,fp='MountingHole:MountingHole_3.2mm_M3',rp=(18+10*i,44),vp=(18+10*i,52))
    s.label('DC_IN',41,y); PTC(s,'F101',49,y); s.wire((52,y),(157,y))
    TVS(s,'D101',62,y+8); s.wire((62,y),(62,y+5)); s.pwr('GND',62,y+11)
    CP(s,'C101',82,y+8); s.wire((82,y),(82,y+5)); s.pwr('GND',82,y+11); C(s,'C102','10uF/50V',98,y+8); s.wire((98,y),(98,y+5)); s.pwr('GND',98,y+11)
    R(s,'R101','100k',114,y+6); s.wire((114,y),(114,y+3)); s.wire((114,y+9),(114,y+15)); R(s,'R102','10k',114,y+18); s.pwr('GND',114,y+21); s.wire((114,y+12),(138,y+12)); C(s,'C103','100nF/50V',126,y+18); s.wire((126,y+12),(126,y+15)); s.pwr('GND',126,y+21); s.glabel('VIN_SENSE',138,y+12,0,OUT)
    s.wire((146,y),(146,26)); s.glabel('VIN',146,26,90,OUT); s.pwr('FLAG',134,y); s.tp('TP101','VIN',104,y)
    SCH(s,'D102',160,y,180); s.wire((163,y),(212,y)); CP(s,'C104',174,y+8); s.wire((174,y),(174,y+5)); s.pwr('GND',174,y+11); C(s,'C105','10uF/50V',190,y+8); s.wire((190,y),(190,y+5)); s.pwr('GND',190,y+11)
    s.pwr('FLAG',180,y); s.tp('TP102','VSYS',200,y); s.pwr('VSYS',212,y); s.pwr('FLAG',22,68); s.wire((22,68),(26,68)); s.pwr('GND',26,68)
    s.text(222,20,'''VSYS is the main rail. Whichever is higher feeds it:
   wall:      VIN - 0.4 V (D102)
   battery:   VBAT - 0.4 V (D206, sheet 2)
A 19 V adapter is always above the battery, so the battery
rests on wall power and takes over with no switching.

Measured by the ESP32:  20 V x 10 / 110 = 1.82 V.
Wall power counts as ON only above 16 V. On battery, diode
leakage can leave up to the battery voltage on VIN.
20 V is the highest adapter allowed. D101 starts to conduct
at 22.8 to 25.2 V, so a 24 V adapter would overheat it.
H5 and H6: put a zip tie through them, around the cable.''',1.45)
    s.box(10,78,318,128,'B. 5.2 V for the ESP32 board'); e=buck(s,18,92,111,'150k','100pF',111,'V5_RAW',2,'27k')
    SCH(s,'D103',e+3,92,180); s.wire((e+6,92),(e+28,92)); s.tp('TP103','+5V',e+18,92); s.pwr('+5V',e+28,92); s.wire((e+28,92),(e+36,92),(e+36,97)); R(s,'R104','1k',e+36,100); s.wire((e+36,103),(e+36,107)); LEDG(s,'D104','5V POWER',e+36,110); s.pwr('GND',e+36,113); s.pwr('FLAG',e+12,92)
    s.text(212,102,'''Vout = 0.8 V x (1 + 150k / 27k) = 5.24 V, minus D103 = 4.9 V.
D103 stops USB power on the ESP32 board from feeding back
into this board, so both can be plugged in together.
D104 is lit whenever 5 V is there. The ESP32 has no say in it:
lit but no response = frozen. Dark = no power.''',1.45)
    s.box(10,134,318,184,'C. 10.6 V for siren, strobe and speaker'); e=buck(s,18,148,121,'220k','47pF',121,None,3)
    s.wire((e,148),(e+6,148)); s.pwr('+10V6',e+6,148); s.tp('TP104','+10V6',e-6,148)
    s.text(236,158,'''Vout = 0.8 V x (1 + 220k / 18k) = 10.6 V.
Three jobs:
 1. The siren is a 6 to 12 V part. It never sees more.
 2. Speaker: 10.6 x 0.97 V peak into 16 ohm = 3.3 W at most.
 3. A shorted siren wire makes U121 pulse on and off (hiccup).
    The ESP32 supply is separate and keeps running.''',1.45)
    s.box(10,190,232,222,'Mounting')
    for i in range(4): s.place('Mechanical:MountingHole',f'H{i+1}','M3',24+18*i,204,fp='MountingHole:MountingHole_3.2mm_M3',rp=(24+18*i,200),vp=(24+18*i,208))
    s.place('Mechanical:MountingHole','H7','BOX SCREW',98,204,fp='MountingHole:MountingHole_4.3mm_M4',rp=(98,200),vp=(98,208))
    s.text(114,197,'''H1 to H4: M3, no copper contact. Use 12 mm standoffs, 8 mm at the very
least, so no solder joint can touch the metal box.
H7: 4.3 mm, for the screw spot in the box's back wall.''',1.45)
    return s
def s2():
    s=Sheet('battery','2. Charger, battery protection, cutoff, load test',2)
    s.box(10,12,212,112,'A. Charger: 14.8 V, then 13.55 V float, 0.48 A   (CN3768)')
    y=34; s.glabel('VIN',18,y,180,IN); s.wire((18,y),(22,y)); SCH(s,'D201',25,y,180); s.wire((28,y),(36,y)); s.pwr('FLAG',34,y)
    FETP(s,'Q201',40,y+2,90,'y',rp=(43,y-4.6),vp=(43,y-3)); R(s,'R201','47k',32,y+8); s.wire((32,y),(32,y+5)); s.wire((32,y+11),(32,y+14),(40,y+14)); s.wire((40,y+6),(40,y+16)); R(s,'R202','100k',40,y+19); s.wire((40,y+22),(40,y+26))
    NFET(s,'Q202',38,y+30); s.pwr('GND',40,y+34); s.wire((20,y+30),(34,y+30)); s.glabel('CHG_EN',20,y+30,180,IN); R(s,'R203','10k',28,y+24); s.pwr('+3V3',28,y+21); s.wire((28,y+27),(28,y+30))
    s.wire((44,y),(102,y)); s.label('VCHG',46,y); s.pwr('FLAG',60,y)
    C(s,'C201','10uF/50V',54,y+8); s.wire((54,y),(54,y+5)); s.pwr('GND',54,y+11)
    R(s,'R204','10k',66,y+8); s.wire((66,y),(66,y+5)); LED(s,'D202','CHARGING',66,y+16); s.wire((66,y+11),(66,y+13)); s.wire((66,y+19),(66,y+32),(82,y+32))
    s.place('Alarm:CN3768','U201','CN3768',92,y+28,lcsc='C133398',mpn='CN3768',rp=(94,y+38.5),vp=(94,y+40.2),just='left'); s.wire((82,y+24),(76,y+24),(76,y)); s.pwr('GND',92,y+38)
    C(s,'C202','100nF/50V',88,y+9,rp=(81.5,y+8),vp=(78,y+11),just='left'); s.wire((88,y),(88,y+6)); s.wire((88,y+12),(88,y+18))
    FETP(s,'Q203',106,y+2,90,'y',rp=(107,y-4.6),vp=(107,y-3)); s.wire((96,y+18),(96,y+12),(106,y+12),(106,y+6)); s.label('CHG_DRV',97,y+12)
    s.wire((110,y),(127,y)); s.label('SW_CHG',111,y); SCH(s,'D203',118,y+8,270); s.wire((118,y),(118,y+5)); s.pwr('GND',118,y+11)
    L(s,'L201','47uH',130,y); s.wire((133,y),(137,y)); L(s,'L202','47uH',140,y); s.wire((143,y),(150,y)); s.label('CHG_CSP',144,y)
    for i in range(4):
        Y=y+9*i; R(s,f'R{205+i}','1R',156,Y,h=True,fp=R12,lcsc='C17928',mpn='1206W4F100KT5E'); s.wire((150,Y),(153,Y)); s.wire((159,Y),(162,Y))
    s.wire((150,y),(150,y+27)); s.wire((162,y),(162,y+27)); s.wire((162,y),(204,y)); s.label('VBAT_P',204,y)
    s.wire((102,y+26),(105,y+26)); R(s,'R227','330R',108,y+26,h=True,rp=(108,y+23),vp=(108,y+24.4)); s.wire((111,y+26),(114,y+26)); s.label('CHG_CSP',114,y+26)
    s.wire((102,y+30),(105,y+30)); R(s,'R226','330R',108,y+30,h=True,rp=(108,y+31.8),vp=(108,y+33.2)); s.wire((111,y+30),(114,y+30)); s.label('VBAT_P',114,y+30)
    s.wire((102,y+34),(122,y+34)); R(s,'R209','120R',122,y+37); s.wire((122,y+40),(122,y+42)); C(s,'C203','220nF/25V',122,y+45); s.pwr('GND',122,y+48)
    C(s,'C204','10uF/50V',174,y+8); s.wire((174,y),(174,y+5)); s.pwr('GND',174,y+11); CP47(s,'C205',188,y+8); s.wire((188,y),(188,y+5)); s.pwr('GND',188,y+11)
    SCH(s,'D207',200,y+8,270); s.wire((200,y),(200,y+5)); s.pwr('GND',200,y+11)
    s.text(138,72,'''Current = 0.12 V / 0.25 ohm = 0.48 A.
L201 + L202 = 94 uH: ripple = 13.5 x (1 - 13.5/20)
/ (300 kHz x 94 uH) = 0.16 A.
A flat battery first gets a gentle 0.08 A until it is
above 11.1 V. D201 stops the battery feeding VIN.
D203 and D201: 5 A, 40 V Schottky.
If the battery is connected backwards, D207 holds VBAT_P near
-3 V and R226, R227 keep the current into U201 under 8 mA.''',1.45)
    s.text(14,88,'''CHG_EN is pulled HIGH by R203, so charging runs even with
a blank or crashed ESP32. R203 is fed by the ESP32 board's
3.3 V, so with that board UNPLUGGED nothing charges.
The ESP32 pulls CHG_EN low to stop charging for a test.
Q201 gate: 20 V x 47 / 147 = 6.4 V (its limit is 12 V).
Each restart of the charger runs one 14.8 V top-up, so
test the battery about once a week, not every hour.''',1.45)
    s.box(216,12,319,112,'B. Battery test and voltage sense')
    s.label('VBAT_P',232,26); s.wire((232,26),(232,31)); R(s,'R210','100k',232,34); s.wire((232,37),(232,45)); R(s,'R211','18k',232,48); s.pwr('GND',232,51); s.wire((232,41),(258,41)); C(s,'C206','100nF/50V',246,48); s.wire((246,41),(246,45)); s.pwr('GND',246,51); s.glabel('VBAT_SENSE',258,41,0,OUT)
    s.label('VBAT_P',290,26); s.wire((290,26),(290,28),(290,31)); [R(s,q,'100R 5W',X,34,fp='Resistor_THT:R_Axial_DIN0617_L17.0mm_D6.0mm_P25.40mm_Horizontal',lcsc='C22957430',mpn='KNP5WSJT-73-100R') for q,X in(('R212',290),('R225',302))]; s.wire((290,28),(302,28),(302,31)); s.wire((290,37),(290,39),(290,52)); s.wire((302,37),(302,39),(290,39)); s.label('LOAD_SW',290,44); NFET(s,'Q204',288,56); s.pwr('GND',290,60); s.wire((258,56),(284,56)); s.glabel('LOAD_TEST',258,56,180,IN); R(s,'R213','10k',274,62); s.wire((274,56),(274,59)); s.pwr('GND',274,65)
    s.text(220,74,'''Sense: 14.8 V x 18 / 118 = 2.26 V, inside the ESP32's good ADC range.

Load test: ESP32 sets CHG_EN low, then LOAD_TEST high.
 R212 and R225 draw 12.5 / 50 = 0.25 A. Watch the voltage:
   falls to near zero      = battery missing or fuse blown
   sags below about 11.8 V = weak battery, replace it
 Then LOAD_TEST low, CHG_EN high.

Each resistor makes 2.2 W at most and is a 5 W part, so a crashed
ESP32 that leaves them on cannot burn them. R213 holds them off
in reset. Mount both a few mm above the board. They get hot.''',1.45)
    s.box(10,118,232,186,'C. Battery fuse, reverse and short protection, low-voltage cutoff')
    s.ox=3; y=132
    TERM(s,2,'J201','BATTERY + / -',20,y); s.wire((24,y+2),(27,y+2),(27,y+6)); s.pwr('GND',27,y+6)
    s.wire((24,y),(31,y)); PTC(s,'F201',34,y); s.wire((37,y),(60,y)); s.label('BATT_F',41,y); s.label('BATT_IN',25,y)
    FETBIG(s,'Q205',64,y+2,90,rp=(64,y-4.6),vp=(64,y-3)); s.wire((68,y),(104,y))
    R(s,'R214','10k',76,y+8); s.wire((76,y),(76,y+5)); s.wire((76,y+11),(64,y+11)); s.wire((64,y+6),(64,y+13)); R(s,'R215','10k',64,y+16); s.wire((64,y+19),(64,y+21)); NPN(s,'Q206',62,y+25); s.pwr('GND',64,y+29)
    R(s,'R216','100k',48,y+8); s.wire((48,y),(48,y+5)); s.wire((48,y+11),(48,y+30)); s.wire((48,y+25),(58,y+25)); R(s,'R217','22k',48,y+33); s.pwr('GND',48,y+36)
    s.label('VBAT_P',69,y); s.pwr('FLAG',96,y); s.tp('TP201','VBAT_P',80,y)
    FETBIG(s,'Q207',108,y+2,90,'y',rp=(108,y-4.6),vp=(108,y-3)); s.wire((112,y),(153,y)); s.label('VBAT_SW',114,y)
    R(s,'R218','100k',86,y+8); s.wire((86,y),(86,y+5)); s.wire((86,y+11),(86,y+14)); s.label('LVD_G',86,y+14,270)
    R(s,'R219','39k',94,y+8); s.wire((94,y),(94,y+5)); s.wire((94,y+11),(94,y+20),(94,y+27)); R(s,'R220','10k',94,y+30); s.pwr('GND',94,y+33); s.wire((78,y+20),(94,y+20),(100,y+20)); C(s,'C207','1uF/50V',78,y+30); s.wire((78,y+27),(78,y+20)); s.pwr('GND',78,y+33); s.label('LVD_REF',80,y+20)
    R(s,'R221','4.7k',102,y+8); s.wire((102,y),(102,y+5)); s.wire((102,y+11),(102,y+18)); s.label('LVD_K',102,y+17); s.place('Reference_Voltage:TL432DBZ','U202','CJ431',102,y+20,90,lcsc='C3113',mpn='CJ431',rp=(105,y+19.6),vp=(105,y+21.4),just='left'); s.pwr('GND',102,y+22)
    s.wire((102,y+13),(107,y+13)); R(s,'R222','47k',110,y+13,h=True); s.wire((113,y+13),(116,y+13),(116,y+6),(108,y+6)); s.label('LVD_G',116,y+10)
    R(s,'R223','200k',130,y+8); s.wire((130,y),(130,y+5)); s.wire((130,y+11),(130,y+14)); s.label('LVD_REF',130,y+14)
    R(s,'R224','10k',142,y+8); s.wire((142,y),(142,y+5)); s.pwr('GND',142,y+11)
    SCH(s,'D206',156,y,180); s.wire((159,y),(166,y)); s.pwr('VSYS',166,y)
    s.text(126,154,'''Q205 only turns on when the battery terminal is above about
0.65 x 122 / 22 = 3.6 V. Reversed, shorted or missing: it stays off.
R214 and R215 are low on purpose: they turn Q205 off fast enough
to survive a battery connected backwards. See hardware/sim.

Cutoff, Q207 off:  2.5 x (1 + (39k || 200k) / 10k) = 10.7 V
Back on:           2.5 x (1 + 39k / 10k + 39k / 200k) = 12.7 V
Q207 is a big transistor so that it survives a short on VSYS.
After a cutoff the board restarts BY ITSELF when wall power
returns (D102 on sheet 1). It does not need the battery first.
U202 is a CJ431: pin 1 REF, 2 cathode, 3 anode. A TI TL431
in the same package has pins 1 and 2 swapped. Do not mix them.''',1.45)
    s.ox=0; s.box(236,118,319,186,'Battery safety')
    s.text(240,126,'''12 V sealed lead-acid ONLY. Never lithium.

Put a 5 A blade fuse in a holder in the red
battery wire, within 15 cm of the battery.
F201 is a second line of defence, not the
main fuse: it can only break 40 A and a
battery can deliver hundreds.

Cover both battery terminals. Bare tabs
touching the metal box can start a fire.
Leave the vent holes open: lead-acid
batteries can give off hydrogen.''',1.45)
    return s
def inch(s,x,y,n,src,dst):
    s.label(src,x,y); s.wire((x,y),(x+20,y)); s.pwr('+3V3',x+12,y-9); R(s,f'R{n}','4.7k',x+12,y-6); s.wire((x+12,y-3),(x+12,y))
    R(s,f'R{n+1}','10k',x+23,y,h=True); s.wire((x+26,y),(x+66,y)); BAV(s,f'D{n}',x+38,y-8); s.wire((x+38,y-4),(x+38,y)); s.wire((x+32,y-8),(x+29,y-8),(x+29,y-7)); s.pwr('GND',x+29,y-7); s.wire((x+44,y-8),(x+47,y-8)); s.pwr('+3V3',x+47,y-8)
    C(s,f'C{n}','100nF/50V',x+54,y+6); s.wire((x+54,y),(x+54,y+3)); s.pwr('GND',x+54,y+9); s.glabel(dst,x+66,y,0,OUT)
def s3():
    s=Sheet('brain','3. ESP32 board, CC1101 radio, inputs',3)
    s.box(10,12,206,108,'A. Sockets for your ESP32 board (30-pin "DevKit V1" layout, 15 per side)')
    a=s.place('Alarm:ESP32_DevKitV1_Left','J301','ESP32 left row',60,54,lcsc='C2932676',mpn='KH-2.54FH-1X15P-H8.5',rp=(56,36),vp=(56,71.5)).p
    b=s.place('Alarm:ESP32_DevKitV1_Right','J302','ESP32 right row',144,54,lcsc='C2932676',mpn='KH-2.54FH-1X15P-H8.5',rp=(150,36),vp=(150,71.5)).p
    A={1:('ESP_EN',BI),2:('IN1',IN),3:('TAMPER',IN),4:('VIN_SENSE',IN),5:('VBAT_SENSE',IN),6:('AMP_PDN',OUT),7:('CHG_EN',OUT),8:('EXP_IO25',BI),9:('CC_GDO0',IN),10:('CC_CS',OUT),11:('I2S_BCLK',OUT),12:('WDT_DONE',OUT),13:('SIREN_EN',OUT)}
    B={1:('CC_MOSI',OUT),2:('I2C_SCL',OUT),5:('I2C_SDA',BI),6:('CC_MISO',IN),7:('CC_SCK',OUT),8:('STROBE_N',OUT),9:('I2S_LRCLK',OUT),10:('I2S_DOUT',OUT),11:('LOAD_TEST',OUT),12:('LED_STATUS',OUT),13:('EXP_IO15',BI)}
    for d,p,g in((1,a,A),(-1,b,B)):
        for i in range(1,16):
            X,Y=p[str(i)]
            if i in g: s.wire((X,Y),(X+6*d,Y)); s.glabel(g[i][0],X+6*d,Y,0 if d>0 else 180,g[i][1])
            elif i in(14,15): pass
            else: s.nc(X,Y)
    for p,d,net in((a,1,'+5V'),(b,-1,'+3V3')):
        X,Y=p['14']; s.wire((X,Y),(X+30*d,Y),(X+30*d,Y+3)); s.pwr('GND',X+30*d,Y+3)
        X,Y=p['15']; s.wire((X,Y),(X+4*d,Y),(X+4*d,Y+10),(X+22*d,Y+10),(X+22*d,Y+7)); s.pwr(net,X+22*d,Y+7)
    s.tp('TP301','+3V3',122,78)
    s.text(14,86,'''Fits a 30-pin ESP32 DevKit V1 board: 15 pins per side, antenna end at the TOP of both rows. A 38-pin board does NOT fit.
[VERIFY] Compare the names printed on your board with both rows. Two boards that look the same can have different pin orders.
[VERIFY] Row gap: 25.4 mm expected, worked out from the seller\'s photo. Measure it, centre to centre. Keep copper away from the ESP32's printed antenna.
Radio pins: SCK, MISO and MOSI (GPIO18, 19, 23) match the radio box in use. CS (27) and GDO0 (26) do NOT: that box uses 5 and 4, and GDO2 on 21.
VP is GPIO36, VN is GPIO39, TX2 is GPIO17, RX2 is GPIO16. GPIO12 must be low at start-up: R342 on sheet 5 does that.
SIREN_EN is GPIO13. It floats during reset, then the chip pulls it low. R404 on sheet 4 holds the siren off in both cases.
The +3V3 rail comes FROM the ESP32 board. This board only supplies its VIN pin, with about 4.9 V.''',1.45)
    s.box(212,12,319,108,'B. CC1101 socket (345 MHz).  3.3 V ONLY')
    s.pwr('+3V3',220,26); s.wire((220,26),(220,28),(226,28)); BEAD(s,'FB301',229,28); s.wire((232,28),(286,28)); s.label('3V3_RF',234,28); s.pwr('FLAG',242,28)
    C(s,'C301','10uF/25V',246,36); s.wire((246,28),(246,33)); s.pwr('GND',246,39); C(s,'C302','100nF/50V',228,36); s.wire((236,28),(236,33),(228,33)); s.pwr('GND',228,39)
    h=s.place('Connector_Generic:Conn_02x04_Odd_Even','J303','CC1101',272,50,fp='Connector_PinHeader_2.54mm:PinHeader_2x04_P2.54mm_Vertical',lcsc='C55160383',mpn='KH-2.54FH-2X4P-H5.0',rp=(273,43.5),vp=(273,45)).p
    X,Y=h['1']; s.wire((X,Y),(X-6,Y),(X-6,Y-4)); s.pwr('GND',X-6,Y-4,180)
    X,Y=h['2']; s.wire((286,28),(286,Y),(X,Y))
    for pin,l,sh in(('3','CC_GDO0',OUT),('5','CC_SCK',IN),('7','CC_MISO',OUT)): X,Y=h[pin]; s.wire((X,Y),(X-10,Y)); s.glabel(l,X-10,Y,180,sh)
    for pin,l,sh in(('4','CC_CS',IN),('6','CC_MOSI',IN),('8','CC_GDO2',OUT)): X,Y=h[pin]; s.wire((X,Y),(X+10,Y)); s.glabel(l,X+10,Y,0,sh)
    s.text(216,64,'''1 GND  2 VCC  3 GDO0  4 CSN  5 SCK  6 MOSI  7 MISO  8 GDO2
This is the order on the tested blue "433M V2.0" module.
CC_GDO2 is not used by our program. It ends at JP302, sheet 5.
Put it on the RIGHT edge of the board, SMA connector pointing
right, so the antenna goes straight out through the side hole.
FB301 and the capacitors keep converter noise out of the radio.
Keep the module at least 40 mm away from U111, U121, U401 and
the inductors.''',1.45)
    s.box(10,114,206,196,'C. Lid tamper and one spare input')
    t=TERM(s,2,'J304','TAMPER / GND',22,134).p; X,Y=t['1']; s.wire((X,Y),(X+8,Y)); s.label('TAMP_IN',X+8,Y); X,Y=t['2']; s.wire((X,Y),(X+4,Y),(X+4,Y+4)); s.pwr('GND',X+4,Y+4)
    t=TERM(s,2,'J305','IN1 / GND',22,162).p; X,Y=t['1']; s.wire((X,Y),(X+8,Y)); s.label('IN1_T',X+8,Y); X,Y=t['2']; s.wire((X,Y),(X+4,Y),(X+4,Y+4)); s.pwr('GND',X+4,Y+4)
    inch(s,52,134,310,'TAMP_IN','TAMPER'); inch(s,52,160,320,'IN1_T','IN1')
    s.text(130,150,'''Switch closed to GND = low. Open or cut wire = high.
Tamper: use a switch that is closed while the lid is shut.

A wire touching the 12 V battery is survivable: the pull-up
passes (14.8 - 3.3) / 4.7k = 2.4 mA = 28 mW, and 10k passes
1.1 mA into the BAV99 clamp.
For dry contacts only. Never feed power into them.''',1.45)
    s.box(212,114,319,196,'D. Status LED')
    s.glabel('LED_STATUS',250,134,90,IN); s.wire((250,134),(250,137)); R(s,'R340','1k',250,140); s.wire((250,143),(250,145)); LED(s,'D340','STATUS',250,148); s.pwr('GND',250,151)
    s.text(216,162,'''The ESP32 drives this one, so it can show armed, alarm or a fault.
D104 on sheet 1 is the plain power light.''',1.45)
    return s
def s4():
    s=Sheet('sound','4. Siren output and speaker amplifier',4)
    s.box(10,12,319,84,'A. Siren, 10.6 V, 0.5 A')
    x,y=20,30
    s.pwr('+10V6',x,y-2); s.wire((x,y-2),(x,y),(x+66,y)); FETP(s,'Q401',x+70,y+2,90,'y',rp=(x+70,y-4.6),vp=(x+70,y-3)); s.wire((x+74,y),(x+131,y)); s.label('SIREN_OUT',x+82,y); s.tp('TP401','SIREN',x+122,y)
    R(s,'R401','10k',x+54,y+8); s.wire((x+54,y),(x+54,y+5)); s.wire((x+54,y+11),(x+54,y+13),(x+70,y+13)); s.wire((x+70,y+6),(x+70,y+15)); R(s,'R402','1k',x+70,y+18); s.wire((x+70,y+21),(x+70,y+24)); NPN(s,'Q402',x+68,y+28); s.pwr('GND',x+70,y+32)
    s.glabel('SIREN_EN',x+20,y+28,180,IN); s.tp('TP402','SIREN_EN',x+28,y+28); s.wire((x+20,y+28),(x+37,y+28)); R(s,'R403','4.7k',x+40,y+28,h=True); s.wire((x+43,y+28),(x+64,y+28)); R(s,'R404','10k',x+52,y+34); s.wire((x+52,y+28),(x+52,y+31)); s.pwr('GND',x+52,y+37)
    SCH(s,'D401',x+94,y+8,270); s.wire((x+94,y),(x+94,y+5)); s.pwr('GND',x+94,y+11); C(s,'C401','100nF/50V',x+110,y+8); s.wire((x+110,y),(x+110,y+5)); s.pwr('GND',x+110,y+11)
    TERM(s,2,'J401','SIREN + / -',x+135,y,left=False); s.wire((x+131,y+2),(x+127,y+2),(x+127,y+8)); s.pwr('GND',x+127,y+8)
    s.text(176,20,'''The siren sounds only while the ESP32 actively drives SIREN_EN high.
Otherwise hardware holds it off:
   no power, reset, blank chip, flashing, or no ESP32 board plugged in:
   R404 holds Q402 off, and R401 holds Q401 off.

Siren wire shorted: U121 limits at about 3 A peak and then pulses
(2 ms on, 16 ms off). The current drawn from the battery stays far
below the 5 A battery fuse, so the fuse survives and the ESP32 keeps
running. The speaker is lost until the short is removed.
[VERIFY] Test this on the bench before trusting it.
[VERIFY] Siren voltage and current: 6 to 12 V, 0.5 A expected.
Siren wires: + to its #2 terminal (red), - to GND (black).
D401 absorbs the kick if the load is a horn or relay.''',1.45)
    s.box(10,90,319,202,'B. Speaker amplifier, 16 ohm, about 3 W   (TAS5805M, I2S sound + I2C control)')
    cx,cy=130,148; u=s.place('Amplifier_Audio:TAS5805MPWP','U401','TAS5805M',cx,cy,fp='Package_SO:TSSOP-28-1EP_4.4x9.7mm_P0.65mm_EP3.4x9.7mm_Mask3.1x4.05mm_ThermalVias',lcsc='C478472',mpn='TAS5805MPWPR',rp=(cx+7,cy+20.5),vp=(cx+7,cy+22),just='left').p
    # supplies
    s.pwr('+3V3',56,104); s.wire((56,104),(56,106),(cx-2,106),(cx-2,cy-20)); C(s,'C410','4.7uF/25V',64,113); s.wire((64,106),(64,110)); s.pwr('GND',64,116); C(s,'C411','100nF/50V',82,113); s.wire((82,106),(82,110)); s.pwr('GND',82,116)
    s.pwr('+10V6',cx,100); s.wire((cx,100),(cx,cy-20)); s.wire((cx,103),(200,103))
    for i,(v,X) in enumerate((('22uF/25V',152),('100nF/50V',168),('22uF/25V',184),('100nF/50V',200))): C(s,f'C{412+i}',v,X,110); s.wire((X,103),(X,107)); s.pwr('GND',X,113)
    s.wire((cx-2,cy+20),(cx-2,cy+23),(cx+4,cy+23)); [s.wire((cx+d,cy+20),(cx+d,cy+23)) for d in(0,2,4)]; s.pwr('GND',cx,cy+23)
    # left
    X=cx-12
    s.glabel('AMP_PDN',34,cy-12,180,IN); s.wire((34,cy-12),(X,cy-12)); R(s,'R410','10k',44,cy-6); s.wire((44,cy-12),(44,cy-9)); s.pwr('GND',44,cy-3)
    s.wire((X,cy-10),(100,cy-10),(100,cy-15)); R(s,'R411','4.7k',100,cy-18); s.pwr('+3V3',100,cy-21)
    for l,yy,rx,rr in(('I2C_SCL',cy-6,86,'R412'),('I2C_SDA',cy-4,72,'R413')):
        s.glabel(l,60,yy,180,IN if 'SCL' in l else BI); s.wire((60,yy),(X,yy)); s.wire((rx,yy),(rx,cy-15)); R(s,rr,'4.7k',rx,cy-18); s.pwr('+3V3',rx,cy-21)
    for l,yy in(('I2S_LRCLK',cy),('I2S_BCLK',cy+2),('I2S_DOUT',cy+4)): s.glabel(l,60,yy,180,IN); s.wire((60,yy),(X,yy))
    s.nc(X,cy+6)
    # right
    X=cx+12
    def boot(ref,yb,yo,xc): # cap between bootstrap (yb) and output (yo)
        s.wire((X,yb),(xc-3,yb)); C(s,ref,'220nF/25V',xc,yb,h=True,rp=(xc-1.5,yb-2.2),vp=(xc+5,yb-1.2),just='left'); s.wire((xc+3,yb),(xc+3,yo)); 
    # A+
    boot('C416',cy-14,cy-12,150); s.wire((X,cy-12),(172,cy-12)); s.label('OUT_AP',155,cy-12); BEAD(s,'FB401',175,cy-12); s.wire((178,cy-12),(206,cy-12)); s.label('SPK_P',179,cy-12); C(s,'C420','2.2nF',192,cy-4); s.wire((192,cy-12),(192,cy-7)); s.pwr('GND',192,cy-1)
    # A-
    s.wire((X,cy-8),(166,cy-8),(166,cy+10),(172,cy+10)); s.wire((X,cy-6),(147,cy-6)); C(s,'C417','220nF/25V',150,cy-6,h=True,rp=(155,cy-6.6),vp=(155,cy-5),just='left'); s.wire((153,cy-6),(153,cy-8)); s.label('OUT_AN',167,cy+10); BEAD(s,'FB402',175,cy+10); s.wire((178,cy+10),(202,cy+10),(202,cy-10),(206,cy-10)); s.label('SPK_N',179,cy+10); C(s,'C421','2.2nF',192,cy+17); s.wire((192,cy+10),(192,cy+14)); s.pwr('GND',192,cy+20)
    TERM(s,2,'J402','SPEAKER 16R',210,cy-12,left=False)
    # B side: bootstrap only
    for ref,yb,yo in(('C418',cy-2,cy),('C419',cy+6,cy+4)):
        s.wire((X,yb),(147,yb)); C(s,ref,'220nF/25V',150,yb,h=True,rp=(155,min(yb,yo)+.2),vp=(155,min(yb,yo)+1.8),just='left'); s.wire((153,yb),(154,yb),(154,yo),(X,yo))
    # regulators
    s.wire((X,cy+10),(152,cy+10),(152,cy+27)); C(s,'C422','1uF/50V',152,cy+30); s.pwr('GND',152,cy+33)
    s.label('AMP_AVDD',X,cy+12); s.label('AMP_AVDD',166,cy+26); s.wire((166,cy+26),(166,cy+27)); C(s,'C423','1uF/50V',166,cy+30); s.pwr('GND',166,cy+33)
    s.text(218,98,'''Only channel A drives the speaker. Channel B is left open.
Power limit: 10.6 V rail x 0.97 = 10.3 V peak.
   10.3 x 10.3 / (2 x 16) = 3.3 W with a full sine wave.
   Speech is far lower on average. The limit is the supply
   voltage, so software cannot exceed it.
The speaker's label says 16 ohm, 3 W. Do not fit an 8 ohm
   one: it would get 6.6 W.
Wires: red + (1), yellow - (2). Black looks like the frame:
   leave it off. No speaker wire may touch GND.

AMP_PDN low (reset, blank chip): amplifier off, 7 uA.
R411 4.7k sets I2C address 0x2C.  [VERIFY: scan the bus]
ESPHome has a driver for this chip (tas58xx).
Set fsw 384 kHz with spread spectrum. TI recommends that
for bead filters.

Keep both speaker wires short, twisted, and inside the box.
C416 to C419 hold up the gate drives, so all four are needed
even though channel B has no speaker.
Solder the pad under U401 to ground with many vias.''',1.45)
    return s
def s5():
    s=Sheet('extras','5. Automatic reset, strobe output, expansion',5)
    s.box(10,12,160,96,'A. Automatic reset (watchdog)')
    s.pwr('+3V3',70,32); s.wire((70,32),(70,38)); s.pwr('GND',70,54)
    u=s.place('Timer:TPL5010','U341','TPL5010',70,46,fp='Package_TO_SOT_SMD:TSOT-23-6',lcsc='C473912',mpn='TPL5010DDCR',rp=(61,38.5),vp=(61,53.5)).p
    s.wire((70,34),(44,34)); C(s,'C340','100nF/50V',44,38,rp=(33,37),vp=(33,39),just='left'); s.wire((44,34),(44,35)); s.pwr('GND',44,41)
    X,Y=u['3']; s.wire((X,Y),(34,Y),(34,Y+3)); s.label('WDT_TIME',46,Y); R(s,'R341','39k',34,Y+6); s.pwr('GND',34,Y+9)
    X,Y=u['6']; s.wire((X,Y),(X+10,Y)); s.label('WDT_RST',X+1,Y); s.place('Jumper:SolderJumper_2_Bridged','JP301','CUT = RESET OFF',X+13,Y,fp='Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm',rp=(X+13,Y-5.6),vp=(X+13,Y-4)); s.wire((X+16,Y),(X+22,Y)); R(s,'R343','1k',X+25,Y,h=True); s.wire((X+28,Y),(X+36,Y)); s.glabel('ESP_EN',X+36,Y,0,BI)
    X,Y=u['4']; s.wire((X,Y),(X+30,Y)); s.glabel('WDT_DONE',X+30,Y,0,IN); s.wire((X+20,Y),(X+20,Y+6)); R(s,'R342','10k',X+20,Y+9); s.pwr('GND',X+20,Y+12)
    X,Y=u['5']; s.nc(X,Y)
    s.text(14,66,'''The ESP32 must pulse GPIO12 high at least every 3 minutes. If it stops, U341 pulls EN low for
0.3 s, and the ESP32 starts again 4 to 8 minutes after its last check-in.
R341 = 39k sets 4 minutes (datasheet table 3: 39.1k). Loading firmware over USB or Wi-Fi fits.
U341 can only pull EN down, like the reset button and the USB circuit on the ESP32 board, so they
never fight. R343 limits the current from the ESP32 board's own EN capacitor.
R342 keeps GPIO12 low at start-up. The ESP32 does not start if that pin is high.
A reset also turns the siren and strobe off. The firmware must save the alarm state and resume.
A program that never pulses GPIO12 is reset every 4 minutes. For long bench work, cut JP301.''',1.45)
    s.box(166,12,319,96,'B. Strobe or second siren, 10.6 V, 0.5 A')
    x,y=180,30
    s.pwr('+10V6',x+34,y-2); s.wire((x+34,y-2),(x+34,y),(x+66,y)); FETP(s,'Q403',x+70,y+2,90,'y',rp=(x+70,y-4.6),vp=(x+70,y-3)); s.wire((x+74,y),(x+118,y)); s.label('STROBE_OUT',x+76,y); s.tp('TP403','STROBE',x+94,y)
    R(s,'R405','10k',x+54,y+8); s.wire((x+54,y),(x+54,y+5)); s.wire((x+54,y+11),(x+54,y+13),(x+70,y+13)); s.wire((x+70,y+6),(x+70,y+15)); R(s,'R406','1k',x+70,y+18); s.wire((x+70,y+21),(x+70,y+24)); NPN(s,'Q404',x+68,y+28); s.pwr('GND',x+70,y+32)
    s.wire((x+36,y+24),(x+36,y+28),(x+64,y+28)); s.label('STB_ON',x+56,y+28); R(s,'R407','10k',x+36,y+18); s.wire((x+36,y+21),(x+36,y+24)); s.pwr('+3V3',x+36,y+15)
    NPN(s,'Q405',x+34,y+34); s.wire((x+36,y+28),(x+36,y+30)); s.pwr('GND',x+36,y+38); C(s,'C402','4.7uF/25V',x+50,y+34); s.wire((x+50,y+28),(x+50,y+31)); s.pwr('GND',x+50,y+37)
    s.glabel('STROBE_N',x-2,y+34,180,IN); s.wire((x-2,y+34),(x+15,y+34)); R(s,'R408','10k',x+18,y+34,h=True); s.wire((x+21,y+34),(x+30,y+34)); R(s,'R409','10k',x+8,y+28); s.wire((x+8,y+31),(x+8,y+34)); s.pwr('+3V3',x+8,y+25)
    SCH(s,'D402',x+88,y+8,270); s.wire((x+88,y),(x+88,y+5)); s.pwr('GND',x+88,y+11); C(s,'C403','100nF/50V',x+100,y+8); s.wire((x+100,y),(x+100,y+5)); s.pwr('GND',x+100,y+11)
    TERM(s,2,'J403','STROBE + / -',x+122,y,left=False); s.wire((x+118,y+2),(x+115,y+2),(x+115,y+8)); s.pwr('GND',x+115,y+8)
    s.text(170,76,'''GPIO5 LOW = strobe ON. The pin is pulled high at start-up, and high means off.
Off with: no power, reset, blank chip, or no ESP32 board plugged in.
C402 ignores low pulses shorter than about 10 ms, because GPIO5 can twitch while booting.
Siren 0.5 A + speaker 0.35 A + strobe 0.5 A = 1.35 A. U121 can give 2 A.
The strobe may have at most 220 uF inside. With more, U121 can get
stuck restarting and the siren stops too. Test both together.''',1.45)
    s.box(10,102,319,186,'C. Expansion header, for a cell module or wired Ethernet later')
    h=s.place('Connector_Generic:Conn_02x07_Odd_Even','J306','EXPANSION',150,134,rp=(151,122.5),vp=(151,124),fp='Connector_PinSocket_2.54mm:PinSocket_2x07_P2.54mm_Vertical',lcsc='C38844',mpn='2.54-2*7PFemale').p
    G=lambda n:h[str(n)]
    X,Y=G(1); s.wire((X,Y),(X-10,Y),(X-10,Y-6)); s.pwr('+3V3',X-10,Y-6)
    X,Y=G(2); s.wire((X,Y),(X+10,Y),(X+10,Y-6)); s.pwr('+5V',X+10,Y-6)
    for n,l,sh in((3,'I2C_SDA',BI),(5,'EXP_IO15',BI),(7,'CC_SCK',IN),(9,'CC_MOSI',IN)): X,Y=G(n); s.wire((X,Y),(X-16,Y)); s.glabel(l,X-16,Y,180,sh)
    for n,l,sh in((4,'I2C_SCL',IN),(6,'EXP_IO25',BI),(8,'CC_MISO',OUT)): X,Y=G(n); s.wire((X,Y),(X+16,Y)); s.glabel(l,X+16,Y,0,sh)
    X,Y=G(11); s.wire((X,Y),(X-6,Y),(X-6,Y+8)); s.pwr('GND',X-6,Y+8)
    X,Y=G(10); X2,Y2=G(12); s.wire((X,Y),(X+6,Y),(X+6,Y+10)); s.wire((X2,Y2),(X2+6,Y2)); s.pwr('GND',X+6,Y+10)
    X,Y=G(13); X2,Y2=G(14); s.wire((X,Y),(X,Y+4),(X2,Y+4),(X2,Y2)); s.wire((X,Y+4),(X,Y+12),(66,Y+12)); s.label('VSYS_FUSED',70,Y+12); PTCS(s,'F301',63,Y+12); s.wire((60,Y+12),(50,Y+12),(50,Y+8)); s.pwr('VSYS',50,Y+8); s.pwr('FLAG',90,Y+12)
    s.glabel('CC_GDO2',34,128,180,IN); s.wire((34,128),(45,128)); s.place('Jumper:SolderJumper_2_Open','JP302','GDO2 to IO25',48,128,fp='Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm',rp=(48,124.4),vp=(48,125.8)); s.wire((51,128),(62,128)); s.glabel('EXP_IO25',62,128,0,BI)
    s.text(196,114,'''1 3V3      2 5V
3 SDA      4 SCL
5 IO15     6 IO25
7 SCK      8 MISO
9 MOSI    10 GND
11 GND    12 GND
13 VSYS   14 VSYS

VSYS IS NOT 12 V: about 19 V on wall power, 10 to 14 V on battery.
A module on it needs its own converter rated for 25 V or more.
F301 holds 0.75 A (0.6 A in a warm box). It works on battery too.
Take at most 100 mA from 3V3 and 500 mA from 5V.
A cell module takes 2 A bursts: feed it from VSYS, not from 5V.
SPI is shared with the radio. Use IO15 or IO25 as the module's chip select.
IO15 is a start-up pin: leave it open or high while the ESP32 starts.
JP302 is open: IO25 is free. Solder it only if the radio program needs GDO2.''',1.45)
    return s
