// 부가세 목표 금액 계산 (1년 기준, 단위: 원). 참고용이며 신고 금액이 아님.
// 근거: 부가가치세법 제37·46·61·63·69조, 같은 법 시행령 제88·111조
(function(g){
const RATE={retail:.15,food:.15,make:.20,delivery:.20,lodging:.25,service:.30,pro:.40}; // 시행령 제111조 2항
const CARD_RATE=.013, CARD_CAP=10000000, EXEMPT=48000000, SIMPLE_MAX=104000000, CARD_SALES_MAX=1000000000;
// sales: 부가세 포함 매출, buy: 세금계산서·카드로 증빙한 매입(부가세 포함, 수수료 제외)
// feeRate: 판매·배달 수수료율(세금계산서를 받는다고 가정), cardShare: 카드·현금영수증·플랫폼 결제 비율
function calc(i){
  const months=i.months||12, yearly=i.sales/months*12;
  const fee=i.sales*(i.feeRate||0), buy=i.buy+fee, deposit=i.sales-fee;
  let tax,steps,note='ok';
  if(i.type==='simple'){
    const out=i.sales*RATE[i.biz]*.1, inn=buy*.005, card=Math.min(i.sales*i.cardShare*CARD_RATE,CARD_CAP);
    steps={out,inn,card}; tax=Math.max(0,out-inn-card);
    if(yearly<EXEMPT){tax=0;note='exempt';}
    else if(yearly>=SIMPLE_MAX) note='switch';
  }else{
    const out=i.sales/11, inn=buy/11, before=out-inn;
    const ok=yearly/1.1<=CARD_SALES_MAX;
    const card=ok?Math.min(i.sales*i.cardShare*CARD_RATE,CARD_CAP):0;
    steps={out,inn,card}; tax=before<=0?0:Math.max(0,before-card);
    if(before<0) note='refund';
  }
  const now=deposit*.1, goal=tax*(1+(i.margin==null?.2:i.margin));
  // 추천 비율: 0.5% 단위로 올림, 10%를 넘지 않음. 낼 돈이 없으면 0
  const rate=goal<=0?0:Math.min(10,Math.ceil(goal/deposit*100/.5-1e-9)*.5);
  return {tax,steps,deposit,now,goal,rate,saved:deposit*rate/100,free:now-deposit*rate/100,note,yearly};
}
g.VAT={calc,RATE,EXEMPT,SIMPLE_MAX}; if(typeof module!=='undefined') module.exports=g.VAT;
})(typeof window!=='undefined'?window:globalThis);
