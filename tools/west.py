# West Auckland frequent buses
exec(open('areakit.py',encoding='utf8').read())
N={};E={};R=[];NAMES=[];TT={};LABEL={};globals().update(XTR)
TITLE=('Auckland west','Frequent buses');VIEW=(-17,-5,62,46)
area("""
NWC 6121 8155 -2 4 Te Waiarohia Westgate
WGT 6095 8206 0 6 Westgate shops
HOB 6560 7930 9 2 Hobsonville
GRH 6854 7714 16 2 Greenhithe
CON 7283 7518 25 2 Constellation
MAS 6004 8408 -5 14 Massey
WAI 6102 8406 0 12 Waimumu
TRJ 6254 8446 3 14
LIN 6317 8473 6 14 Lincoln Rd
WHO 6290 8645 4 18 Waitākere Hospital
HEN 6311 8806 0 22 Henderson
JTA 6444 8861 4 22
TES 6467 8770 8 22 Te Atatū South
TAT 6515 8559 12 17 Te Atatū
TEA 6566 8395 12 11 Te Atatū Peninsula
KEL 6601 9051 7 29 Kelston
RIM 6702 9093 9 30
NLY 6841 9095 13 30 New Lynn
GLG 6270 9125 -4 28 Glengarry
GLE 6528 9104 3 33 Glen Eden
TIT 6548 9300 5 37 Titirangi
RSB 7000 8718 17 17
PTC 7113 8701 20 17 Pt Chevalier
MOT 7285 8677 25 17 MOTAT
GRN 7466 8647 30 17 Grey Lynn
KAH 7588 8577 35 17 Karanga-a-Hape
TWH 7624 8509 37 15 Te Waihorotiu
VUL 7647 8454 37 12 Lower Albert St
""","""
NWC-WGT;WGT-HOB|4 2;HOB-GRH;GRH-CON;WGT-MAS|-5 11;MAS-HEN|-5 17;WGT-WAI;WAI-TRJ|2 14;WGT-TRJ|3 9;TRJ-LIN;WGT-LIN|6 12
LIN-TAT|9 17;LIN-WHO|6 16;WHO-HEN;HEN-JTA;JTA-TES;TES-TAT|12 18;TAT-TEA;JTA-KEL|4 26;KEL-RIM|8 30;RIM-NLY;HEN-GLG|-4 26
GLG-GLE|-4 29,0 33;GLE-RIM|6 33;GLE-TIT|3 35;TIT-NLY|9 37,13 33;TAT-RSB;RSB-PTC;PTC-MOT;MOT-GRN;GRN-KAH;RSB-KAH|19 19,33 19;KAH-TWH;TWH-VUL
""",[
('WX1','WX1','NWC WGT LIN TAT RSB KAH TWH VUL','WX1','5:15','23:45','15 10 10 10 15 15',34,0),
('11T','11','NWC WGT TRJ LIN TAT RSB PTC MOT GRN KAH TWH VUL','11T','5:30','23:15','60 30 30 30 40 60',22,0),
('11W','11','NWC WGT WAI TRJ LIN TAT RSB PTC MOT GRN KAH TWH VUL','11W','5:45','23:30','60 30 30 30 40 60',22,0),
('12','12','HEN MAS WGT HOB GRH CON','12','5:30','23:00','30 15 15 15 20 30',25,2),
('13','13','HEN JTA TES TAT TEA','13','5:45','23:10','30 15 15 15 20 30',21,4),
('14','14','LIN WHO HEN JTA KEL RIM NLY','14','5:40','23:15','30 15 15 15 20 30',20,6),
('15','15','HEN GLG GLE RIM NLY','15','5:50','23:05','30 15 15 15 20 30',21,1),
('17','17','GLE TIT NLY','17','5:55','23:00','30 15 15 15 20 30',21,3)],
{'WX1':'#17ad62','11':'#ff4136','12':'#19d3e6','13':'#ffd400','14':'#c08bff','15':'#ff8a1f','17':'#3fa2ff'})
PIN={'NLY':[('14','x',13),('15','x',13),('17','y',30.84)],'TAT':[('11','x',12),('WX1','x',12),('13','y',16.58)],'WGT':[('WX1','s',6),('11','s',6),('12','t',-7.188)],'LIN':[('WX1','s',21.8),('11','s',21.8),('14','y',15.197)],'HEN':[('12','y',22),('15','y',22),('13','x',1.2),('14','x',1.2)],
'KAH':[('11','t',19),('WX1','t',19)],'TWH':[('11','y',14),('WX1','y',14)]}
HUBAT=['WGT','CON','LIN','TAT','HEN','GLE','NLY','KAH','TWH','NWC']
