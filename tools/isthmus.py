# Streets, services and the board's street layout (XY = where each corner sits, MID = bends between corners). Run lay.py after changing it, then build.py.
# node: lon, lat (after 174 / -36), drawing x, y, label
N={}
for l in """WYN .7548 .8405 13 0|VIA .7565 .8478 13 2|BRI .7690 .8447 17 2|CIV .7645 .8509 15 4|UNI .7680 .8541 17 4|SKR .7636 .8584 17 6|KRD .7616 .8578 15 6|GNR .7529 .8596 13 6|TLP .7440 .8473 11 2
EDT .7609 .8638 17 8|MTR .7618 .8671 17 9|MWH .7606 .8704 17 10|MEV .7612 .8780 17 12|BME .7600 .8896 17 14|TKG .7586 .9092 17 18|HOS .7691 .8610 19 6|KPB .7705 .8660 20 8|KHB .7681 .8655 19 8|NMK .7780 .8679 21 8|NMS .7772 .8709 21 9|GSR .7771 .8744 21 10|PRN .7765 .8514 21 4
KGL .7471 .8715 13 10|SRJ .7445 .8726 12 10|MOR .7373 .8736 10 10|STL .7327 .8826 8 12|SNN .7284 .8788 7 11|MTA .7150 .8842 4 13|WSP .7259 .8681 7 8|PTC .7097 .8702 4 8|MEO .7053 .8638 4 6|PCB .7043 .8527 4 3|WMR .7199 .8556 6 4|HBY .7349 .8455 8 2|GLY .7466 .8647 11 8
AVO .6965 .8945 0 15|BLK .7064 .8931 2 15|NLY .6842 .9092 -2 20|RSB .6812 .8829 -2 11|OWA .7267 .8936 8 17|SMA .7334 .8972 11 18|BSA .7391 .8853 11 14|BDO .7477 .8870 14 14|VAL .7512 .8757 14 11|DMA .7416 .9047 14 18|DST .7401 .9094 14 19|STO .7281 .9042 10 19|ORA .7198 .8999 8 19|NWA .7209 .9052 8 20|NWB .7138 .9071 6 20|TIT .6916 .9107 0 20
BBE .7125 .9220 6 23|BHB .7020 .9225 4 23|BHX .7000 .9191 3 23|GRB .6905 .9264 1 24|WSR .7279 .9127 10 21|RIC .7362 .9202 14 23|WKS .7389 .9223 15 23|WKW .7355 .9297 14 25|LYN .7189 .9260 9 25|HBO .7538 .9227 18 23|MES .7551 .9142 17 20|HLL .7596 .9150 18 20|ROY .7754 .9111 21 18|RYS .7784 .9164 23 20|OMN .7844 .9159 24 20|ONE .7849 .9228 24 23
BMK .7744 .8932 21 14|GRL .7940 .8905 25 14|RMG .8110 .8808 30 10|MDB .8314 .8730 33 8|SJN .8415 .8745 35 8|GLI .8545 .8787 38 10|APR .8492 .8681 36 6|OKB .8051 .8527 27 1|MIS .8287 .8470 32 1|SHE .8585 .8505 38 1|EAS .8291 .8601 32 4|GLD .8743 .8696 41 6
ELL .8100 .8979 28 17|PAN .8492 .8983 38 17|MTW .8388 .9083 36 19|SYL .8401 .9157 36 21|CHU .8305 .9238 33 23|OTA .8338 .9469 36 26|PEN .8150 .9110 30 19""".replace('\n','|').split('|'):
    a=l.split();N[a[0]]=dict(p=(174+float(a[1]),-36-float(a[2])),x=float(a[3]),y=float(a[4]))
