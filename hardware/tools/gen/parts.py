# value -> footprint, LCSC, MPN. Every LCSC number here was opened on jlcpcb.com on 2026-12-30.
R6='Resistor_SMD:R_0603_1608Metric';R12='Resistor_SMD:R_1206_3216Metric'
C6='Capacitor_SMD:C_0603_1608Metric';C8='Capacitor_SMD:C_0805_2012Metric';C12='Capacitor_SMD:C_1206_3216Metric'
RL={'120R':('C22787','0603WAF1200T5E'),'330R':('C23138','0603WAF3300T5E'),'1k':('C21190','0603WAF1001T5E'),'4.7k':('C23162','0603WAF4701T5E'),'10k':('C25804','0603WAF1002T5E'),'18k':('C25810','0603WAF1802T5E'),
 '27k':('C22967','0603WAF2702T5E'),'150k':('C22807','0603WAF1503T5E'),'22k':('C31850','0603WAF2202T5E'),'39k':('C23153','0603WAF3902T5E'),'47k':('C25819','0603WAF4702T5E'),'100k':('C25803','0603WAF1003T5E'),'200k':('C25811','0603WAF2003T5E'),'220k':('C22961','0603WAF2203T5E')}
CL={'47pF':(C6,'C1671','CL10C470JB8NNNC'),'100pF':(C8,'C1790','CL21C101JBANNNC'),'2.2nF':(C6,'C1604','0603B222K500NT'),'100nF/50V':(C6,'C14663','CC0603KRX7R9BB104'),'220nF/25V':(C6,'C21120','CL10B224KA8NNNC'),
 '1uF/50V':(C6,'C15849','CL10A105KB8NNNC'),'4.7uF/25V':(C8,'C1779','CL21A475KAQNNNE'),'10uF/25V':(C8,'C15850','CL21A106KAYNNNE'),'10uF/50V':(C12,'C13585','CL31A106KBHNNNE'),'22uF/25V':(C12,'C12891','CL31A226KAHNNNE')}
def R(s,ref,v,x,y,h=False,fp=None,lcsc=None,mpn=None,**k):
    l,m=RL[v] if lcsc is None else (lcsc,mpn)
    return s.place('Device:R',ref,v,x,y,90 if h else 0,fp=fp or R6,lcsc=l,mpn=m,**k)
def C(s,ref,v,x,y,h=False,**k):
    f,l,m=CL[v]; return s.place('Device:C',ref,v,x,y,90 if h else 0,fp=f,lcsc=l,mpn=m,**k)
def CP(s,ref,x,y): return s.place('Device:C_Polarized',ref,'470uF/35V',x,y,fp='Capacitor_THT:CP_Radial_D10.0mm_P5.00mm',lcsc='C136284',mpn='UHW1V471MPD')
def CP47(s,ref,x,y): return s.place('Device:C_Polarized',ref,'47uF/35V',x,y,fp='Capacitor_THT:CP_Radial_D5.0mm_P2.00mm',lcsc='C47344181',mpn='ERG35V47M5X11')
def FETBIG(s,ref,x,y,rot=0,mir=None,**k): return s.place('Transistor_FET:Q_PMOS_GDS',ref,'AOD4185',x,y,rot,mir,fp='Package_TO_SOT_SMD:TO-252-2',lcsc='C400894',mpn='AOD4185',**k)
def FETP(s,ref,x,y,rot=0,mir=None,**k): return s.place('Transistor_FET:AO3401A',ref,'AO3401A',x,y,rot,mir,lcsc='C15127',mpn='AO3401A',**k)
def NFET(s,ref,x,y,**k): return s.place('Transistor_FET:AO3400A',ref,'AO3400A',x,y,lcsc='C20917',mpn='AO3400A',rp=(x+4,y-1),vp=(x+4,y+1),just='left',**k)
def NPN(s,ref,x,y,**k): return s.place('Transistor_BJT:MMBT3904',ref,'MMBT3904',x,y,lcsc='C20526',mpn='MMBT3904',rp=(x+4,y-1),vp=(x+4,y+1),just='left',**k)
def SCH(s,ref,x,y,rot):
    k=dict(rp=(x+2.5,y-1),vp=(x+2.5,y+1),just='left') if rot in(90,270) else {}
    return s.place('Device:D_Schottky',ref,'SS54',x,y,rot,fp='Diode_SMD:D_SMA',lcsc='C22452',mpn='SS54',**k)
def TVS(s,ref,x,y): return s.place('Device:D_Zener',ref,'P6KE24A',x,y,270,fp='Diode_THT:D_DO-15_P10.16mm_Horizontal',lcsc='C493165',mpn='P6KE24A',rp=(x+2.5,y-1),vp=(x+2.5,y+1),just='left')
def BAV(s,ref,x,y): return s.place('Diode:BAT54S',ref,'BAV99',x,y,fp='Package_TO_SOT_SMD:SOT-23',lcsc='C2500',mpn='BAV99,215',rp=(x,y-5),vp=(x,y-3.4))
def LED(s,ref,v,x,y): return s.place('Device:LED',ref,v,x,y,90,fp='LED_SMD:LED_0603_1608Metric',lcsc='C2286',mpn='KT-0603R',rp=(x+2.5,y-1),vp=(x+2.5,y+1),just='left')
def LEDG(s,ref,v,x,y): return s.place('Device:LED',ref,v,x,y,90,fp='LED_SMD:LED_0805_2012Metric',lcsc='C2297',mpn='KT-0805G',rp=(x+2.5,y-1),vp=(x+2.5,y+1),just='left')
def PTCS(s,ref,x,y): return s.place('Device:Polyfuse',ref,'0.75A/33V',x,y,90,fp='Fuse:Fuse_1812_4532Metric',lcsc='C70117',mpn='mSMD075-33V')
def TERM(s,n,ref,v,x,y,left=True):
    l={2:('C474952','KF128-5.08-2P-AA'),3:('C474953','KF128-5.08-3P-AA')}[n]
    return s.place(f'Connector:Screw_Terminal_01x0{n}',ref,v,x,y,0,'y' if left else None,fp=f'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-{n}-5.08_1x0{n}_P5.08mm_Horizontal',lcsc=l[0],mpn=l[1],rp=(x,y-5.6-(n-2)),vp=(x,y-4-(n-2)))
def PTC(s,ref,x,y): return s.place('Device:Polyfuse',ref,'2.5A/30V',x,y,90,fp='Fuse:Fuse_Bourns_MF-RG300',lcsc='C970091',mpn='R30-250')
def L(s,ref,v,x,y):
    l={'10uH':('C168076','FNR6045S100MT','Inductor_SMD:L_Changjiang_FNR6045S'),'47uH':('C135307','SMNR6045-470MT','Inductor_SMD:L_Sunlord_SWPA6045S')}[v]
    return s.place('Device:L',ref,v,x,y,90,fp=l[2],lcsc=l[0],mpn=l[1])
def BEAD(s,ref,x,y): return s.place('Device:FerriteBead',ref,'600R 0.5A',x,y,90,fp='Inductor_SMD:L_0805_2012Metric',lcsc='C1017',mpn='GZ2012D601TF')
