# Waiheke Island frequent buses
exec(open('areakit.py',encoding='utf8').read())
N={};E={};R=[];NAMES=[];TT={};LABEL={};globals().update(XTR)
TITLE=('Waiheke Island','Frequent buses');VIEW=(-7,-8,54,27)
area("""
MAT 9920 7801 2 4 Matiatia
ONR 10090 7825 9 4 Oneroa
SUR 10258 7932 14 9 Surfdale
OST 10514 7950 22 9 Ostend
ONT 10778 7935 33 9 Onetangi
FTH 10813 7885 38 4 Fourth Ave
SEV 10725 7872 32 2 Seventh Ave
""","""
MAT-ONR;ONR-SUR;SUR-OST;OST-ONT|25 12,30 12;ONT-FTH;FTH-SEV|36 2
""",[
('50A','50','MAT ONR SUR OST ONT FTH SEV','50A','5:30','23:00','60 30 30 30 30 60',26,0),
('50B','50','MAT ONR SUR OST ONT FTH','50B','5:45','23:15','60 30 30 30 30 60',26,0)],
{'50':'#19d3e6'})
HUBAT=['MAT']