pt=lambda s:[(174+float(a),-36-float(b)) for a,b in (q.split() for q in s.split(',') if q.strip())]
xyz=lambda s:[tuple(map(float,q.split())) for q in s.split(',') if q.strip()]
E={}   # street A-B : real bends | drawn bends
for l in """WYN-VIA|.7556 .8417,.7541 .8455,.7565 .8461|
VIA-BRI|.7567 .8463,.7645 .8442|
VIA-CIV|.7565 .8486|
BRI-CIV|.7663 .8457|
CIV-UNI|.7655 .8512|
BRI-UNI|.7731 .8461,.7716 .8463,.7735 .8490,.7716 .8508|
CIV-KRD||
KRD-SKR||
GNR-KRD|.7581 .8576|
TLP-VIA|.7480 .8484|
TLP-GNR|.7444 .8504,.7471 .8566,.7489 .8576|11 4
UNI-SKR||
SKR-EDT|.7613 .8623|
EDT-MTR|.7605 .8651|
MTR-MWH|.7603 .8694|
MWH-MEV|.7620 .8719,.7618 .8750|
MEV-BME|.7620 .8813,.7621 .8825,.7611 .8842,.7612 .8853|
BME-TKG|.7581 .8956,.7568 .8996,.7585 .9012,.7595 .9030,.7585 .9087|
SKR-HOS|.7671 .8605|
HOS-KPB|.7702 .8614,.7711 .8639|20 7
EDT-KHB|.7635 .8646|
KHB-KPB||
KPB-NMK||
KHB-MTR|.7638 .8672|18 9
NMK-NMS||
NMS-GSR|.7770 .8723|
NMK-PRN|.7789 .8648,.7822 .8615,.7829 .8595,.7811 .8563|22 7,22 5
UNI-PRN|.7684 .8514,.7705 .8522,.7705 .8544,.7724 .8536,.7752 .8508|
BRI-PRN|.7719 .8458,.7744 .8485,.7746 .8506|19 2
EDT-KGL|.7606 .8651,.7575 .8663,.7556 .8676,.7489 .8698,.7475 .8714|15 10
KGL-SRJ||
SRJ-MOR||
MOR-STL|.7366 .8738,.7351 .8780,.7344 .8799|
STL-SNN||
SNN-MTA|.7281 .8785,.7202 .8820,.7174 .8825|5 13
SNN-WSP|.7261 .8766,.7257 .8740|
WSP-PTC|.7197 .8680|
GLY-WSP|.7396 .8670,.7378 .8661,.7372 .8644,.7349 .8639|
GNR-GLY||
GLY-KGL|.7445 .8654|
MTA-PTC|.7132 .8824,.7120 .8815,.7111 .8793,.7101 .8729|
PTC-MEO||
MEO-PCB|.7033 .8611,.7023 .8597|
MEO-WMR|.7166 .8581|
WMR-HBY|.7180 .8538,.7201 .8522,.7239 .8515,.7300 .8491,.7309 .8483|
HBY-TLP|.7408 .8452|
MTA-BLK|.7127 .8869,.7068 .8924|
BLK-AVO|.7042 .8952,.7015 .8965,.7009 .8941|
AVO-NLY|.6970 .8960,.6970 .8982,.6960 .8992,.6940 .9012,.6880 .9040,.6860 .9055,.6876 .9070|-2 17
PTC-AVO|.7093 .8710,.7052 .8714,.7051 .8740,.7023 .8793,.7006 .8854,.6967 .8902,.6956 .8920|0 12
AVO-RSB|.6914 .8933,.6897 .8925,.6855 .8884,.6840 .8878,.6785 .8899,.6765 .8889,.6759 .8886,.6779 .8871,.6800 .8856,.6828 .8844,.6808 .8835|-2 13
SRJ-BSA|.7423 .8739,.7407 .8782|11 11
BSA-SMA|.7362 .8918,.7365 .8930,.7354 .8945|
STL-BSA|.7335 .8840|10 14
BSA-BDO||
BDO-BME|.7514 .8878|
BME-BMK|.7668 .8912,.7711 .8928|
BMK-GRL|.7804 .8931,.7904 .8927|
VAL-BDO|.7499 .8791|
MWH-VAL|.7609 .8707,.7598 .8735,.7523 .8721|16 11
MEV-VAL|.7617 .8806,.7581 .8797,.7571 .8783,.7573 .8773|15 12
BDO-DMA|.7454 .8932|
DMA-DST||
MTA-OWA|.7237 .8896,.7253 .8928|
OWA-SMA|.7297 .8950|9 18
SMA-DMA|.7353 .9000,.7380 .9019|
DMA-TKG|.7428 .9054,.7478 .9064,.7520 .9087|
TKG-ROY|.7639 .9095|
SMA-STO|.7319 .8990,.7307 .9012,.7295 .9026|
STO-NWA|.7248 .9025|9 20
OWA-ORA|.7235 .8946,.7198 .8954,.7161 .8947,.7180 .8973|
ORA-NWA|.7197 .9024|
NWA-NWB|.7203 .9056|
NWB-TIT|.7118 .9055,.7092 .9055,.7016 .9059,.6943 .9097|
TIT-NLY|.6863 .9098,.6866 .9085|
BLK-ORA|.7141 .8990,.7166 .8986,.7184 .8978|6 19
ORA-STO|.7213 .9004|
STO-DST|.7366 .9087|
NWB-BBE|.7172 .9113,.7138 .9201,.7132 .9220|
BBE-BHB|.7097 .9220|
BHB-BHX||
BHX-TIT|.6978 .9156,.6942 .9097|0 20
BHX-NLY|.6936 .9191,.6914 .9188,.6898 .9115,.6894 .9104|1 23
BHB-GRB||3 24
BBE-WSR|.7160 .9215,.7188 .9205,.7238 .9155|8 23
DST-WSR|.7366 .9087,.7351 .9088,.7315 .9131,.7300 .9148|12 21
WSR-RIC|.7315 .9163|12 23
DST-RIC|.7384 .9146|
RIC-WKS||
WKS-HBO|.7427 .9236,.7496 .9259,.7520 .9249|
RIC-WKW|.7343 .9228,.7351 .9255,.7362 .9263,.7361 .9288|
WKS-WKW|.7403 .9229,.7386 .9257,.7362 .9263,.7361 .9288|15 24
WKW-LYN|.7328 .9313,.7303 .9297,.7268 .9276,.7255 .9314,.7219 .9328,.7201 .9329,.7162 .9320,.7163 .9286,.7179 .9259|
TKG-MES|.7578 .9104|
DST-MES|.7433 .9103,.7431 .9116,.7443 .9131,.7470 .9135,.7486 .9118|15 20
MES-HLL||
TKG-HLL|.7624 .9092,.7605 .9114|18 19
MES-WKS|.7533 .9157,.7520 .9157,.7490 .9177,.7484 .9190,.7490 .9258,.7427 .9237|17 21
HLL-HBO|.7579 .9196|
HBO-WKW|.7515 .9255,.7484 .9280,.7449 .9299,.7408 .9302,.7378 .9306|16 25
HLL-RYS|.7661 .9162,.7685 .9163,.7686 .9155,.7751 .9167|
ROY-RYS||
RYS-OMN||
OMN-ONE|.7852 .9207,.7828 .9209,.7831 .9231|
HBO-ONE|.7574 .9201,.7595 .9216,.7650 .9242,.7664 .9239,.7676 .9208,.7719 .9226,.7772 .9235,.7806 .9233|
GSR-BMK|.7765 .8783,.7759 .8812|
BMK-ROY|.7730 .8997,.7740 .9030|
GSR-GRL|.7772 .8755,.7873 .8851|
GRL-ELL|.7974 .8929,.7996 .8947,.8060 .8967,.8086 .8963,.8085 .8976|
ELL-PAN|.8136 .8993,.8158 .8999,.8224 .8984,.8273 .8972,.8353 .8964,.8401 .8963|
NMS-RMG|.7778 .8702,.7899 .8788,.7944 .8803,.8006 .8809,.8087 .8823|29 9
GRL-RMG|.8005 .8869|26 14
RMG-MDB|.8143 .8804,.8213 .8796,.8275 .8757,.8290 .8736|31 10
MDB-SJN||
SJN-GLI|.8435 .8756,.8458 .8755,.8484 .8763,.8486 .8796,.8551 .8810|37 10
SJN-APR|.8424 .8746,.8457 .8702,.8457 .8683,.8480 .8680|36 7
APR-GLI|.8508 .8706,.8526 .8718,.8537 .8744|38 8
BRI-OKB|.7728 .8465,.7742 .8453,.7818 .8478,.7903 .8479,.7930 .8489,.7986 .8529,.8020 .8533|18 1
OKB-MIS|.8101 .8509,.8143 .8520,.8185 .8494,.8172 .8456,.8215 .8458,.8247 .8445,.8279 .8457|
MIS-SHE|.8314 .8482,.8342 .8482,.8362 .8471,.8426 .8500,.8468 .8509,.8516 .8502,.8548 .8510|
SHE-APR|.8579 .8514,.8602 .8551,.8603 .8589,.8592 .8608,.8540 .8643,.8500 .8671|39 2,39 3
OKB-EAS|.8060 .8542,.8085 .8548,.8101 .8560,.8098 .8582,.8147 .8562,.8218 .8617,.8269 .8615|30 4
EAS-APR|.8370 .8601,.8391 .8617,.8439 .8654,.8454 .8683|34 4
APR-GLD|.8519 .8662,.8557 .8677,.8584 .8695,.8657 .8700,.8695 .8687|
GLD-GLI|.8750 .8721,.8729 .8757,.8706 .8768,.8677 .8784,.8547 .8777|42 7,42 8,40 10
GLI-PAN|.8554 .8811,.8629 .8824,.8651 .8827,.8638 .8878,.8646 .8893,.8631 .8941,.8619 .8960,.8570 .9012,.8551 .8999|40 12,40 15
PAN-MTW|.8454 .8975,.8408 .9050|
MTW-SYL|.8377 .9104,.8385 .9131|
SYL-CHU|.8392 .9165,.8402 .9215,.8330 .9249|34 23
ONE-CHU|.8041 .9211,.8149 .9200,.8206 .9193,.8241 .9170|
CHU-OTA|.8332 .9263,.8355 .9343,.8379 .9381,.8409 .9412,.8436 .9406,.8444 .9430,.8401 .9446,.8389 .9436,.8343 .9460|
ROY-PEN|.7828 .9134,.7906 .9152,.7993 .9149,.8097 .9142,.8143 .9122|29 18
PEN-MTW|.8180 .9112,.8226 .9076,.8286 .9079,.8313 .9065,.8338 .9063,.8370 .9078|""".split('\n'):
    k,r,s=l.split('|');E[k]=[pt(r),xyz(s)]
