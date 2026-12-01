// 九星気学の吉方位と暦の吉日を、見る人の端末の中だけで計算する。
(function(){
const STAR=['','一白水星','二黒土星','三碧木星','四緑木星','五黄土星','六白金星','七赤金星','八白土星','九紫火星'];
const EL={1:'水',2:'土',3:'木',4:'木',5:'土',6:'金',7:'金',8:'土',9:'火'};
const GEN={'水':'木','木':'火','火':'土','土':'金','金':'水'};
const DIRS=['N','NE','E','SE','S','SW','W','NW'];
const DJ={N:'北',NE:'北東',E:'東',SE:'南東',S:'南',SW:'南西',W:'西',NW:'北西',C:'中央'};
const OPP={N:'S',S:'N',E:'W',W:'E',NE:'SW',SW:'NE',SE:'NW',NW:'SE'};
const ORDER=['C','NW','W','NE','S','N','SW','E','SE'];
const BR_DIR=['N','NE','NE','E','SE','SE','S','SW','SW','W','NW','NW'];
const CITY={tokyo:[35.681,139.767],nagoya:[35.170,136.882],osaka:[34.702,135.495],fukuoka:[33.590,130.420],sendai:[38.260,140.882],sapporo:[43.068,141.350]};
const rad=Math.PI/180;

function sunLon(ms){ // 太陽黄経（度）。ms は UTC のミリ秒
  const jd=ms/864e5+2440587.5, T=(jd-2451545)/36525;
  const L0=280.46646+36000.76983*T+0.0003032*T*T;
  const M=(357.52911+35999.05029*T-0.0001537*T*T)*rad;
  const C=(1.914602-0.004817*T-0.000014*T*T)*Math.sin(M)+(0.019993-0.000101*T)*Math.sin(2*M)+0.000289*Math.sin(3*M);
  const om=(125.04-1934.136*T)*rad;
  let l=L0+C-0.00569-0.00478*Math.sin(om);
  return ((l%360)+360)%360;
}
// 節月：0=寅月（立春〜）… 11=丑月。その日の終わり（日本時間23:59）で判定する
function sekki(y,m,d){
  const ms=Date.UTC(y,m-1,d,14,59);
  return Math.floor((((sunLon(ms)-315)%360)+360)%360/30);
}
function kiYear(y,m,d){const i=sekki(y,m,d);return (m<=2&&i>=10)?y-1:y}
function yearStar(Y){const s=(11-(Y%9))%9;return s===0?9:s}
function monthStar(ys,idx){
  const start=[1,4,7].includes(ys)?8:[3,6,9].includes(ys)?5:2;
  return ((((start-1-idx)%9)+9)%9)+1;
}
function board(c){const b={};ORDER.forEach((p,k)=>{b[p]=((c-1+k)%9)+1});return b}
function goodPair(h,s){
  if(s===5||s===h)return false;
  if(h===5)return EL[s]==='土'||EL[s]==='火'||EL[s]==='金';
  return EL[h]===EL[s]||GEN[EL[h]]===EL[s]||GEN[EL[s]]===EL[h];
}
function judge(b,h,haDir){ // 方位ごとに 吉/凶 と理由
  const pos={};DIRS.forEach(d=>pos[b[d]]=d);
  const res={};
  DIRS.forEach(d=>{
    const s=b[d],why=[];
    if(s===5)why.push('五黄殺');
    if(b[OPP[d]]===5)why.push('暗剣殺');
    if(s===h)why.push('本命殺');
    if(pos[h]&&OPP[pos[h]]===d)why.push('本命的殺');
    if(d===haDir)why.push('破');
    res[d]={star:s,bad:why,good:!why.length&&goodPair(h,s)};
  });
  return res;
}
function bearing(a,b,c,d){
  const y=Math.sin((d-b)*rad)*Math.cos(c*rad);
  const x=Math.cos(a*rad)*Math.sin(c*rad)-Math.sin(a*rad)*Math.cos(c*rad)*Math.cos((d-b)*rad);
  return ((Math.atan2(y,x)/rad)+360)%360;
}
function sector(t){ // 東西南北は30度、四隅は60度
  if(t>=345||t<15)return'N';if(t<75)return'NE';if(t<105)return'E';if(t<165)return'SE';
  if(t<195)return'S';if(t<255)return'SW';if(t<285)return'W';return'NW';
}
function km(a,b,c,d){const R=6371,x=Math.sin((c-a)*rad/2)**2+Math.cos(a*rad)*Math.cos(c*rad)*Math.sin((d-b)*rad/2)**2;return 2*R*Math.asin(Math.sqrt(x))}
const MANBAI=[[1,6],[9,2],[0,3],[3,4],[5,6],[9,6],[0,7],[3,8],[9,6],[9,10],[11,0],[3,0]];
function kichijitsu(from,days){
  const out=[];
  for(let i=0;i<days;i++){
    const t=new Date(from.getTime()+i*864e5);
    const y=t.getFullYear(),m=t.getMonth()+1,d=t.getDate();
    const n=Math.round((Date.UTC(y,m-1,d)-Date.UTC(2000,0,1))/864e5);
    const kz=(((n+54)%60)+60)%60, br=kz%12, idx=sekki(y,m,d), season=Math.floor(idx/3);
    const tags=[];
    if(kz===[14,30,44,0][season])tags.push('天赦日');
    if(MANBAI[idx].includes(br))tags.push('一粒万倍日');
    if(tags.length)out.push({m,d,w:'日月火水木金土'[t.getDay()],tags});
  }
  return out;
}
function grid(j,c){
  const cell=(d)=>{const r=j[d];const cls=r.good?'good':(r.bad.length?'bad':'');
    return `<div class="${cls}"><span>${DJ[d]}</span><b>${STAR[r.star].slice(0,2)}</b>${r.bad.length?'<span>'+r.bad[0]+'</span>':(r.good?'<span>吉</span>':'')}</div>`};
  return `<div class="ban">${cell('SE')}${cell('S')}${cell('SW')}${cell('E')}<div class="c"><span>中央</span><b>${STAR[c].slice(0,2)}</b></div>${cell('W')}${cell('NE')}${cell('N')}${cell('NW')}</div>`;
}
function run(lat,lng){
  const v=document.getElementById('bd').value; if(!v)return;
  const [by,bm,bdd]=v.split('-').map(Number);
  const h=yearStar(kiYear(by,bm,bdd));
  const g=monthStar(h,sekki(by,bm,bdd));
  const now=new Date(), ny=now.getFullYear(), nm=now.getMonth()+1, nd=now.getDate();
  const Y=kiYear(ny,nm,nd), idx=sekki(ny,nm,nd);
  const ys=yearStar(Y), ms=monthStar(ys,idx);
  const yb=board(ys), mb=board(ms);
  const yj=judge(yb,h,OPP[BR_DIR[((Y-4)%12+12)%12]]);
  const mj=judge(mb,h,OPP[BR_DIR[(idx+2)%12]]);
  const goodM=DIRS.filter(d=>mj[d].good);
  const want=document.getElementById('ki').value;
  const list=SPOTS.map(s=>({...s,dir:sector(bearing(lat,lng,s.lat,s.lng)),dist:km(lat,lng,s.lat,s.lng)}))
    .filter(s=>s.dist>2);
  const hit=list.filter(s=>goodM.includes(s.dir)).map(s=>({...s,both:yj[s.dir].good,match:want&&s.ki.includes(want)}))
    .sort((a,b)=>(b.match-a.match)||(b.both-a.both)||(a.dist-b.dist));
  const goodTxt=goodM.length?goodM.map(d=>DJ[d]+(yj[d].good?'（年も吉）':'')).join('、'):'なし';
  let html=`<div class="form"><p style="margin:0">あなたの本命星は <b>${STAR[h]}</b>、月命星は <b>${STAR[g]}</b>。</p>
  <p style="margin:8px 0 0">今月（${STAR[ms]}が中央の月）の吉方位：<b>${goodTxt}</b></p>${grid(mj,ms)}
  <p class="note" style="margin:0">上が南。金色が今月の吉方位、灰色は避けたい方位。</p></div>`;
  if(hit.length){
    html+=`<h2 class="serif" style="margin-top:26px">今行くなら</h2><div class="grid">`+hit.map(s=>`<a class="card" href="../spots/${s.id}/"><div class="bd" style="color:var(--ink)">
      <div class="serif" style="font-size:20px;font-weight:700">${s.name}</div>
      <div class="note">${s.pref}・出発地から${DJ[s.dir]}へ約${Math.round(s.dist)}km${s.both?'・年盤でも吉':''}</div>
      <div class="tags">${s.ki.map(k=>`<span class="tag ki">${k}</span>`).join('')}</div></div></a>`).join('')+`</div>`;
  }else{
    const near=list.sort((a,b)=>a.dist-b.dist)[0];
    html+=`<p style="margin-top:22px">今月の吉方位にある気場は、まだ載っていない。掲載を増やしていくので、また見に来てほしい。${near?`いちばん近いのは <a href="../spots/${near.id}/">${near.name}</a>（${DJ[near.dir]}へ約${Math.round(near.dist)}km）。`:''}</p>`;
  }
  const kj=kichijitsu(new Date(ny,nm-1,nd),60);
  html+=`<h2 class="serif" style="margin-top:26px">これから60日の吉日</h2><p>`+(kj.map(k=>`<span class="pill">${k.m}/${k.d}（${k.w}）${k.tags.join('・')}</span>`).join(' ')||'なし')+`</p>`;
  document.getElementById('res').innerHTML=html;
  document.getElementById('res').scrollIntoView({behavior:'smooth'});
}
document.getElementById('go').addEventListener('click',()=>{
  const f=document.getElementById('from').value;
  if(f==='geo'){
    if(!navigator.geolocation){run(...CITY.tokyo);return}
    navigator.geolocation.getCurrentPosition(p=>run(p.coords.latitude,p.coords.longitude),
      ()=>{document.getElementById('res').innerHTML='<p>現在地を取得できなかったので、東京から計算した。</p>';run(...CITY.tokyo)});
  }else run(...CITY[f]);
});
window.__kyusei={yearStar,monthStar,sekki,kiYear,board,judge,kichijitsu,sunLon};
})();
