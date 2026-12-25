# South and East Auckland frequent buses
exec(open('areakit.py',encoding='utf8').read())
N={};E={};R=[];NAMES=[];TT={};LABEL={};globals().update(XTR)
TITLE=('Auckland south and east','Frequent buses');VIEW=(-8,-5,66,48)
area("""
ONE 7848 9242 4 10 Onehunga
MTC 7996 9690 8 20 Māngere
OTH 8338 9469 16 12 Ōtāhuhu
OTT 8444 9430 20 12 Ōtāhuhu town
SYL 8403 9158 20 6 Sylvia Park
PAP 8500 9785 20 20 Papatoetoe
OTR 8725 9625 28 17 Ōtara
MIT 8748 9514 28 14 MIT
BTJ 9128 9421 40 13
BOT 9123 9325 40 10 Botany
ORM 9230 9601 43 17 Ormiston
MNK 8785 9935 28 26 Manukau
MNS 8855 9970 28 28
MNW 8955 10235 33 33 Manurewa
TKN 9195 10435 35.500 35.500 Takaanini
PPK 9463 10649 38 38 Papakura
PUH 8552 9888 18 27 Puhinui
CLE 8680 10340 20 33 Clendon
HBR 8794 9358 32 9 Highbrook
APT 7911 10063 6 31 Airport
PAN 8501 8984 26 0 Panmure
PKR 8739 9112 30 4 Pakūranga
HOW 9336 8966 44 1 Howick
COO 9282 9179 44 6 Cook St
LIT 9403 9070 48 6 Litten Rd
""","""
ONE-MTC|4 16;MTC-OTH;OTH-OTT;OTT-SYL;MTC-PAP;PAP-OTR|22 20,25 17;MIT-OTR;OTR-BTJ|30 17,34 13;BTJ-BOT;BTJ-ORM|40 14
ORM-MNK|40 20,36 20,30 26;PAP-MNK|26 26;OTT-MNK|24 16,24 22;OTR-MNK;MNK-MNS;MNS-MNW;MNW-TKN;TKN-PPK;MNS-CLE|26 30,23 30
CLE-MNW|22 35,31 35;PUH-CLE|18 31;HBR-PUH|32 20,29 23,20 23,18 25;MNK-PUH|24 26,23 27;PUH-APT|10 27;MTC-APT|8 22,4 26,4 29
BOT-PKR|36 10;PKR-PAN;PKR-HOW|33 1;BOT-COO;COO-HOW;BOT-LIT|44 10;LIT-HOW|48 1
""",[
('31','31','BOT BTJ OTR PAP MTC','31','5:40','23:00','30 15 15 15 20 30',21,0),
('32','32','SYL OTT OTH MTC','32','5:45','23:10','30 15 15 15 20 30',20,3),
('33','33','OTH OTT MNK MNS MNW TKN PPK','33','5:15','23:15','30 15 15 15 20 30',22,5),
('35','35','BOT BTJ ORM MNK','35','5:50','23:05','30 15 15 15 20 30',23,2),
('36','36','ONE MTC PAP MNK','36','5:35','23:00','30 15 15 15 20 30',21,4),
('37','37','HBR PUH CLE MNW','37','5:30','22:50','30 15 15 15 20 30',22,1),
('38','38','ONE MTC APT','38','4:55','23:45','20 15 15 15 20 30',24,6),
('39','39','MIT OTR MNK MNS CLE MNW','39','5:45','22:55','30 15 15 15 20 30',21,3),
('AIR','AIR','APT PUH MNK','AIR','4:40','23:50','10 10 10 10 15 20',30,0),
('70','70','BOT PKR PAN','70','5:20','23:30','15 8 10 8 12 15',25,0),
('72C','72','BOT COO HOW PKR PAN','72C','5:35','23:05','60 30 30 30 40 60',23,3),
('72M','72','BOT LIT HOW PKR PAN','72M','5:50','23:20','60 30 30 30 40 60',23,3)],
{'31':'#19d3e6','32':'#ffd400','33':'#ff4136','35':'#b8e62e','36':'#3fa2ff','37':'#d957ff','38':'#c48a52','39':'#35e0b0','AIR':'#ff9430','70':'#8d86ff','72':'#ff7eb6'})
SIDE={'OTH':(-1,-1),'OTT':(0,1)}
HUBAT=['ONE','MTC','OTH','OTT','PAP','OTR','BOT','MNK','MNW','PUH','CLE','APT','PAN','PKR']
PIN={'BOT':[('72','x',40),('70','x',40),('31','y',10.84),('35','y',10)],'MTC':[('31','x',8.42),('36','x',8.42),('32','t',-11.58),('38','s',27.406)],'OTH':[('32','x',16.8),('33','x',16.8)],'OTT':[('32','x',19),('33','x',19)],'PAP':[('31','x',19),('36','x',19)],
'MNK':[('39','y',25.684),('33','y',26),('AIR','x',27.264),('36','x',27.264),('35','t',1.896)],'MNW':[('33','s',66),('39','t',-.594),('37','t',-.594)],'CLE':[('37','s',54.4),('39','s',54.4)],'PKR':[('70','s',32),('72','s',32)]}