# streets that run beside the drawn one: same lights, own road line
V={'64:KPB-NMK':pt('.7782 .8676,.7772 .8711'),'OUT:NMK-PRN':pt('.7772 .8711,.7789 .8648,.7822 .8615,.7829 .8595,.7811 .8563'),'INN:KPB-NMK':pt('.7782 .8676,.7770 .8730'),'68:HBO-ONE':'ONE','66:PEN-MTW':'PEN','CTY:CIV-KRD':'KRD',
'20:MOR-STL':pt('.7348 .8747,.7299 .8773,.7308 .8782,.7346 .8794'),'18:CIV-KRD':pt('.7609 .8520,.7587 .8551'),'18:BRI-CIV':pt('.7647 .8454'),
   '30:SKR-EDT':pt('.7613 .8623'),'65:PTC-MEO':pt('.7060 .8648,.7029 .8663,.7013 .8643'),'CTY:BRI-CIV':pt('.7667 .8447')}
# code: name, colour, path into town / clockwise, official km, first, last, gaps (6-7,7-9,9-15,15-18,18-20,20-24) each way, minutes at 8,12,17,21 each way
R=[
('18','18','#ff8a3d','NLY AVO PTC WSP GLY GNR KRD CIV BRI',12.79,'5:00 23:15','5:45 24:00','10 6 12 12 12 15','15 12 12 6 8 15','50 42 48 34','44 42 52 34'),
('20','20','#c77dff','STL MOR SRJ KGL GLY GNR TLP VIA WYN',7.81,'6:00 23:00','6:45 23:35','15 15 15 15 20 20','15 15 15 15 20 20','36 24 26 22','31 24 37 19'),
('22N','22','#ffd23f','NLY AVO BLK MTA SNN STL MOR SRJ KGL EDT SKR UNI CIV VIA',13.32,'5:24 23:12','5:55 23:40','20 10 28 30 30 30','60 30 30 15 18 20','63 52 52 38','55 52 62 40'),
('22R','22','#ffd23f','RSB AVO BLK MTA SNN STL MOR SRJ KGL EDT SKR UNI CIV VIA',14.40,'5:02 22:51','6:25 23:55','19 10 28 30 30 30','45 30 30 15 22 30','68 54 60 39','55 55 65 44'),
('24B','24','#4aa8ff','NLY TIT BHX BHB BBE NWB NWA STO SMA BSA SRJ KGL EDT SKR UNI CIV VIA',15.89,0,0,0,0,0,0),
('24R','24','#4aa8ff','NLY TIT NWB NWA ORA OWA SMA BSA SRJ KGL EDT SKR UNI CIV VIA',14.58,0,0,0,0,0,0),
('25B','25','#ff5145','GRB BHB BBE WSR DST DMA BDO VAL MWH MTR EDT SKR UNI CIV',13.84,'5:17 23:03','5:45 23:45','18 10 10 10 18 25','20 15 10 10 15 25','49 42 47 35','38 38 50 36'),
('25L','25','#ff5145','LYN WKW RIC DST DMA BDO VAL MWH MTR EDT SKR UNI CIV',14.72,'5:05 23:33','6:00 24:00','18 10 10 10 15 25','20 15 10 10 15 25','51 43 45 35','40 40 47 36'),
('27H','27','#7ee787','WKW HBO HLL TKG BME MEV MWH MTR EDT SKR UNI BRI',12.98,'4:55 23:07','6:00 24:00','20 12 20 20 20 30','40 20 20 12 20 30','55 44 48 40','42 42 51 37'),
('27W','27','#7ee787','WKW WKS MES TKG BME MEV MWH MTR EDT SKR UNI BRI',13.24,'5:05 23:15','6:20 23:45','20 12 20 20 20 30','40 20 20 12 20 30','54 44 48 38','42 42 51 37'),
('30','30','#f78fb3','ONE OMN RYS ROY BMK GSR NMS NMK KPB KHB EDT SKR KRD CIV',10.68,'5:15 23:25','5:55 23:57','15 8 15 15 15 15','15 15 15 10 15 15','55 42 53 32','51 42 52 34'),
('64','64','#a3e635','STL BSA BDO VAL MEV MWH MTR KHB KPB NMK',7.44,'5:45 23:48','5:45 23:48','15 12 12 12 12 13','14 12 12 12 12 13','29 24 29 19','25 29 32 26'),
('65','65','#22d3ee','MEO PTC WSP SNN STL BSA BDO BME BMK GRL RMG MDB SJN GLI',17.93,'5:50 23:50','5:45 23:45','15 15 15 15 15 15','15 15 15 15 15 15','60 50 60 42','55 55 66 45'),
('66','66','#e879f9','PCB MEO PTC MTA OWA SMA DMA TKG ROY PEN MTW SYL',18.78,'5:30 23:05','5:30 23:35','15 15 15 15 20 20','15 15 15 15 20 20','62 50 61 40','62 48 67 40'),
('67A','67','#c98a5a','NLY AVO BLK ORA STO DST MES HLL RYS OMN ONE CHU OTA',21.85,'5:40 22:15','5:35 23:12','20 15 30 15 30 30','20 15 30 15 30 30','75 65 70 48','81 66 85 51'),
('67B','67','#c98a5a','NLY AVO BLK ORA STO DST MES HLL RYS OMN ONE',13.36,'9:15 22:45','9:30 22:00','0 0 30 0 0 60','0 0 30 0 0 60','37 37 37 30','41 41 55 33'),
('68','68','#5eead4','NLY BHX BHB BBE WSR RIC WKS HBO ONE',12.91,'5:45 21:00','5:44 21:35','15 15 15 15 20 30','15 15 15 15 20 30','45 41 45 31','44 39 48 34'),
('70','70','#818cf8','PAN ELL GRL GSR NMS NMK KPB HOS SKR UNI BRI',13.56,'5:20 23:20','6:00 24:05','10 8 8 9 10 15','10 8 8 9 10 15','48 40 45 32','40 40 50 32'),
('74','74','#fde68a','ONE CHU SYL MTW PAN GLI',13.48,'5:40 24:00','5:30 24:05','15 15 18 15 18 30','15 15 18 15 18 30','38 35 38 28','38 35 38 28'),
('75','75','#38bdf8','GLI APR SJN MDB RMG NMS NMK KPB HOS SKR UNI CIV VIA WYN',14.60,'5:30 23:15','6:30 24:00','12 7 15 15 15 15','15 15 14 8 12 15','74 55 64 38','54 54 71 43'),
('76','76','#d9f99d','GLI GLD APR EAS OKB BRI',14.51,'5:50 23:35','6:00 23:50','13 10 15 15 18 20','20 15 15 15 15 20','46 36 41 30','40 35 38 30'),
('CTY','CityLink','#ff2d55','WYN VIA BRI CIV KRD',3.40,'6:00 24:00','6:20 24:15','8 8 8 8 8 8','8 8 8 8 8 8','20 18 20 15','20 18 20 15'),
('INN','InnerLink','#34d058','BRI VIA TLP GNR KRD SKR HOS KPB NMK PRN BRI',11.80,'6:10 24:00','6:10 24:00','15 12 12 12 15 15','15 12 12 12 15 15','65 58 68 45','65 58 68 45'),
('OUT','OuterLink','#ffa02e','STL SNN MTA PTC MEO WMR HBY TLP VIA CIV UNI PRN NMK',15.61,'6:00 24:00','6:00 24:00','15 15 15 15 15 15','15 15 15 15 15 15','70 60 72 48','70 60 72 48'),
('TMK','TāmakiLink','#2f7bff','GLI APR SHE MIS OKB BRI',13.85,'5:30 23:20','6:10 23:55','15 15 15 15 15 15','15 15 15 15 15 15','38 34 36 28','32 33 41 28')]
XY={'BRI': (26, 4), 'UNI': (26, 10), 'SKR': (26, 15), 'EDT': (26, 18), 'MTR': (26, 20), 'MWH': (26, 20.5), 'MEV': (26, 24.5), 'BME': (26, 26), 'TKG': (26, 31), 'CIV': (20, 10), 'KRD': (20, 15), 'VIA': (14, 4), 'WYN': (14, 1), 'GNR': (12, 15), 'TLP': (10, 4), 'GLY': (12, 17), 'KGL': (14, 21), 'SRJ': (13, 21), 'MOR': (11.4, 21.6), 'STL': (7, 26), 'SNN': (5, 26), 'WSP': (5, 18), 'PTC': (1, 18), 'MTA': (1, 26), 'MEO': (1, 11), 'PCB': (1, 7), 'WMR': (4, 8), 'HBY': (8, 4), 'BSA': (13, 26), 'SMA': (13, 31), 'VAL': (22, 24.5), 'BDO': (22, 26), 'DMA': (22, 31), 'DST': (22, 33), 'KHB': (28, 18), 'KPB': (31, 18), 'NMK': (35, 18), 'HOS': (28, 15), 'NMS': (35, 20), 'GSR': (35, 21), 'BMK': (35, 26), 'ROY': (35, 31), 'PRN': (33, 10), 'OKB': (38, 2), 'MIS': (44, 2), 'SHE': (49, 2), 'EAS': (45, 6), 'APR': (49, 10), 'GLD': (54, 10), 'GLI': (52, 20), 'RMG': (43, 20), 'MDB': (45, 20), 'SJN': (46, 20), 'GRL': (40, 26), 'ELL': (43, 29), 'PAN': (52, 29), 'MTW': (52, 31), 'SYL': (52, 34), 'PEN': (44, 31), 'CHU': (48, 37), 'ONE': (38, 37), 'OTA': (51, 40), 'OWA': (6, 31), 'ORA': (6, 33), 'NWA': (6, 34), 'STO': (11, 33), 'MES': (26, 33), 'HLL': (28, 33), 'RYS': (37, 33), 'OMN': (38, 33), 'NWB': (3, 34), 'TIT': (-4, 34), 'NLY': (-7, 34), 'AVO': (-4, 28), 'BLK': (-1, 28), 'RSB': (-7, 22), 'BBE': (3, 37), 'BHB': (1, 37), 'BHX': (-1, 37), 'GRB': (-4, 39), 'WSR': (18, 37), 'RIC': (22, 37), 'WKS': (26, 37), 'HBO': (28, 37), 'WKW': (22, 40), 'LYN': (9, 40)}
MID={'TLP-GNR': '10 13', 'EDT-KGL': '23 21', 'MWH-VAL': '', 'MEV-VAL': '', 'HOS-KPB': '', 'KHB-MTR': '', 'NMK-PRN': '35 12', 'BRI-PRN': '27 4', 'BRI-OKB': '28 2', 'OKB-EAS': '42 6', 'EAS-APR': '', 'SHE-APR': '51 4,51 8', 'APR-GLI': '52 13', 'GLD-GLI': '56 12,56 18,54 20', 'SJN-APR': '46 13', 'SJN-GLI': '', 'NMS-RMG': '', 'RMG-MDB': '', 'GRL-RMG': '43 23', 'GLI-PAN': '', 'SYL-CHU': '52 35,50 37', 'BLK-ORA': '4 33', 'OWA-ORA': '', 'STO-NWA': '10 34', 'SMA-STO': '', 'AVO-NLY': '-7 31', 'PTC-AVO': '-4 23', 'AVO-RSB': '-7 25', 'BHX-TIT': '', 'BHX-NLY': '-7.42 37,-7.42 35', 'BHB-GRB': '-1 39', 'BBE-WSR': '', 'WSR-RIC': '', 'DST-WSR': '', 'MES-WKS': '', 'WKS-WKW': '26 39,25 40', 'HBO-WKW': '28 38,26 40', 'TKG-HLL': '', 'DST-MES': '', 'SNN-MTA': '', 'STL-BSA': '', 'SRJ-BSA': '', 'ROY-PEN': '', 'PEN-MTW': '', 'OWA-SMA': '', 'HLL-RYS': '', 'ORA-STO': '', 'SRJ-MOR': '12 21', 'GLY-KGL': '14 19', 'GLY-WSP': '11 18', 'RIC-WKW': ''}
for k,(x,y) in XY.items():N[k]['x'],N[k]['y']=x,y
for k in E:
    E[k][1]=xyz(MID[k]) if k in MID else E[k][1]
