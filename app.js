const $=i=>document.getElementById(i),f=$('f'),o=$('o'),ex=$('ex');
const E=[['1인 미용실',{type:'simple',biz:'service',sales:7000,buy:1000,fee:0,card:90}],['작은 온라인 가게',{type:'simple',biz:'retail',sales:3000,buy:2000,fee:6,card:100}],['큰 온라인 가게',{type:'general',biz:'retail',sales:12000,buy:8400,fee:6,card:100}],['배달 음식점',{type:'general',biz:'retail',sales:12000,buy:3600,fee:15,card:100}]];
const m=v=>{v=Math.round(v/1e4);const u=Math.floor(v/1e4),r=v%1e4;return u?u+'억 '+(r?r.toLocaleString()+'만 ':'')+'원':v.toLocaleString()+'만 원'};
function draw(){
 const d=Object.fromEntries(new FormData(f));$('bz').style.visibility=d.type==='general'?'hidden':'';
 if(!f.checkValidity()){o.innerHTML='<p>빈칸 없이 넣어 주세요. 매출은 0보다 커야 하고, 수수료는 60%까지, 카드 매출은 100%까지 넣을 수 있습니다.</p>';return}
 const r=VAT.calc({type:d.type,biz:d.biz,sales:d.sales*1e4,buy:d.buy*1e4,feeRate:d.fee/100,cardShare:d.card/100,margin:.2});
 let s='';
 if(r.note==='exempt')s='간이과세자는 1년 매출이 4,800만 원 미만이면 부가세를 내지 않습니다. 신고는 해야 합니다.';
 else if(r.note==='switch')s='1년 매출이 1억 400만 원 이상이면 일반과세자로 바뀔 수 있어, 그때 다시 계산해야 합니다.';
 else if(r.tax<1)s='지금 조건이면 낼 부가세가 없습니다. 매출이나 매입이 바뀌면 다시 계산하세요.';
 else if(r.goal>r.now)s='입금액의 10%를 모아도 여유분까지 채우기 어렵습니다. 모자랄 금액을 따로 준비해야 합니다.';
 const top=Math.max(r.now,r.saved,r.tax,1),b=(n,v,c)=>`<div class="bar"><span>${n}</span><b>${m(v)}</b></div><div class="t"><i style="width:${v/top*100}%;background:${c}"></i></div>`;
 o.innerHTML=`<small>입금액에서 모을 비율</small><div class="big">${r.rate}%</div>`+b('낼 것으로 보이는 부가세',r.tax,'#f0a020')+b(r.rate+'%로 모이는 돈',r.saved,'#3182f6')+b('10%로 모이는 돈',r.now,'#b0b8c1')+(r.free>=1e4?`<p class="say">10%로 모을 때보다 <b>${m(r.free)}</b>을 사업에 더 쓸 수 있습니다.</p>`:'')+(s?`<p class="m">${s}</p>`:'');
}
const press=(p,n)=>[...p.children].forEach((b,i)=>b.setAttribute('aria-pressed',i===n));
E.forEach((e,i)=>{const b=document.createElement('button');b.type='button';b.textContent=e[0];b.onclick=()=>{for(const k in e[1])f.elements[k].value=e[1][k];press(ex,i);draw()};ex.append(b)});
f.oninput=()=>{press(ex,-1);draw()};f.onsubmit=e=>e.preventDefault();ex.children[0].click();
const R=[['지금의 10% 방식','누구나 입금액의 10%',[11,0,23]],['v1 같은 비율','언제 시작해도 1년 기준 비율',[69,41,97]],['v2 남은 기간 반영','늦게 시작할수록 비율을 올림',[20,5,36]],['v3 매달 재계산','매달 비율을 다시 정함',[26,14,38]],['v4 시작 시기로 나눔','1~6월은 v2, 7월부터는 10%',[14,5,23]]];
const T=['v4는 모자란 가게를 69%에서 14%로 줄입니다. 10% 방식의 11%보다는 조금 높지만, 상반기에 시작한 가게는 평균 455만 원을 덜 묶어 둡니다.','상반기에는 남은 기간을 반영하면 5%까지 줄어듭니다. 매달 다시 계산하면 많이 모은 만큼 비율이 내려가 여유분이 사라졌습니다.','하반기에는 모을 기간이 짧아 10%를 모아도 23%가 모자랍니다. 부족할 금액을 먼저 알려 주는 안내가 필요합니다.'];
const box=$('sim');R.forEach((r,i)=>box.insertAdjacentHTML('beforeend',`<div class="r v${i}"><b>${r[0]}<span>${r[1]}</span></b><div><i></i><strong></strong></div></div>`));
const show=n=>{press($('tab'),n);R.forEach((r,i)=>{const e=box.children[i];e.querySelector('i').style.width=r[2][n]*.84+'%';e.querySelector('strong').textContent=r[2][n]+'%'});$('sc').textContent=T[n]};
[...$('tab').children].forEach((b,i)=>b.onclick=()=>show(i));show(0);
$('bar').oninput=e=>{$('bf').style.clipPath=`inset(0 ${100-e.target.value}% 0 0)`;$('ln').style.left=e.target.value+'%'};
