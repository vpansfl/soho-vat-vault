# 가상의 간이과세자 1만 곳으로 모으기 규칙 4가지를 비교. 값은 모두 정한 가정이며 실제 고객이 아님
import numpy as np,json,subprocess,sys
sys.stdout.reconfigure(encoding='utf8')
N=10000; g=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 7)
Z=['retail','make','lodging','service','pro']; V=np.array([.15,.2,.25,.3,.4])
z=g.integers(0,5,N); est=g.uniform(4800,10400,N)*1e4; buy=g.uniform(.1,.7,N); card=g.uniform(.5,1,N)
start=g.integers(1,13,N)                                   # 모으기를 시작한 달
real=est*np.clip(g.normal(1,.2,N),.4,1.6)                  # 실제 매출은 예상과 다름(표준편차 20%)
rbuy=np.clip(buy+g.normal(0,.1,N),0,.9); rcard=np.clip(card+g.normal(-.05,.1,N),0,1)  # 매입·카드 비율 입력 오차
w=g.dirichlet(np.full(12,12.),N); flow=real[:,None]*w      # 달마다 들쭉날쭉한 입금
def tax(s,b,c,free=True):
    t=np.maximum(0,s*V[z]*.1-s*b*.005-np.minimum(s*c*.013,1e7)); return np.where(s<48e6,0,t) if free else t
up=lambda r:np.clip(np.ceil(r*200-1e-9)/200,0,.1)          # 0.5% 단위 올림, 최대 10%
T=tax(real,rbuy,rcard); goal=tax(est,buy,card)*1.2; on=np.arange(1,13)[None]>=start[:,None]
def run(k):
    if k=='10': return (flow*on).sum(1)*.1
    if k=='v1': return (flow*on).sum(1)*up(goal/est)
    left=est*(13-start)/12
    if k=='v2': return (flow*on).sum(1)*up(goal/left)
    if k[:2]=='v4':                                           # 상반기 시작은 남은 기간 반영 + 여유분, 하반기 시작은 10%
        r=np.where(start<=6,up(tax(est,buy,card)*(1+float(k[2:]))/left),.1); return (flow*on).sum(1)*r
    # v3: 달마다 지난달까지의 실제 입금으로 1년 매출을 다시 예상하고, 남은 달에 맞춰 비율을 고침
    # v3a는 예상 매출이 4,800만 원 아래로 잠깐 내려가면 목표를 0원으로 봄, v3b는 그래도 계속 모음
    s=np.zeros(N)
    for m in range(12):
        ratio=flow[:,:m].sum(1)/(est*m/12) if m>=3 else np.ones(N)   # 처음 석 달은 자료가 적어 입력값 사용
        rest=est*(12-m)/12*ratio; y=(flow[:,:m].sum(1) if m>=3 else est*m/12)+rest
        need=np.maximum(0,tax(y,buy,card,k=='v3a')*1.2-s)
        s+=np.where(on[:,m],flow[:,m]*up(need/rest),0)
    return s
# 계산식이 화면과 같은지 1,000곳 대조
js="const v=require('./calc.js');let s='';process.stdin.on('data',d=>s+=d).on('end',()=>console.log(JSON.stringify(JSON.parse(s).map(x=>v.calc(x).tax))))"
A=[dict(type='simple',biz=Z[z[i]],sales=est[i],buy=est[i]*buy[i],feeRate=0,cardShare=card[i]) for i in range(1000)]
o=np.array(json.loads(subprocess.run(['node','-e',js],input=json.dumps(A),capture_output=True,text=True,check=True).stdout)); assert np.abs(o-tax(est,buy,card)[:1000]).max()<1; print('화면 계산식과 1,000곳 일치')
pay=T>0; print('낼 세금이 있는 가게',pay.sum())
for k in('10','v1','v2','v3a','v3b','v4.2','v4.3','v4.4'):
    s=run(k); sh=(s+.5<T)&pay; ex=s-T
    early=pay&(start<=6); late=pay&(start>=7)
    print(k,'모자란 비율 %.1f%%'%(sh.sum()/pay.sum()*100),'| 1월 시작 %.1f%%'%(sh[pay&(start==1)].mean()*100),'| 7월 이후 시작 %.1f%%'%(sh[late].mean()*100),'| 1~6월 %.1f%%'%(sh[early].mean()*100),'| 여윳돈 확보 상반기 평균 %.0f만'%(((flow*on).sum(1)*.1-s)[start<=6].mean()/1e4),'| 모은 돈 평균 %.0f만'%(s.mean()/1e4),'| 남는 돈 중앙값 %.0f만'%(np.median(ex[pay])/1e4),'| 모자란 금액 중앙값 %.0f만'%(np.median(-ex[sh])/1e4 if sh.any() else 0))
    cap=late&(goal/(est*(13-start)/12)>.1); print('   10%% 상한에 걸린 하반기 시작 가게 %.1f%%, 그중 모자람 %.1f%% | 상한에 안 걸린 가게 전체 모자람 %.1f%%'%(cap.sum()/late.sum()*100,sh[cap].mean()*100,sh[pay&~(goal/(est*(13-start)/12)>.1)].mean()*100))