COL={'18': '#ff8a1f', '20': '#c08bff', '22': '#ffd400', '24': '#3fa2ff', '25': '#ff4136', '27': '#3ecf5a', '30': '#ff7eb6', '64': '#b8e62e', '65': '#19d3e6', '66': '#d957ff', '67': '#c48a52', '68': '#35e0b0', '70': '#8d86ff', '74': '#ffe9a3', '75': '#b4c0cc', '76': '#9be8ff', 'CityLink': '#f0243f', 'InnerLink': '#12b25a', 'OuterLink': '#ff5a00', 'TāmakiLink': '#5b72ff'}
R=[(r[0],r[1],COL[r[1]],*r[3:]) for r in R]
# the last few hundred metres at a terminus or a stop off the main road, added to the street's own line
_e=lambda k:E[k][0] if k in E else E['-'.join(k.split('-')[::-1])][0]
V['68:HBO-ONE']=_e('HBO-ONE')+pt('.7876 .9227,.7862 .9251');V['66:PEN-MTW']=pt('.8143 .9079')+_e('PEN-MTW');V['CTY:CIV-KRD']=_e('CIV-KRD')+pt('.7622 .8560,.7618 .8537,.7588 .8560,.7591 .8577')
# lines that stop just short of a street they would otherwise cross in their last few metres: (route, last stop) -> how much
TRIM={('30','CIV'):1.5,('CityLink','KRD'):.8,('25','CIV'):1.1,('18','BRI'):1,('27','BRI'):.9,('70','BRI'):.9,('76','BRI'):.3,('22','VIA'):.5,('24','VIA'):.5,('64','NMK'):1.9,('OuterLink','NMK'):1.4,
('18','NLY'):.7,('22','NLY'):.7,('67','NLY'):.7,('68','NLY'):1.3,('20','STL'):1,('64','STL'):1.5,('OuterLink','STL'):.8,('30','ONE'):1,('74','ONE'):1,('68','ONE'):.5,('75','GLI'):.9,('TāmakiLink','GLI'):.9,('76','GLI'):.5,('65','GLI'):1,('74','GLI'):.9}
TRIM1={'67B':(.7,1)}   # and for one variant only
# INTERCHANGES are laid out by hand: the exact spot of every line's stop, so stops touch or sit in one straight run (level, upright or at 45
# degrees) and no link needs a bend. A line that finishes there is made longer or shorter along its own straight to reach its stop
# UN2 = the Universities' other stops, on Wellesley St; KR2 = Karanga-a-Hape's Symonds St end; KPB = Grafton
HUBS={'CIV':[('OuterLink', 20.42, 9.58), ('75', 20.42, 10), ('25', 20.42, 10.42), ('24', 20.42, 10.84), ('22', 20.42, 11.26), ('30', 20.42, 11.68), ('18', 20, 11.68), ('CityLink', 19.58, 11.68)],
'UNI':[('22', 24.74, 12.9), ('24', 25.16, 12.9), ('25', 25.58, 12.9), ('75', 26, 12.9), ('27', 26.42, 12.9), ('70', 26.84, 12.9)],
'UN2':[('OuterLink', 26, 9.58), ('27', 26.42, 9.58), ('70', 26.84, 9.58)],
'KR2':[('InnerLink', 24.32, 14.58), ('22', 24.74, 14.58), ('24', 25.16, 14.58), ('25', 25.58, 14.58), ('30', 24.32, 15)],
'WYN':[('20', 13.16, 1.6), ('75', 13.58, 1.6), ('CityLink', 14, 1.6)],
'BRI':[('TāmakiLink', 26.123, 3.283), ('76', 26.42, 3.58), ('InnerLink', 26.42, 4.42), ('27', 26.42, 6.1), ('70', 26.84, 6.1), ('18', 23.9, 6.1), ('CityLink', 23.586, 5.786)],
'KPB':[('70', 31.074, 16.886), ('InnerLink', 30.777, 17.183), ('75', 30.48, 17.48), ('30', 30.48, 18.42), ('64', 30.48, 18.84)],
'NMK':[('OuterLink', 34.16, 16.3), ('70', 33.3, 17.16), ('InnerLink', 33.3, 17.58), ('75', 33.3, 18), ('30', 33.3, 18.42), ('64', 33.3, 18.84)],
'GLI':[('65', 51.58, 20), ('75', 52, 20), ('TāmakiLink', 52.42, 20), ('76', 52.84, 20), ('74', 52.42, 20.42)],
'NLY':[('18', -7.42, 32.6), ('22', -7, 32.6), ('67', -6.58, 32.6), ('24', -7, 34), ('68', -7, 35.4)],
'ONE':[('68', 37.58, 36.58), ('67', 38, 36.58), ('30', 38.42, 36.58), ('74', 39.26, 37.42)],
'STL':[('20', 7.84, 24.566), ('22', 8.137, 24.863), ('64', 8.434, 25.16), ('65', 8.434, 25.58), ('OuterLink', 8.434, 26)],
'PAN':[('70', 52, 28.16), ('74', 52.42, 28.16)],
'SYL':[('66', 52, 33.4), ('74', 52.42, 33.4)],
'WKW':[('25', 20.8, 40), ('27', 20.8, 40.42)]}
NAMES=[('WYN','Wynyard Quarter'),('BRI','Waitematā'),('TLP','Three Lamps'),('HBY','Herne Bay'),('WMR','Westmere'),('PCB','Pt Chevalier Beach'),('PTC','Pt Chevalier'),('WSP','MOTAT'),('GLY','Grey Lynn'),('KRD','Karanga-a-Hape'),('CIV','Te Waihorotiu'),('UNI','Universities'),('PRN','Parnell'),('KPB','Grafton'),('NMK','Newmarket'),('MEV','Mt Eden'),('MWH','Maungawhau'),('KGL','Kingsland'),('MOR','Morningside'),('STL','St Lukes'),('MTA','Mt Albert'),('AVO','Avondale'),('RSB','Rosebank'),('NLY','New Lynn'),('BHB','Blockhouse Bay'),('NWB','New Windsor'),('OWA','Ōwairaka'),('BSA','Sandringham'),('BDO','Balmoral'),('BMK','Epsom'),('GRL','Greenlane'),('DMA','Mt Roskill'),('TKG','Three Kings'),('ROY','Royal Oak'),('ONE','Onehunga'),('HBO','Hillsborough'),('WKW','Waikowhai'),('LYN','Lynfield'),('RMG','Remuera'),('MDB','Meadowbank'),('GLI','Glen Innes'),('OKB','Ōkahu Bay'),('MIS','Mission Bay'),('SHE','St Heliers'),('EAS','Eastridge'),('GLD','Glendowie'),('ELL','Ellerslie'),('PAN','Panmure'),('SYL','Sylvia Park'),('PEN','Penrose'),('OTA','Ōtāhuhu')]
# places where a train station is a short walk from the buses (about 300 m at most): their name carries a train. Not Mt Eden (Maungawhau is its station), Meadowbank or Remuera, whose stations are nowhere near these routes
# names put by hand where the tightest fit reads wrongly: left edge and middle
PUTN={}
TRAIN={'BRI','CIV','KRD','KPB','NMK','PRN','MWH','KGL','MOR','MTA','AVO','NLY','GRL','ELL','PEN','PAN','GLI','SYL','ONE','OTA'}
# places with a ferry terminal a short walk away: the Downtown terminal is across Quay St from Waitematā. No other wharf is near these routes
FERRY={'BRI'}
# places that sit part way along a street: where on the drawing, where really, and which routes stop there
ALONG={'RMG':((39,20),(174.7985,-36.8809),{'75'}),'OKB':((40.6,2),(174.8150,-36.8505),{'TāmakiLink'}),'BSA':((13,27.8),(174.7370,-36.8894),{'24'}),'PRN':((34.2,11.2),(174.7811,-36.8563),{'InnerLink','OuterLink'})}
# places where a line passes over others that would otherwise hide it: route, service, from, to
OVER=[('22','22N',(7.95,25.05),(6.25,26.42)),('20','20',(12.25,3.98),(13.15,3.05))]
# Where two lines cross and only one of them is bending, build.py puts the bending one on top, so a curve is never cut. BENDS says which one
# wins where both bend, and TUCK hides a scrap of line that would show between two lines it passes under
BENDS=[('75','CityLink')]
BELOW=[('18',(20,10.2)),('75',(13.9,4.5)),('25',(22,24.5))]      # but these stay underneath: near here the lines on top are bending too
TUCK=[('75','75',(13.5,3.3),(14.1,4.75)),('CityLink','CTY',(19.75,9.6),(19.58,11.05)),('18','18',(20.02,9.75),(20,11.1))]
def fixlanes(lane):
    # the 27's two ends run into one: its eastern leg takes the lane that lines up with the western one
    for k in('TKG-HLL','HLL-HBO','HBO-WKW'):
        k=k if k in lane else '-'.join(k.split('-')[::-1]);w=next(q for q in lane if set(q.split('-'))=={'WKS','WKW'});same=(k.split('-')[1]=='WKW' or k in('TKG-HLL','HLL-HBO'))==(w.split('-')[1]=='WKW');assert list(lane[k])==['27'],k;lane[k]['27']=lane[w]['27']*(1 if same else -1)
