# 검산: calc.js와 별개로 분수 계산으로 다시 짜서 비교 + 법 조문 경계값 확인
import json,subprocess,random,sys
from fractions import Fraction as F
sys.stdout.reconfigure(encoding='utf8')
V=dict(retail=F(15,100),food=F(15,100),make=F(1,5),delivery=F(1,5),lodging=F(1,4),service=F(3,10),pro=F(2,5))
def tax(c):
    s,b=F(c['sales']),F(c['buy']); y=s*12/c['months']; b+=s*F(str(c['feeRate'])); card=min(s*F(str(c['cardShare']))*F(13,1000),F(10**7))
    if c['type']=='simple': return F(0) if y<48000000 else max(F(0),s*V[c['biz']]/10-b/200-card)
    d=(s-b)/11
    if y/F(11,10)>10**9: card=F(0)
    return max(F(0),d-card) if d>0 else F(0)
def c(t,z,s,b,card=1,fee=0,m=12): return dict(type=t,biz=z,sales=s,buy=b,cardShare=card,feeRate=fee,months=m)
W=10000
named={
'간이 소매 4,000만':c('simple','retail',4000*W,2500*W),
'간이 소매 6,000만·매입4,000만·전부 카드':c('simple','retail',6000*W,4000*W),
'  같은 조건·카드 0%':c('simple','retail',6000*W,4000*W,0),
'간이 미용 7,000만·매입1,000만·카드90%':c('simple','service',7000*W,1000*W,.9),
'일반 소매 1.2억·매입8,400만':c('general','retail',12000*W,8400*W),
'일반 음식점 1.2억·매입3,600만·수수료15%':c('general','food',12000*W,3600*W,1,.15),
'일반 매입 거의 없음 8,000만·카드0%':c('general','service',8000*W,0,0),
'경계 4,799만':c('simple','service',4799*W,0,0),'경계 4,800만':c('simple','service',4800*W,0,0),
'6개월 영업 2,500만(연 5,000만 환산)':c('simple','service',2500*W,0,0,0,6)}
random.seed(1)
R=[c(random.choice(['simple','general']),random.choice(list(V)),random.randrange(100,200000)*W,random.randrange(0,150000)*W,random.choice([0,.3,.5,.9,1]),random.choice([0,.03,.06,.15]),random.randint(1,12)) for _ in range(5000)]
allc=list(named.values())+R
js="const v=require('./calc.js');let s='';process.stdin.on('data',d=>s+=d).on('end',()=>console.log(JSON.stringify(JSON.parse(s).map(v.calc))))"
out=json.loads(subprocess.run(['node','-e',js],input=json.dumps(allc),capture_output=True,text=True,check=True).stdout)
bad=[(a,o['tax'],float(tax(a))) for a,o in zip(allc,out) if abs(o['tax']-float(tax(a)))>.5]
short=[o for o in out if o['tax']>0 and o['rate']<10 and o['saved']+.5<o['tax']]
over=[(a,o) for a,o in zip(allc,out) if o['tax']>o['now']+.5]
print('비교',len(allc),'건, 다른 값',len(bad),'건, 추천 비율로 모았는데 모자란 경우',len(short),'건, 10%로도 모자란 경우',len(over),'건'); print(bad[:2],over[:1])
for k,o in zip(named,out): print(f"{k}: 낼 세금 {o['tax']/W:,.1f}만 | 10% 모으기 {o['now']/W:,.0f}만 | 추천 {o['rate']}% → {o['saved']/W:,.1f}만 | {o['note']}")
assert not bad and not short
