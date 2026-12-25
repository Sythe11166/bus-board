# Rapid transit: the three train lines and the rapid buses, laid out the way Auckland Transport's rapid transit map does it (lines boxed round the city tunnels)
exec(open('areakit.py',encoding='utf8').read())
N={};E={};R=[];NAMES=[];TT={};LABEL={};globals().update(XTR)
TITLE=('Auckland rapid transit','Trains and rapid buses');VIEW=(-21,-10,76,65)
area("""
HBC 6661 6243 2 -6 Hibiscus Coast
ALB 7131 7224 5.6 -2.4 Albany
CON 7283 7518 7.8 -.2 Constellation
SUN 7428 7700 9.2 1.2 Sunnynook
SMF 7538 7890 10.6 2.6 Smales Farm
AKO 7606 7968 12 6.4 Akoranga
VPK 7558 8458 14.4 14 Victoria Park
LAL 7650 8438 18 9.4 Lower Albert St
UNI 7679 8543 23 14 Universities
WMT 7687 8443 22.5 12 Waitematā
WJN 7655 8455 18 12
TWH 7630 8496 18 14 Te Waihorotiu
KAH 7588 8582 18 17.6 Karanga-a-Hape
WXN 7589 8590 18 20
KJN 7605 8660 18 22
MGW 7584 8675 16 24 Maungawhau
GRA 7699 8656 22.5 22 Grafton
NMK 7788 8697 27 24 Newmarket
NMP 7788 8697 27.297 23.703
PAR 7774 8547 26 16.5 Parnell
STR 7784 8474 26 12
KGL 7445 8725 14.4 25.6 Kingsland
MOR 7352 8750 12.8 27.2 Morningside
BAL 7205 8777 11.2 28.8 Baldwin Ave
MTA 7141 8848 9.6 30.4 Mt Albert
AVO 6991 8971 6.6 32 Avondale
NLY 6841 9094 3 32 New Lynn
FRU 6671 9107 -.6 32 Fruitvale Rd
GLE 6532 9103 -4 30 Glen Eden
SNV 6320 8969 -5.6 28.4 Sunnyvale
HEN 6309 8810 -7.2 26.8 Henderson
STU 6208 8735 -8.8 25.2 Sturges Rd
RAN 6033 8679 -10.4 23.6 Rānui
SWA 5763 8662 -12 22 Swanson
ORA 8095 8624 29.4 12 Ōrākei
MDB 8208 8663 33.6 12 Meadowbank
GLI 8541 8788 36.500 15.6 Glen Innes
PAN 8497 8978 36.500 19.6 Panmure
SYL 8426 9146 36.500 23.6 Sylvia Park
WIL 8680 9115 40.4 19.6 Williams Ave
PKR 8739 9180 44 19.6 Pakūranga
REM 7854 8814 28.6 25.6 Remuera
GRL 7974 8897 30.2 27.2 Greenlane
ELL 8082 8985 31.8 28.8 Ellerslie
PEN 8157 9101 33.4 30.4 Penrose
TEP 8014 9201 32.2 34 Te Pāpapa
ONE 7868 9254 30.4 35.8 Onehunga
OJN 8300 9290 36.500 33.500
OTA 8332 9467 38 35 Ōtāhuhu
MID 8390 9630 39.4 36.4 Middlemore
PAP 8493 9777 40.8 37.8 Papatoetoe
PUH 8561 9898 42.2 39.2 Puhinui
SJN 8580 9940 44 41
MNK 8774 9939 50 37 Manukau
HOM 8747 10135 44 42.8 Homai
MNW 8962 10233 44 44.2 Manurewa
TEM 9061 10312 44 45.6 Te Mahia
TAK 9195 10411 44 47 Takaanini
PPK 9461 10643 44 48.4 Papakura
DRU 9515 11050 44 49.8 Drury
PAE 8977 11564 44 51.2 Paerātā
PUK 9102 12033 44 52.6 Pukekohe
APT 7911 10063 33.4 48 Airport
WGT 6121 8155 -9 11 Te Waiarohia Westgate
LIN 6317 8473 -5.8 14.2 Lincoln Rd
TAT 6515 8559 -3 17 Te Atatū
""","""
HBC-ALB;ALB-CON;CON-SUN;SUN-SMF;SMF-AKO|12 4;AKO-VPK|12 14;VPK-LAL|16.2 14,16.2 9.4;VPK-TWH;TWH-UNI
WGT-LIN;LIN-TAT;TAT-WXN|0 20;KJN-WXN;WXN-KAH;KAH-TWH;TWH-WJN;WJN-LAL;WJN-WMT;WMT-STR;STR-PAR;PAR-NMP|26 22.406;STR-ORA;ORA-MDB;MDB-GLI|36.5 12
SWA-RAN;RAN-STU;STU-HEN;HEN-SNV;SNV-GLE;GLE-FRU|-2 32;FRU-NLY;NLY-AVO;AVO-MTA|8 32;MTA-BAL;BAL-MOR;MOR-KGL;KGL-MGW;MGW-KJN;KJN-GRA;GRA-NMK|25 22
GLI-PAN;PAN-SYL;SYL-OJN;PAN-WIL;WIL-PKR;NMK-REM;REM-GRL;GRL-ELL;ELL-PEN;PEN-OJN;PEN-TEP|34.6 31.6;TEP-ONE
OJN-OTA;OTA-MID;MID-PAP;PAP-PUH;PUH-SJN;SJN-MNK|45 42,46 42,50 38;SJN-HOM;HOM-MNW;MNW-TEM;TEM-TAK;TAK-PPK;PPK-DRU;DRU-PAE;PAE-PUK;APT-PUH;PUH-MNK|44.4 37
""",[
('E-W','E-W','SWA RAN STU HEN SNV GLE FRU NLY AVO MTA BAL MOR KGL MGW KJN WXN KAH TWH WJN WMT STR ORA MDB GLI PAN SYL OJN OTA MID PAP PUH SJN MNK','E-W','5:20','23:20','15 8 15 8 15 20',36,0),
('S-C','S-C','PUK PAE DRU PPK TAK TEM MNW HOM SJN PUH PAP MID OTA OJN PEN ELL GRL REM NMK GRA KJN WXN KAH TWH WJN WMT STR PAR NMP','S-C','5:05','23:05','15 10 15 10 15 20',38,3),
('O-W','O-W','ONE TEP PEN ELL GRL REM NMK GRA KJN MGW KGL MOR BAL MTA AVO NLY FRU GLE SNV HEN','O-W','5:40','22:40','0 0 30 0 30 30',34,5),
('O-Wp','O-W','ONE TEP PEN ELL GRL REM NMK GRA KJN MGW','O-W','6:05','18:00','30 30 0 30 0 0',34,5,'O-W'),
('NX1','NX1','HBC ALB CON SUN SMF AKO VPK LAL','NX1','5:30','23:00','30 30 30 30 30 30',42,0),
('NX1s','NX1','ALB CON SUN SMF AKO VPK LAL','NX1','5:20','23:40','10 6 10 6 12 20',34,4,'NX1'),
('NX2','NX2','ALB CON SUN SMF AKO VPK TWH UNI','NX2','6:00','23:00','15 6 12 6 15 20',32,2),
('WX1','WX1','WGT LIN TAT WXN KAH TWH WJN LAL','WX1','5:15','23:45','15 10 10 10 15 15',34,0),
('AIR','AIR','APT PUH MNK','AIR','4:40','23:50','10 10 10 10 15 20',30,0),
('70','70','PKR WIL PAN','70','5:20','23:30','15 8 10 8 12 15',25,0)],
{'E-W':'#9bcb2e','S-C':'#ee2a45','O-W':'#1fb0f5','NX1':'#6673e6','NX2':'#22bcc8','WX1':'#17ad62','AIR':'#ff9430','70':'#ffc83d'})
SIDE={'TWH':(1,1),'VPK':(0,1)};SLIM=['NX1','NX2','WX1','AIR','70']      # rapid buses: a light core, so trains read as the heavier lines
HUBAT=[k for k,_ in NAMES]
ALSO={'NMP':'NMK'}                       # the platform the S-C ends at, beside its through one
def fixlanes(lane):      # which line runs on which side, right of the way each street is listed: set by hand, in Auckland Transport's order
    for k,v in lane.items():
        for g in v:v[g]=0
    for k,v in lane.items():
        if 'O-W' in v:v['O-W']=1
        if 'NX2' in v:v['NX2']=1
        if k in('OJN-OTA','OTA-MID','MID-PAP','PAP-PUH','PUH-SJN','SJN-MNK') and 'E-W' in v:v['E-W']=-1
        if k in('KJN-WXN','WXN-KAH','KAH-TWH','TWH-WJN','WJN-WMT','WMT-STR'):v['S-C']=1
        if k in('WXN-KAH','KAH-TWH','TWH-WJN','WJN-LAL'):v['WX1']=2
PIN={'TWH':[('NX2','x',17.58),('E-W','y',14.42),('S-C','y',14.42),('WX1','y',14.42)],'LAL':[('NX1','x',17.9),('WX1','y',9.4)],
'PUH':[('E-W','y',38.903),('S-C','y',39.2),('AIR','x',41.903)],'MNK':[('AIR','x',49.58),('E-W','y',37.42)],'PAN':[('E-W','y',19.6),('70','x',36.92)]}