SH={'CityLink':'City','InnerLink':'Inner','OuterLink':'Outer','TāmakiLink':'Tāmaki'}
LOOP='INN'
# places where lines pass each other and you can change between them (within about 200 m in real life): build.py works out where each stop goes
MEET={'AVO':['18','22','67'],'BDO':['25','64','65'],'BHB':['25','68'],'BMK':['30','65'],'GRL':['65','70'],'MWH':['25','27','64'],'MOR':['20','22'],'GLY':['18','20'],'HBO':['27','68'],'KRD':['InnerLink','18','CityLink'],'KGL':['20','22','24'],
'WSP':['18','65'],'MDB':['65','75'],'MTA':['22','66','OuterLink'],'MEV':['27','64'],'DMA':['25','66'],'PRN':['InnerLink','OuterLink'],'PTC':['66','OuterLink','18'],'ROY':['30','66'],'TKG':['27','66'],'TLP':['20','InnerLink','OuterLink'],'OWA':['24','66']}

# NAMES come in two levels: the main places are bigger and white, the rest smaller and grey. PASS are places buses only pass (no interchange,
# no station, not the end of a line): not written on the map, but still used to say where a bus is
MAIN={'WYN','BRI','CIV','KRD','UNI','NMK','PTC','KGL','STL','MTA','AVO','NLY','ONE','PAN','GLI','SYL','OTA','GRL','SHE','TLP','ROY','TKG','BDO','DMA','PCB'}
PASS={'HBY','WMR','NWB','BSA','RMG','OKB','MIS','EAS','GLD'}
PASSED=[n for n in NAMES if n[0] in PASS];NAMES=[n for n in NAMES if n[0] not in PASS]
SIZE={k:.8 if k in MAIN else .66 for k,_ in NAMES}
