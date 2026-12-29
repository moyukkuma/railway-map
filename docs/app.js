/* 鉄道路線図マップ（MapLibre GL JS + PMTiles）
   データはすべて tools/build.py が src/ から作る。国や地域を足しても、このファイルの変更はいらない。 */
import * as maplibregl from './vendor/maplibre-gl.mjs';
const $=i=>document.getElementById(i),esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
/* 「選ぶモード」：計画ツール（rail-blueprint）の中に ?pick で表示されたとき。路線と駅をタッチすると、ツールに知らせる */
const PICK=parent!==window&&new URLSearchParams(location.search).has('pick'),post=m=>parent.postMessage({rail:1,...m},location.origin);
if(PICK)document.body.classList.add('pick');
let ext={type:'FeatureCollection',features:[]};
const LAND='#f7f8f5',INK='#14211f',FONT=['Noto Sans Bold'];
/* ---- 線の描き方。[色, 太さ, 破線(px), 丸い端]。色 null は路線の色 ---- */
const STYLE={
 unbuilt:[[LAND,6],[0,3,[9,4,2,4]]],abolished:[[LAND,6.5],[0,4,[8,5]]],planned:[[LAND,6],[0,3.4,[.1,6],1]],suspended:[[LAND,6.5],[0,4,[2,5]]],
 freight:[[LAND,7.5],[0,1.8],[0,6.4,[1.7,5.6]]],former:[[LAND,6.6],[0,4.6]],active:[[LAND,6.6],[0,4.6]],hsr:[[0,7],[LAND,2,[7,5]]],
 construction:[[0,6.5,[10,6]],[LAND,2.4,[10,6]]],road:[[LAND,5],[0,3.2,[.1,6],1]],reused:[[0,7],[LAND,2.6]],dedicated:[[0,7],[LAND,2.6]]};
const ORDER=Object.keys(STYLE);
const STATUS={active:'現役',hsr:'高速鉄道',partial:'一部廃止',suspended:'運休中',abolished:'廃止',freight:'貨物線・専用線',dedicated:'BRT（バスの専用道）',road:'BRT（一般の道路）',reused:'BRTの専用道になった廃線',former:'現役（昔は日本の路線）',construction:'建設中',planned:'計画中',unbuilt:'未成線（計画・建設が止まった線）',brt:'BRT'};
const KINDS=[['h','高速鉄道'],['a','在来線・地下鉄・路面電車'],['f','貨物線'],['x','廃線'],['p','計画・建設中・未成線'],['b','BRT（バス）'],['u','名前の登録がない線（引込線・昔の線路など）']];
const BASES=[['osm','地図'],['photo','衛星・航空写真'],['y1974','1974〜78年の写真'],['y1961','1961〜69年の写真'],['y1945','1945〜50年の写真'],['plain','白地図']];
const GSI='<a href="https://maps.gsi.go.jp/development/ichiran.html">国土地理院</a>',EOX='<a href="https://cloudless.eox.at">EOxCloudless</a> by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2024)';
const store={get(k){try{return localStorage.getItem('railmap.'+k)}catch(_){return null}},set(k,v){try{localStorage.setItem('railmap.'+k,v)}catch(_){}}};
let over=new Set(store.get('over3')??(store.get('over2')??'bna')+'k'),I,map,base=store.get('base')||'osm',on=new Set(store.get('on4')??(z=>z+(z.includes('a')?'h':''))(store.get('on3')??(store.get('on2')??'afxpb')+'u')),curLine='',lines=[],byId=new Map(),panel='',ofm;
if(!BASES.some(b=>b[0]===base))base='osm';
const V=()=>'?v='+encodeURIComponent(I.built),cache=new Map();
function getJSON(u){if(!cache.has(u)){const p=fetch(u).then(r=>{if(!r.ok)throw new Error(u+' '+r.status);return r.json()});p.catch(()=>cache.delete(u));cache.set(u,p)}return cache.get(u)}
let tt;function toast(s){$('toast').textContent=s;$('toast').hidden=false;clearTimeout(tt);tt=setTimeout(()=>$('toast').hidden=true,5000)}

/* ---- 背景 ---- */
const JP=[122,20,154,46];
const gsi=(id,ext,z0,z1)=>({type:'raster',tiles:[`https://cyberjapandata.gsi.go.jp/xyz/${id}/{z}/{x}/{y}.${ext}`],tileSize:256,minzoom:z0,maxzoom:z1,bounds:JP,attribution:GSI});
const OLD={y1974:['gazo1','jpg'],y1961:['ort_old10','png'],y1945:['ort_USA10','png']};
const plain=()=>({sources:{land:{type:'vector',url:pm('tiles/land.pmtiles',I.landv),attribution:'<a href="https://www.naturalearthdata.com/">Natural Earth</a>'}},
 layers:[{id:'bg',type:'background',paint:{'background-color':'#bfd9e2'}},{id:'land',type:'fill',source:'land','source-layer':'land',paint:{'fill-color':LAND}}],labels:[]});
async function baseStyle(){
 if(base==='plain')return plain();
 if(base==='osm'){
  try{ofm=ofm||await (window.railBase||getJSON('https://tiles.openfreemap.org/styles/positron'))}catch(e){window.railBase=null;toast('地図の配信元につながらないため、白地図で表示しています');return plain()}
  const name=['coalesce',['get','name:ja'],['get','name']],ls=structuredClone(ofm.layers).filter(l=>!/^(railway|highway-shield|road_shield)/.test(l.id));
  for(const l of ls)if(l.layout?.['text-field'])l.layout['text-field']=name;
  return {sources:ofm.sources,layers:ls.filter(l=>l.type!=='symbol'),labels:ls.filter(l=>l.type==='symbol'),sprite:ofm.sprite,glyphs:ofm.glyphs};
 }
 const s={eox:{type:'raster',tiles:['https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2024_3857/default/g/{z}/{y}/{x}.jpg'],tileSize:256,maxzoom:14,attribution:EOX}},l=[{id:'bg',type:'background',paint:{'background-color':'#0b1a2b'}},{id:'eox',type:'raster',source:'eox'}];
 if(OLD[base]){s.old=gsi(...OLD[base],10,17);l[1].paint={'raster-saturation':-.6};l.push({id:'old',type:'raster',source:'old'})}
 else{s.photo=gsi('seamlessphoto','jpg',14,18);l.push({id:'photo',type:'raster',source:'photo'})}
 return {sources:s,layers:l,labels:[]};
}
/* 写真と白地図に重ねる国境線と国名。広い範囲は Natural Earth、拡大したら OpenStreetMap の細かい国境線に切り替える */
function borders(b){
 if(base==='osm'&&b.sprite)return;
 const dark=base!=='plain',col=dark?'#ffe08a':'#7d6b86',w=['interpolate',['linear'],['zoom'],2,.9,6,1.7,12,2.8];
 if(over.has('b')){
  b.sources.ne={type:'geojson',data:new URL('borders.json'+V(),location.href).href,attribution:'<a href="https://www.naturalearthdata.com/">Natural Earth</a>'};
  b.sources.ofm={type:'vector',url:'https://tiles.openfreemap.org/planet'};
  const o=(id,src,z,f,d)=>[dark&&{id:id+'-c',type:'line',source:src[0],...(src[1]?{'source-layer':src[1]}:{}),...z,filter:f,layout:{'line-join':'round'},paint:{'line-color':'#000','line-opacity':.45,'line-width':['interpolate',['linear'],['zoom'],2,2.2,6,3.6,12,5.4]}},
   {id,type:'line',source:src[0],...(src[1]?{'source-layer':src[1]}:{}),...z,filter:f,layout:{'line-join':'round'},paint:{'line-color':col,'line-width':w,...(d?{'line-dasharray':[2,2]}:{})}}].filter(Boolean);
  const L=['==',['geometry-type'],'LineString'],A=['all',['==',['get','admin_level'],2],['!=',['get','maritime'],1]];
  b.layers.push(...o('bo-ne',['ne'],{maxzoom:6.5},['all',L,['==',['get','d'],0]]),...o('bo-ned',['ne'],{maxzoom:6.5},['all',L,['==',['get','d'],1]],1),
   ...o('bo-os',['ofm','boundary'],{minzoom:6.5},[...A,['!=',['get','disputed'],1]]),...o('bo-osd',['ofm','boundary'],{minzoom:6.5},[...A,['==',['get','disputed'],1]],1));
 }
 if(over.has('n')){
  b.sources.ne=b.sources.ne||{type:'geojson',data:new URL('borders.json'+V(),location.href).href,attribution:'<a href="https://www.naturalearthdata.com/">Natural Earth</a>'};
  b.labels.push({id:'cn',type:'symbol',source:'ne',maxzoom:8,filter:['all',['==',['geometry-type'],'Point'],['<=',['get','z'],['+',['zoom'],1.2]]],layout:{'text-field':['get','n'],'text-font':FONT,'text-size':['interpolate',['linear'],['zoom'],2,['-',15,['get','r']],6,['-',22,['get','r']]],'text-letter-spacing':.12,'text-max-width':9,'symbol-sort-key':['get','r'],'text-padding':4},
   paint:{'text-color':dark?'#fff':'#5d4b66','text-halo-color':dark?'#000':'#fff','text-halo-width':1.8}});
 }
 if(over.has('a')||over.has('c')){
  b.sources.pl={type:'geojson',data:new URL('places.json'+V(),location.href).href,attribution:'<a href="https://www.naturalearthdata.com/">Natural Earth</a>'};
  const t=(k,size,color,extra,paint)=>({id:'pl-'+k,type:'symbol',source:'pl',filter:['all',['==',['get','t'],k],['<=',['get','z'],['zoom']]],layout:{'text-field':['get','n'],'text-font':FONT,'text-size':size,'text-max-width':8,'text-padding':5,'symbol-sort-key':['get','z'],...extra},paint:{'text-color':color,'text-halo-color':dark?'#000':'#fff','text-halo-width':1.6,...paint}});
  if(over.has('c'))b.labels.unshift(t('c',['interpolate',['linear'],['zoom'],4,['case',['has','k'],13,11],10,['case',['has','k'],17,15]],dark?'#fff':'#3b4a48',{'text-offset':[0,.1]}));
  if(over.has('a'))b.labels.unshift({...t('a',['interpolate',['linear'],['zoom'],4,11,8,15],dark?'#bfe3ff':'#8a6d3b',{'text-letter-spacing':.18},{'text-opacity':.92}),maxzoom:10});
 }
}
const pm=(f,v)=>'pmtiles://'+new URL(f+'?v='+v,location.href).href;

/* ---- 線路と駅 ---- */
/* 線のデータは国や地域のまとまりごとに分かれている。画面に入ったまとまりだけを足して、通信と描画を軽くする */
const live=new Set(),act=()=>I.tilesets.filter(t=>live.has(t.id)).map(t=>t.id);
function need(w,s,e,n,z){
 if(z<3)return I.tilesets;
 const X=l=>Math.floor((l+180)/360*32),Y=l=>{const r=Math.max(-85,Math.min(85,l))*Math.PI/180;return Math.max(0,Math.min(31,Math.floor((1-Math.asinh(Math.tan(r))/Math.PI)*16)))},c=new Set();
 const px=(e-w)*.25+.05,py=(n-s)*.25+.05,x0=X(w-px),x1=Math.min(X(e+px),x0+31);
 for(let x=x0;x<=x1;x++)for(let y=Y(n+py);y<=Y(s-py);y++)c.add(((x%32)+32)%32*32+y);
 return I.tilesets.filter(t=>t.cells.some(k=>c.has(k)));
}
/* 選んだ路線・駅の路線だけを出す。設定は over の s（路線）と t（駅）、いましぼっている中身が only（ids：全線を出す路線、cut：一部の区間だけ出す路線） */
let only=null;
function setOnly(o){
 const K=x=>x?x.ids+'|'+(x.cut||[]).map(c=>c.k):'',same=K(only)===K(o);only=o;const e=$('solo');e.hidden=!o;if(o)e.innerHTML=`<span>${esc(o.name)}だけ表示中</span><b>全部に戻す</b>`;
 if(same||!map?.style)return;map.getSource('cut')?.setData(cutD());
 for(const l of railLayers())if(l.filter&&map.getLayer(l.id))map.setFilter(l.id,l.filter);
 count();
}
/* 設定がオフでも、しぼった中の路線や駅を見ているあいだは、そのままにする */
const solo=(k,ids,name)=>over.has(k)?setOnly({ids,name}):only&&!ids.some(i=>only.ids.includes(i))&&setOnly(null);
let cur=null;
/* 直通先の、列車が走る区間の線。駅はタイルの駅を名前でしぼって出す */
const cutD=()=>({type:'FeatureCollection',features:(only?.cut||[]).map(c=>({type:'Feature',properties:{id:c.id,c:byId.get(c.id)?.color||'#666',n:byId.get(c.id)?.name||''},geometry:{type:'MultiLineString',coordinates:c.c}}))});
/* コピーのボタン。t：写す文字、n：ボタンの名前、c：見本の色 */
const CP='<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15H4V4h11v1"/></svg>';
const copyBtn=(t,n,c)=>`<button type="button" data-copy="${esc(t)}" aria-label="${esc(n)}をコピー">${c?`<i style="background:${esc(c)}"></i>`:''}<span>${esc(n)}</span>${CP}</button>`;
async function copy(b){
 const t=b.dataset.copy;let ok=false;try{await navigator.clipboard.writeText(t);ok=true}catch(_){const a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;opacity:0';document.body.append(a);a.select();try{ok=document.execCommand('copy')}catch(_){}a.remove()}
 const n=t.split('\n').length;toast(ok?n>1?`${n}駅の名前をコピーしました`:`「${t}」をコピーしました`:'コピーできませんでした。文字を長押しして選んでください');
}
const soloBtn=(k,t)=>`<div class="chips solo"><button type="button" data-solo="${k}" aria-pressed="${over.has(k)}">${t}</button></div>`;
let label0='';
function ensure(b,z){
 if(!map||!map.style)return;if(!b){const m=map.getBounds();b=[m.getWest(),m.getSouth(),m.getEast(),m.getNorth()];z=map.getZoom()}
 const add=need(...b,z).filter(t=>!live.has(t.id));if(!add.length)return;
 for(const t of add)live.add(t.id);
 if(!map.getSource('sel'))return;   // 背景を切り替えている途中。applyStyle が足す
 for(const t of add)map.addSource('r-'+t.id,railSrc(t));
 const L=railLayers();let nx;
 for(let i=L.length;i--;){const l=L[i],st=l.id.startsWith('hi-')||l.id.startsWith('l-');if(!map.getLayer(l.id))map.addLayer(l,st&&nx?.startsWith('st-')&&label0&&map.getLayer(label0)?label0:nx);nx=l.id}
}
const railSrc=t=>({type:'vector',url:pm(t.file,t.v),attribution:t.attribution});
const width=w=>['interpolate',['linear'],['zoom'],3,w*.24,6,w*.42,9,w*.75,12,w,16,w*1.5];
const kindF=()=>{if(only)return ['in',['get','id'],['literal',only.ids]];const f=['in',['get','g'],['literal',[...on,'-']]];return on.has('u')?f:['all',f,['!',['has','u']]]};
const hasL=i=>['in',`,${i},`,['concat',',',['get','i'],',']];
const stF=()=>only?['any',...only.ids.map(hasL),...(only.cut||[]).map(c=>['all',hasL(c.id),['in',['get','l'],['literal',c.s]]])]:['any',...[...on].map(k=>['in',k,['get','g']]),false];
const NAME=['concat',['get','n'],['match',['get','s'],'abolished','（廃止）','freight',['case',['in','貨物',['get','n']],'','（貨物）'],'construction','（建設中）','planned','（計画）','unbuilt','（未成）','']];
function railLayers(){
 const L=[],T=act(),src=t=>({source:'r-'+t,'source-layer':'lines'}),ss=t=>({source:'r-'+t,'source-layer':'stations'});
 for(const t of T)L.push({id:'hi-'+t,type:'line',...src(t),filter:['==',['get','id'],partG.length?'':curLine],layout:{'line-cap':'round','line-join':'round'},paint:{'line-color':'#ffd400','line-width':width(17),'line-opacity':.85}});
 L.push({id:'hi-part',type:'line',source:'part',layout:{'line-cap':'round','line-join':'round'},paint:{'line-color':'#ffd400','line-width':width(17),'line-opacity':.85}});
 for(const s of ORDER)STYLE[s].forEach(([c,w,da,round],i)=>{for(const t of T)L.push({id:`l-${s}-${i}-${t}`,type:'line',...src(t),filter:['all',['==',['get','s'],s],kindF()],
   layout:{'line-cap':da&&!round?'butt':'round','line-join':'round','line-sort-key':['case',['has','u'],0,1]},paint:{'line-color':c||['get','c'],'line-width':width(w),...(da?{'line-dasharray':da.map(v=>v/w)}:{}),...(c?{}:{'line-opacity':['case',['has','a'],.75,1]})}})});
 STYLE.active.forEach(([c,w],i)=>L.push({id:'cut-'+i,type:'line',source:'cut',layout:{'line-cap':'round','line-join':'round'},paint:{'line-color':c||['get','c'],'line-width':width(w)}}));
 for(const t of T)L.push({id:'st-'+t,type:'circle',...ss(t),minzoom:5.4,filter:stF(),paint:{
   'circle-radius':['interpolate',['linear'],['zoom'],5.4,['match',['get','r'],0,3,1.5],9,['match',['get','r'],0,5.5,1,4,2.6],13,['match',['get','r'],0,8,1,6.5,5]],
   'circle-color':['match',['get','s'],'abolished',INK,['suspended','planned','construction','unbuilt'],'#7b8886','#fff'],
   'circle-stroke-color':['match',['get','s'],['brt','freight'],['get','c'],['abolished','suspended','planned','construction','unbuilt'],'#fff',INK],
   'circle-stroke-width':['interpolate',['linear'],['zoom'],5.4,1,12,2.4]}});
 if(over.has('w'))for(const s of ORDER)if(STYLE[s]){const [,,da]=STYLE[s].find(x=>!x[0]);L.unshift({id:'w-'+s,type:'line',source:'world','source-layer':'lines',maxzoom:5,filter:['all',['==',['get','s'],s],kindF()],layout:{'line-cap':'round','line-join':'round'},paint:{'line-color':['get','c'],'line-width':['interpolate',['linear'],['zoom'],0,.5,3,1,5,1.8],...(da?{'line-dasharray':[2.5,2]}:{})}})}
 L.push({id:'tun',type:'line',source:'tun',layout:{'line-cap':'butt'},paint:{'line-color':'#fff','line-width':width(3.4),'line-dasharray':[1.6,1.6]}});
 if(PICK)L.push({id:'ext-0',type:'line',source:'ext',layout:{'line-cap':'round','line-join':'round'},paint:{'line-color':'#fff','line-width':width(13)}},{id:'ext-1',type:'line',source:'ext',layout:{'line-cap':'round','line-join':'round'},paint:{'line-color':['get','c'],'line-width':width(8)}},{id:'ext-2',type:'circle',source:'ext',filter:['==',['geometry-type'],'Point'],paint:{'circle-radius':7,'circle-color':'#fff','circle-stroke-color':['get','c'],'circle-stroke-width':4}});
 L.push({id:'sel',type:'circle',source:'sel',paint:{'circle-radius':14,'circle-color':'#ffd400','circle-opacity':.35,'circle-stroke-color':'#d39a00','circle-stroke-width':3}});
 /* 文字は上のレイヤーほど先に場所を取る：主要駅 → 路線名 → そのほかの駅 */
 const stName=(t,k,f,z,size)=>({id:`${k}-${t}`,type:'symbol',...ss(t),minzoom:z,filter:['all',f,stF()],layout:{'text-field':['get','l'],'text-font':FONT,'text-size':size,'text-variable-anchor':['left','right','bottom','top'],'text-radial-offset':.75,'text-justify':'auto','text-padding':3,'text-max-width':20,'symbol-sort-key':['get','r']},paint:{'text-color':['match',['get','s'],'brt',['get','c'],'abolished','#51605d',INK],'text-halo-color':'#fff','text-halo-width':1.8}});
 for(const t of T)L.push(stName(t,'n3',['==',['get','r'],3],13.4,12));
 for(const t of T)L.push(stName(t,'n2',['==',['get','r'],2],9.6,['interpolate',['linear'],['zoom'],9.6,11.5,14,14.5]));
 for(const t of T)L.push({id:'ln-'+t,type:'symbol',...src(t),minzoom:7.2,filter:['all',kindF(),['!=',['get','s'],'road'],['!',['has','u']]],layout:{'symbol-placement':'line','symbol-spacing':330,'text-field':NAME,'text-font':FONT,'text-size':12.5,'text-max-angle':32,'text-padding':6},paint:{'text-color':['get','c'],'text-halo-color':'#fff','text-halo-width':2}});
 L.push({id:'cut-n',type:'symbol',source:'cut',minzoom:7.2,layout:{'symbol-placement':'line','symbol-spacing':330,'text-field':['get','n'],'text-font':FONT,'text-size':12.5,'text-max-angle':32,'text-padding':6},paint:{'text-color':['get','c'],'text-halo-color':'#fff','text-halo-width':2}});
 for(const t of T)L.push(stName(t,'n1',['<',['get','r'],2],5.6,['interpolate',['linear'],['zoom'],5.6,['match',['get','r'],0,12,11],12,['match',['get','r'],0,17,15]]));
 return L;
}
/* 路線の一部だけを選んだときの、光らせる線 */
let partG=[];const partD=()=>({type:'FeatureCollection',features:partG.map(c=>({type:'Feature',properties:{},geometry:{type:'LineString',coordinates:c}}))});
let selPt={type:'FeatureCollection',features:[]};
async function applyStyle(){
 const b=await baseStyle();borders(b);const src={...b.sources,...(PICK?{ext:{type:'geojson',data:ext}}:{}),sel:{type:'geojson',data:selPt},tun:{type:'geojson',data:tunD()},part:{type:'geojson',data:partD()},cut:{type:'geojson',data:cutD()}};
 for(const t of I.tilesets)if(live.has(t.id))src['r-'+t.id]=railSrc(t);
 if(over.has('w'))src.world={type:'vector',url:pm('tiles/world.pmtiles',I.worldv)};
 label0=b.labels[0]?.id||'';const rl=railLayers(),k=rl.findIndex(l=>l.id.startsWith('st-'));if(k<0)rl.push(...b.labels);else rl.splice(k,0,...b.labels);
 const st={version:8,projection:{type:'globe'},sources:src,layers:[...b.layers,...rl]};
 if(b.sprite)st.sprite=b.sprite;if(b.glyphs)st.glyphs=b.glyphs;
 return st;
}
async function restyle(){map.setStyle(await applyStyle(),{diff:true})}

/* ---- 画面下（パソコンでは左）のパネル ---- */
function open(html,p,tall){panel=p||'';$('body').innerHTML=html;$('body').scrollTop=0;$('sheet').hidden=false;size(!!tall);document.body.classList.add('open');$('menu').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.p===panel))}
function size(t){$('sheet').classList.toggle('tall',t);document.body.classList.toggle('tall',t)}
function close(){$('sheet').hidden=true;panel='';document.body.classList.remove('open','tall');$('menu').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',false));setLine('');setSel(null)}
const pad=()=>PICK?{top:120,bottom:40,left:36,right:64}:innerWidth>860?{top:70,bottom:40,left:$('sheet').hidden?40:440,right:70}:{top:130,bottom:($('sheet').hidden?.04:.46)*innerHeight+20,left:30,right:60};
/* easeTo の padding は地図に残り、引いたときに地球の中心がずれる。その場かぎりの offset でパネルをよける */
const goTo=ll=>{const p=pad(),n=v=>typeof p==='number'?p:p[v]||0;map.easeTo({center:ll,zoom:Math.max(map.getZoom(),13),offset:[(n('left')-n('right'))/2,(n('top')-n('bottom'))/2]})};
const fit=bb=>(ensure(bb,9),map).fitBounds([[bb[0],bb[1]],[bb[2],bb[3]]],{padding:pad(),maxZoom:15,duration:matchMedia('(prefers-reduced-motion:reduce)').matches?0:900});
function setLine(id,g=[]){curLine=id;setTun([]);partG=g;map.getSource('part')?.setData(partD());for(const t of I.tilesets)if(map.getLayer('hi-'+t.id))map.setFilter('hi-'+t.id,['==',['get','id'],g.length?'':id]);
 const h=new URLSearchParams(location.hash.slice(1));id?h.set('line',id):h.delete('line');history.replaceState(null,'','#'+h.toString().replace(/%2F/g,'/'))}
let tunG=[];
const tunD=()=>({type:'FeatureCollection',features:tunG.map(c=>({type:'Feature',properties:{},geometry:{type:'LineString',coordinates:c}}))});
function setTun(g){if(!g.length&&!tunG.length)return;tunG=g;map?.getSource('tun')?.setData(tunD())}
function setSel(ll){selPt={type:'FeatureCollection',features:ll?[{type:'Feature',properties:{},geometry:{type:'Point',coordinates:ll}}]:[]};map.getSource('sel')?.setData(selPt)}
const lineRow=(l,t,pt)=>`<button class="row" type="button" data-line="${esc(l.id)}"${pt?` data-part="${esc(pt.join())}"`:''}><i style="background:${esc(l.color)}"></i><span>${esc(l.name)}${typeof t==='string'&&t?`<br><small>${esc(t)}</small>`:''}</span><small>${esc(pt?SEC(pt[0]):l.status==='active'?'':(STATUS[l.status]||'').replace(/（.+/,''))}</small></button>`;
const SEC=s=>({abolished:'廃止された',suspended:'運休中の',construction:'建設中の',planned:'計画中の',unbuilt:'造られなかった',freight:'貨物線の'}[s]||(STATUS[s]||'').replace(/（.+/,'')+'の')+'区間';
const REG=id=>I.regions.find(r=>r.id===id)||{name:id,country:''};

function samp(st){return `<svg width="46" height="14" viewBox="0 0 46 14">${STYLE[st].map(([c,w,d,r])=>c&&st!=='hsr'&&!['reused','dedicated','construction'].includes(st)?'':`<path d="M3 7H43" stroke="${c?'var(--bg)':'var(--sub)'}" stroke-width="${w}"${d?` stroke-dasharray="${d}"`:''}${r?' stroke-linecap="round"':''}/>`).join('')}</svg>`}
function pLayers(){open(`<h2>地図と線の種類</h2><h3>背景</h3><div class="chips">${BASES.map(([k,t])=>`<button type="button" data-base="${k}" aria-pressed="${k===base}">${t}</button>`).join('')}</div>
 <h3>表示</h3><div class="chips">${[['w','引いても全部の国の線を出す'],['k','路線数と駅数']].map(([k,t])=>`<button type="button" data-over="${k}" aria-pressed="${over.has(k)}">${t}</button>`).join('')}${[['s','選んだ路線だけ'],['t','選んだ駅の路線だけ']].map(([k,t])=>`<button type="button" data-solo="${k}" aria-pressed="${over.has(k)}">${t}</button>`).join('')}</div><p class="small" style="margin-top:8px">「選んだ路線だけ」「選んだ駅の路線だけ」をオンにすると、地図で路線や駅をタッチしたとき、ほかの路線が消えます。</p><p class="small">「引いても全部の国の線を出す」は、世界や大陸を見わたすときに使います。オフのときは、引くと主な線だけになります。</p>
 <h3>写真と白地図に重ねるもの</h3><div class="chips">${[['b','国境線'],['n','国名'],['a','地域名（県・州・省）'],['c','都市名']].map(([k,t])=>`<button type="button" data-over="${k}" aria-pressed="${over.has(k)}">${t}</button>`).join('')}</div><p class="small" style="margin-top:8px">点線は、国どうしの話し合いが決着していない境目や停戦の線です。国境の引き方は元データ（Natural Earth・OpenStreetMap）によるもので、特定の主張を支持するものではありません。</p>
 <p class="small" style="margin-top:8px">昔の写真は日本だけで、写真が残っている所を拡大すると出ます。</p>
 <h3>表示する線</h3><div class="chips">${KINDS.map(([k,t])=>`<button type="button" data-on="${k}" aria-pressed="${on.has(k)}">${t}</button>`).join('')}</div>
 <h3>線の見分け方</h3><ul class="key">${I.legend.map(([s,t])=>`<li>${samp(s)}${esc(t)}</li>`).join('')}</ul><p class="small">線の形が種類、色が路線です。見分け方は、どの国でも同じです。「高速鉄道」は、新幹線・TGV・KTX・高鉄のように、だいたい時速200km以上で走るための線です。海外の駅や路線の読みは、多くが自動でつけた目安です。広い範囲を見ているあいだは主な線だけを描き、拡大すると、ほかの線や駅が出ます。経路が推定の線は少し薄く描いています。</p>
 <h3>このマップのデータ</h3><p class="small">${I.count.toLocaleString()}路線。データの更新：${esc(I.built)}</p><ul class="small">${I.tilesets.filter((t,i,a)=>a.findIndex(x=>x.name===t.name)===i).map(t=>`<li>${esc(t.name)}：${t.attribution}${t.nc?'。商用利用はできません':''}</li>`).join('')}${Object.values(I.extraCredits||{}).map(c=>`<li>${c}</li>`).join('')}<li>背景：<a href="https://openfreemap.org">OpenFreeMap</a>、${GSI}、${EOX}、<a href="https://www.naturalearthdata.com/">Natural Earth</a></li><li>廃線・計画線の駅の一部：<a href="https://www.wikidata.org/">Wikidata</a>（CC0）</li><li>廃線・計画線の一部は、駅や地名をつないだ概略の経路です</li></ul>`,'layers')}
function pViews(){open(`<h2>地域</h2>${I.viewGroups.map(([g,v])=>`<h3>${esc(g)}</h3><div class="chips">${v.map(k=>`<button type="button" data-view="${esc(k)}">${esc(I.views.find(x=>x[0]===k)[1])}</button>`).join('')}</div>`).join('')}`,'views')}
const SORT=[['在来線・地下鉄・路面電車など',l=>!['abolished','planned','construction','unbuilt','freight'].includes(l.status)],['貨物線・専用線',l=>l.status==='freight'],['廃線',l=>l.status==='abolished'],['計画・建設中・未成線',()=>true]];
async function pList(){
 if(!lines.length){open('<h2>路線一覧</h2><p>読み込んでいます…</p>','list',true);try{await cat()}catch(_){return}if(panel!=='list')return}
 const gs=[['高速鉄道（計画・建設中もふくむ）',lines.filter(l=>l.hsr)]];
 for(const r of I.regions){let ls=lines.filter(l=>l.region===r.id);for(const [t,f] of SORT){const m=ls.filter(f);ls=ls.filter(l=>!f(l));if(m.length)gs.push([`${r.name}　${t}`,m])}}
 open(`<h2>路線一覧</h2>${gs.map(([t,l],i)=>`<details data-i="${i}"><summary>${esc(t)}<small>${l.length}路線</small></summary><div></div></details>`).join('')}`,'list',true);
 $('body').querySelectorAll('details').forEach(d=>d.ontoggle=()=>{const e=d.querySelector('div');if(d.open&&!e.firstChild)e.innerHTML=gs[d.dataset.i][1].map(l=>lineRow(l)).join('')});
}

/* ---- 検索 ---- */
/* 路線の一覧は地図が出てから読む。検索や路線の詳細など、必要になったら先に読む */
let catP;const cat=()=>catP||=getJSON('data/cat.json?v='+I.catv).then(C=>{C.forEach((a,n)=>{const c=I.catalogs[n];for(const [id,name,status,color,shard,parent,hsr] of a){const l={id,name,status,color,shard,parent,hsr:!!hsr,region:c.region,key:c.key,v:c.v,geo:c.geo,k:norm(name)};lines.push(l);byId.set(id,l)}})}).catch(e=>{catP=null;toast('路線の一覧を読み込めませんでした');throw e});
const norm=s=>latin(s.normalize('NFKC')).replace(/[ァ-ヶ]/g,c=>String.fromCharCode(c.charCodeAt(0)-96)).replace(/[\s　]/g,'').replace(/[ケヶヵ]/g,'が').replace(/駅$/,'');
/* つづり字の印（ō é ł など）を外し、小文字にそろえる。かなの濁点はそのまま */
const latin=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').normalize('NFC').toLowerCase().replace(/[łøđßæœıðþ]/g,c=>({ł:'l',ø:'o',đ:'d',ß:'ss',æ:'ae',œ:'oe',ı:'i',ð:'d',þ:'th'})[c]);
/* 英語・ローマ字・現地名の比べ方。Tokyo と toukyou、Shimbashi と shinbashi を同じに見る */
const abc=s=>latin(s.normalize('NFKC')).replace(/[\s\-‐-―'’ʼ`".,・/()]/g,'').replace(/(.)(station|sta)$/,'$1').replace(/ou|oo|oh(?=[^aeiou]|$)/g,'o').replace(/uu/g,'u').replace(/i[iy]+/g,'i').replace(/m(?=[bmp])/g,'n');
const KR=(()=>{const m={};'あa いi うu えe おo かka きki くku けke こko さsa しshi すsu せse そso たta ちchi つtsu てte とto なna にni ぬnu ねne のno はha ひhi ふfu へhe ほho まma みmi むmu めme もmo やya ゆyu よyo らra りri るru れre ろro わwa をo んn がga ぎgi ぐgu げge ごgo ざza じji ずzu ぜze ぞzo だda ぢji づzu でde どdo ばba びbi ぶbu べbe ぼbo ぱpa ぴpi ぷpu ぺpe ぽpo ゔvu ぁa ぃi ぅu ぇe ぉo ーー'.split(' ').forEach(x=>m[x[0]]=x.slice(1));return m})();
const roma=s=>{let o='',t=0;for(const c of s){if(c==='っ'){t=1;continue}let r='ゃゅょ'.includes(c)&&/i$/.test(o)?(o=o.slice(0,-1),(/(sh|ch|j)$/.test(o)?'':'y')+'auo'['ゃゅょ'.indexOf(c)]):KR[c]||c;if(r==='ー')r='';if(t&&r)o+=r[0]==='c'?'t':r[0];t=0;o+=r}return o};
let stP,nmP,sts=[],qn=0;const SK=[];
const again=()=>{if($('q').value.trim()&&(panel==='search'||document.activeElement===$('q')))search(true)};
/* 駅の一覧は大きいので、地域のまとまりごとに読み、届いた分から結果に足す（日本が先） */
const loadSt=()=>stP||=cat().then(()=>Promise.all(I.stfiles.map(([k,v])=>getJSON(`data/stations/${k}.json?v=${v}`).then(d=>{for(const n in d){const r=I.catalogs[n].region;SK[n]=d[n].map(s=>({s,k:norm(s[0]),y:norm(s[3]),r}));for(const x of SK[n])sts.push(x)}again()})))).catch(e=>{stP=null;sts=[];throw e});
/* 英語・ローマ字・現地名。日本語の検索を待たせないよう、漢字のない言葉をさがすときだけ読む */
const setN=(x,t)=>{if(!t)return;const [a,b]=t.split('\t');x.t=a;x.e=[...a.split(' / '),...(b||'').split(' ')].map(abc).filter(Boolean);if(b)x.e.push(abc(b))};
const loadNm=()=>nmP||=loadSt().then(()=>Promise.all([getJSON('data/names/lines.json?v='+I.nmv).then(d=>{let i=0;for(const c of d)for(const t of c)setN(lines[i++],t);again()}),...I.stfiles.map(([k])=>getJSON(`data/names/${k}.json?v=${I.nmv}`).then(d=>{for(const n in d)d[n].forEach((t,i)=>setN(SK[n][i],t));again()}))])).catch(e=>{nmP=null;throw e});
const best=(x,e)=>{let m=9;if(e&&x.e)for(const k of x.e){const s=score(k,e);if(s<m)m=s}return m};
const score=(k,q)=>k===q?0:k.startsWith(q)?1:k.includes(q)?2:9;
async function search(more){
 const raw=$('q').value.trim(),q=norm(raw),n=++qn;if(!q){if(panel==='search')close();return}
 const ka=/^[ぁ-ゖー]+$/.test(q),en=!/[ぁ-ゖ一-鿿]/.test(q),e=ka?abc(roma(q)):abc(raw);
 let wait=true;(/^[一-鿿ぁ-ゖー々が]+$/.test(q)&&!ka?loadSt().then(()=>n===qn&&!$('body').querySelector('[data-st]')&&loadNm()):loadNm()).then(()=>{wait=false},()=>toast('駅の一覧を読み込めませんでした'));try{await cat()}catch(_){return}await 0;
 if(n!==qn)return;
 const l=lines.map(l=>[Math.min(score(l.k,q),best(l,e)),l]).filter(x=>x[0]<9).sort((a,b)=>a[0]-b[0]||a[1].k.length-b[1].k.length);
 const s=sts.map(x=>[Math.min(score(x.k,q),x.y?score(x.y,q):9,best(x,e)),x]).filter(x=>x[0]<9).sort((a,b)=>a[0]-b[0]||a[1].s[4]-b[1].s[4]||(en?b[1].s[5].length-a[1].s[5].length:0)||a[1].k.length-b[1].k.length),top=more===true&&panel==='search'?$('body').scrollTop:0;
 const st=s.slice(0,40).map(([,x])=>`<button class="row" type="button" data-st="${esc(JSON.stringify([...x.s.slice(0,5),x.s[5].map(i=>lines[i].id).join(',')]))}"><span>${esc(x.s[0])}${x.t?`<i>${esc(x.t)}</i>`:''}</span><small>${x.s[4]?'廃止・':''}${esc(REG(x.r).name)}</small></button>`).join('');
 const ln=l.slice(0,30).map(x=>lineRow(x[1])).join('');
 const lsH=`<h3>路線${l.length>30?`（${l.length}件のうち30件）`:''}</h3>${ln}`,stH=`<h3>駅${s.length>40?`（${s.length}件のうち40件）`:''}</h3>${st}`;
 open(`<h2>「${esc(raw)}」</h2>${!l.length&&!s.length?wait?'<p>さがしています…</p>':'<p>見つかりませんでした。別の書き方でも試してみてください。</p>':(s[0]?.[0]===0||en?[st&&stH,ln&&lsH]:[ln&&lsH,st&&stH]).join('')}`,'search',true);$('body').scrollTop=top;
}

/* ---- 線路のつくり（トンネル・橋・速度・線路の数） ---- */
/* 別に公開しているツール（rail-blueprint）で、この路線を選んだ状態で開く */
const toGame=(id,L,ft='')=>byId.get(id)?.geo&&!L.name.includes('登録がない')&&(L.branches||[]).flatMap(b=>b.stations).filter(s=>s.ll).length>1?`<p class="game"><a href="https://moyukkuma.github.io/rail-blueprint/#line=${encodeURIComponent(id)}${ft}" target="_blank" rel="noopener">ゲームに送る</a><span>trainsworldの「計画」にするツールが開きます</span></p>`:'';
const geo=async id=>{const m=byId.get(id);if(!m?.geo)return null;const d=await getJSON(`data/geo/${m.key}.${m.shard}.json?v=${m.geo}`);return d.v===1?d.lines[id]:null};
const mt=c=>{const o=[0];for(let i=1;i<c.length;i++){const k=Math.cos(c[i][1]*Math.PI/180);o.push(o[i-1]+Math.hypot((c[i][0]-c[i-1][0])*k,c[i][1]-c[i-1][1])*111320)}return o};
function cut(c,M,a,b){const at=m=>{let i=1;while(i<M.length-1&&M[i]<m)i++;const f=(m-M[i-1])/((M[i]-M[i-1])||1),p=c[i-1],q=c[i];return[p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f]};return[at(a),...c.filter((_,i)=>M[i]>a&&M[i]<b),at(b)]}
function build(L,ps){
 const Q=ps.filter(p=>p.q);if(Q.length&&Q.length>=ps.filter(p=>!p.j).length/2){let T=0,t=0,b=0;const n=Q[0].n[0][2];for(const p of Q){const M=mt(p.c);T+=M[M.length-1];for(const [x,y,k] of p.k||[])k==='t'?t+=y-x:b+=y-x}
  const h=t>T*.9?'地下・トンネル':b>T*.9?'高架':t+b<T*.1?'地上':[t&&'地下・トンネル',b&&'高架',T-t-b>T*.05&&'地上'].filter(Boolean).join('と');
  return{g:[],h:`<h3>線路のつくり（${Q.some(p=>p.q===2)?'推定':'計画'}）</h3><dl class="tk"><dt>つくり</dt><dd>${h}</dd><dt>線路の数</dt><dd>${n>1?'複線':'単線'}</dd>${Q[0].u?`<dt>最高速度</dt><dd>時速${Q[0].u}km（計画の設計速度）</dd>`:''}</dl><p class="small">${Q.some(p=>p.q===2)?'決まっていないため、線の種類から推定したものです。':'計画や構想で示されている形です。くわしい区間分けは概略です。'}</p>`}}
 const dead=L.status==='abolished',P=ps.filter(p=>(!p.a||p.s==='construction')&&(p.s==='abolished')===dead&&!['planned','unbuilt'].includes(p.s)&&p.m!=null);let T=0,hit=0,t=0,b=0,mx=0,v=0,g=[];const n={},w={};
 for(const p of P){const M=mt(p.c),l=M[M.length-1];T+=l;hit+=l*p.m;let e=null;if(p.g)w[p.g]=(w[p.g]||0)+l;
  for(const [x,y,k] of p.k||[]){if(k==='b'){b+=y-x;e=null;continue}if(k!=='t')continue;t+=y-x;if(e&&x-e[1]<=25)e[1]=y;else{e=[x,y];(p.ts||=[]).push(e)}mx=Math.max(mx,e[1]-e[0])}
  for(const [x,y] of p.ts||[])g.push(cut(p.c,M,x,y));
  for(const [,,z] of p.v||[])v=Math.max(v,z);for(const [x,y,z] of p.n||[])n[z>2?3:z]=(n[z>2?3:z]||0)+y-x}
 if(!T||hit/T<.8)return null;
 const f=m=>m<1000?Math.round(m/10)*10+'m':(m/1000).toFixed(m<1e4?1:0)+'km',pc=m=>Math.round(m/T*100),q=Object.values(n).reduce((x,y)=>x+y,0),r=[['トンネル',t>50?`${f(t)}（全体の${pc(t)||'1未満'}%）・いちばん長い区間は${f(mx)}`:'なし'],['橋・高架',b>50?`${f(b)}（全体の${pc(b)||'1未満'}%）`:'なし']];
 const u=P.reduce((x,p)=>Math.max(x,p.u||0),0);if((v||u)&&!dead)r.push(['最高速度',u>=v?`時速${u}km（路線の最高速度）`:`時速${v}km（登録のある区間でいちばん速い所）`]);
 if(q>T*.6&&!dead){const s=(n[1]||0)/q;r.push(['線路の数',s>.95?'単線':s<.05?((n[3]||0)/q>.3?'複線と、3本以上の区間':'複線'):`単線が約${Math.round(s*100)}%、残りは複線など`])}
 const G=Object.keys(w).sort((x,y)=>w[y]-w[x])[0];if(G)r.push(['線路の幅',G+'mm']);
 return{g,h:`<h3>線路のつくり</h3><dl class="tk">${r.map(([a,x])=>`<dt>${a}</dt><dd>${x}</dd>`).join('')}</dl><p class="small">OpenStreetMapの登録を、線の位置から写したものです。地図の白い点線がトンネルです。</p>`};
}

/* ---- 路線の詳細 ---- */
const detail=async id=>{await cat();const m=byId.get(id);if(!m)throw new Error(id);return (await getJSON(`data/detail/${m.key}.${m.shard}.json?v=${m.v}`))[id]};
const seg=(st,c,y1,y2)=>(STYLE[st]||STYLE.active).filter(x=>!(x[0]&&['active','abolished','freight','former','suspended','planned','unbuilt','road'].includes(st))).map(([l,w,d,r])=>`<path d="M22 ${y1}V${y2}" stroke="${l?'var(--bg)':c}" stroke-width="${w+1}"${d?` stroke-dasharray="${d}"`:''}${r?' stroke-linecap="round"':''}/>`).join('');
function stAt(dg,km,def){if(km==null)return def;for(const [a,b,s] of dg||[])if((a??-1e9)<=km&&km<=b)return s;return def}
function diagram(L,br){
 const def=L.kind==='brt'?'dedicated':L.hsr&&L.status==='active'?'hsr':L.status==='partial'?'active':L.status,ss=br.stations,km=ss.some(s=>s.km!=null),gone=br.sub&&ss.some(s=>s.status==='abolished')&&ss.slice(1,-1).every(s=>s.status==='abolished');
 return `<h3>${esc(br.title)}</h3><div class="stw">${ss.length>1?`<div class="copy">${copyBtn(ss.map(s=>s.label||s.name).join('\n'),'駅名を全部')}</div>`:''}${br.lead?`<p class="small">${esc(br.lead)}</p>`:''}<ol class="st${km?' km':''}">${ss.map((s,i)=>{
  const pv=ss[i-1],nx=ss[i+1],mid=(a,b)=>a.km==null&&b.km==null?null:((a.km??b.km)+(b.km??a.km))/2,dead=(a,b)=>!br.diagram&&(gone||a.status==='abolished'&&b.status==='abolished')?'abolished':null;
  const up=pv&&(dead(pv,s)||stAt(br.diagram,mid(pv,s),def)),dn=nx&&(dead(s,nx)||stAt(br.diagram,mid(s,nx),def)),ab=s.status==='abolished';
  const sub=[s.opened&&s.opened+(s.new?'新設':'開業'),ab&&(s.closed?s.closed+'廃止':'廃止'),s.exchange&&'列車交換可',s.note].filter(Boolean).join('、');
  const ft=nx&&s.km!=null?(L.features||[]).filter(f=>f.km===s.km).map(f=>f.text).join('、'):'';
  return `<li><svg viewBox="0 0 44 42" preserveAspectRatio="xMidYMid slice" fill="none">${up?seg(up,L.color,-80,21):''}${dn?seg(dn,L.color,21,122):''}<circle cx="22" cy="21" r="6.5" fill="${ab?'var(--ink)':'var(--bg)'}" stroke="${s.status==='brt'?L.color:'var(--ink)'}" stroke-width="3"/></svg>${km?`<span class="k">${s.km==null?'−':s.km.toFixed(1)}</span>`:''}<div><button type="button" data-ll="${s.ll}">${esc(s.label||s.name)}</button>${sub||ft?`<small>${esc(sub)}${sub&&ft?'<br>':''}${ft?'この先に '+esc(ft):''}</small>`:''}</div><button class="cp" type="button" data-copy="${esc(s.label||s.name)}" aria-label="${esc(s.label||s.name)}をコピー">${CP}</button></li>`}).join('')}</ol></div>`}
/* 駅の並びの右に、種別ごとの列を足す。T：[[種別, [停車駅…], 未確認なら1, 補足]…] */
const TYC=['#e5383b','#1c7ed6','#f08c00','#2f9e44','#a349c9','#0c8599'];
function typeCols(T){
 for(const w of $('body').querySelectorAll('.stw')){
  const li=[...w.querySelectorAll('ol.st>li')],nm=li.map(l=>l.querySelector('[data-ll]')?.textContent||''),C=[];
  for(const [t,v,q,e] of T){const S=new Set(v),h=nm.map(n=>S.has(n)),a=h.indexOf(true),z=h.lastIndexOf(true);if(h.filter(Boolean).length>1)C.push({t,q,e,h,a,z,s:t.replace(/（.*?）/g,'').split('・')[0]})}
  if(!C.length)continue;
  const ol=w.querySelector('ol.st');ol.style.setProperty('--n',C.length);ol.classList.add('ty');
  li.forEach((l,i)=>{const on=C.filter(c=>c.h[i]).map(c=>c.t),d=document.createElement('div');d.className='tc';d.setAttribute('role','img');d.setAttribute('aria-label',on.length?'止まる種別：'+on.join('、'):'各駅停車だけ');
   d.innerHTML=C.map((c,k)=>`<i style="--c:${TYC[k%6]}" class="${i<c.a||i>c.z?'':[c.h[i]&&'on',i===c.a&&'a',i===c.z&&'z','in'].filter(Boolean).join(' ')}"></i>`).join('');l.insertBefore(d,l.lastElementChild)});
  const H=document.createElement('div');H.className='tyh';H.style.setProperty('--n',C.length);H.setAttribute('aria-hidden','true');H.innerHTML=C.map((c,k)=>`<b style="--c:${TYC[k%6]}">${esc(c.s)}</b>`).join('');ol.before(H);
  const F=C.filter(c=>c.e||c.q||c.s!==c.t.replace(/（(東海|西日本)）$/,''));
  const p=document.createElement('p');p.className='small';p.innerHTML='右の列の丸が、その種別の止まる駅です。各駅停車は全部の駅に止まります。'+F.map(c=>`<br><b>${esc(c.t)}</b>：${[c.e&&esc(c.e),c.q&&'停車駅は未確認'].filter(Boolean).join('。')||`「${esc(c.s)}」の列`}`).join('');H.before(p);
 }
}
function hist(L){const h=L.history;if(!h)return'';const p=x=>x/h.total*100;return `<h3>開業の歩み　${esc(h.title)}</h3><div class="op">${h.items.map(([d,a,b,t,s])=>`<div><span>${esc(d)}</span><div><span class="t" style="display:block"><i style="left:${p(a)}%;width:${p(b-a)}%;background:${s==='active'?L.color:'var(--ink)'}"></i></span>${esc(t)} ${(b-a).toFixed(1)}km</div></div>`).join('')}</div><p class="small">色つきは現役、黒は廃止された区間。${esc(h.note||'')}</p>`}
const COLOR_SRC={station_database:'駅データに収録されている色',custom:'公式の色が見つからないため、このマップで決めた色',parent:'元の鉄道路線と同じ色',osm:'OpenStreetMapに登録されている色'};
async function pickLine(id,go,tell){
 try{await cat()}catch(_){return}const l=byId.get(id);if(!l)return;close();setLine(id);setOnly({ids:[id],name:l.name});if(tell)post({type:'line',id,ok:!!l.geo,name:l.name});
 if(go){const L=await detail(id).catch(()=>null);if(L&&curLine===id)fit(L.bbox)}
}
/* 直通運転の相手（tools/through.py が作る through.json）。いまは日本だけ。返すのは [{id, k:区間の番号（空なら全線）, t:区間の名前}] */
let thr,cuts;const partners=async id=>{thr||=fetch('through.json?7').then(r=>r.ok?r.json():{r:[],x:{},t:[]}).catch(()=>{thr=null;return{r:[],x:{},t:[]}});const[T]=await Promise.all([thr,cat()]),M=new Map(),i=x=>Array.isArray(x)?x[0]:x;
 for(const r of T.r)if(r.some(x=>i(x)===id))for(const x of r){const j=i(x);if(j===id||!byId.has(j))continue;if(!M.has(j))M.set(j,new Set());const s=M.get(j);Array.isArray(x)?s.add(x[1]):s.add(-1)}
 return [...M].map(([id,s])=>{const k=s.has(-1)?[]:[...s].filter(n=>!(T.x?.[n]||[]).some(m=>s.has(m)));return{id,k,t:k.map(n=>T.t[n]).join('、')}})};
/* 運転系統と種別ごとの停車駅（tools/services.py が作る services.json）。いまは日本だけ */
let svc;async function services(id){
 svc||=fetch('services.json?3').then(r=>{if(!r.ok)throw 0;return r.json()}).catch(()=>{svc=null;return{s:[],t:{}}});const[J]=await Promise.all([svc,cat()]);
 const S=J.s.filter(x=>x[2].includes(id)),nm=i=>esc(byId.get(i)?.name||''),row=([a,b,L,n])=>{const o=[...new Set(L)].filter(i=>i!==id).map(nm);
  return `<li><b>${a===b?`${esc(a)}（環状運転）`:`${esc(a)}〜${esc(b)}`}</b>${n||o.length?`<small>${[esc(n),o.length&&'直通：'+o.join('、')].filter(Boolean).join('<br>')}</small>`:''}</li>`};
 const list=(t,x)=>!x.length?'':`<h4>${t}</h4><ul class="sv">${x.slice(0,6).map(row).join('')}</ul>${x.length>6?`<details class="sv"><summary>ほか${x.length-6}系統</summary><ul class="sv">${x.slice(6).map(row).join('')}</ul></details>`:''}`;
 const own=x=>new Set(x[2]).size===1,T=J.t[id]||[];
 return [T,(S.length?`<h3>運転系統</h3>${list('この路線の中だけ',S.filter(own))}${list('ほかの路線に直通',S.filter(x=>!own(x)))}`:'')
  +(S.length?'<p class="small">'+(T.length?'種別ごとの停車駅は、下の駅の並びの右側にあります。':'')+'毎日走るおもな列車だけです。早朝・深夜だけの区間は入れていません。時刻表で確かめていない系統もあり、ダイヤ改正で変わっていることがあります。</p>':'')]}
/* 選んだ路線の絞りこみ。d がオンなら、直通先もいっしょに、直通の列車が走る区間だけ出す */
async function showLine(id,name,P,go){
 if(!over.has('d')||!P.length)return solo('s',[id],name);
 cuts||=fetch('through-cut.json?2').then(r=>{if(!r.ok)throw 0;return r.json()}).catch(()=>{cuts=null;return null});
 const C=await cuts;if(curLine!==id||!over.has('d'))return;
 const ids=[id],cut=[];for(const p of P)if(p.k.length&&C)for(const k of p.k)cut.push({k,...C[k]});else ids.push(p.id);
 setOnly({ids,cut,name:name+'と直通先'});if(go)fitNet(ids,cut);
}
async function fitNet(ids,cut){const B=(await Promise.allSettled(ids.map(detail))).filter(r=>r.value?.bbox).map(r=>r.value.bbox);for(const c of cut)for(const l of c.c)for(const p of l)B.push([p[0],p[1],p[0],p[1]]);
 if(B.length)fit(B.reduce((a,b)=>[Math.min(a[0],b[0]),Math.min(a[1],b[1]),Math.max(a[2],b[2]),Math.max(a[3],b[3])]))}
/* 現役の路線の、廃止などになった区間だけを取り出す。pt：[種類, 経度, 緯度]（押した場所）。見つからなければ null */
function section(L,ps,[s,x,y]){
 const k=Math.cos(y*Math.PI/180),X=p=>[p[0]*k*111320,p[1]*111320],near=(ll,cs)=>{const q=X(ll);let m=1e9;for(const c of cs)for(let i=1;i<c.length;i++){const a=X(c[i-1]),b=X(c[i]),u=b[0]-a[0],v=b[1]-a[1],f=Math.max(0,Math.min(1,((q[0]-a[0])*u+(q[1]-a[1])*v)/(u*u+v*v||1)));m=Math.min(m,Math.hypot(a[0]+u*f-q[0],a[1]+v*f-q[1]))}return m};
 let R=ps.filter(p=>p.s===s&&p.c.length>1).map(p=>p.c);if(!R.length)return null;
 const h=R.map(c=>[near([x,y],[c]),c]).sort((a,b)=>a[0]-b[0])[0];if(h[0]>2000)return null;
 /* つながった線をまとめる。現役の線に着いた所（分岐駅）から先は、別の区間 */
 const A=ps.filter(p=>p.s==='active'||p.s==='hsr').map(p=>p.c),j=(c,D)=>[c[0],c[c.length-1]].some(e=>near(e,D)<150&&!(A.length&&near(e,A)<150));
 const len=c=>mt(c).pop();if(len(h[1])<500){const o=R.filter(c=>c!==h[1]&&len(c)>=500&&[c[0],c[c.length-1],h[1][0],h[1][h[1].length-1]].some((e,i)=>near(e,[i<2?h[1]:c])<150))[0];if(o)h[1]=o}   // 分岐の短い切れはしなら、続きの線
 const G=[h[1]];R=R.filter(c=>c!==h[1]);for(let go=true;go;){go=false;for(const c of R)if(j(c,G)||G.some(g=>j(g,[c]))){G.push(c);R=R.filter(z=>z!==c);go=true;break}}
 const dead=t=>t.status!=='active',B=[];
 for(const b of L.branches||[]){const ok=b.stations.map(t=>near(t.ll,G)<400);
  for(let i=0;i<ok.length;i++){if(!ok[i])continue;let j=i;while(ok[j+1])j++;let S=b.stations.slice(i,j+1);const e0=b.stations[i-1],e1=b.stations[j+1],ed=e=>e&&!dead(e)&&near(e.ll,G)<1500;if(dead(S[0])&&ed(e0))S.unshift(e0);if(dead(S[S.length-1])&&ed(e1))S.push(e1);i=j;
   const a=S.findIndex(dead),z=S.findLastIndex(dead);if(a>=0)S=S.slice(Math.max(0,a-1),z+2);if(S.length>1||a>=0)B.push({...b,stations:S,diagram:null,lead:''})}}
 B.sort((a,b)=>b.stations.length-a.stations.length);const n=t=>t.label||t.name;for(const b of B)b.title=b.stations.length>1?`${n(b.stations[0])}〜${n(b.stations[b.stations.length-1])}`:n(b.stations[0]);
 return{s,G,B,len:G.reduce((t,c)=>t+mt(c).pop(),0),closed:[...new Set(B.flatMap(b=>b.stations).map(t=>dead(t)&&t.closed).filter(Boolean))].sort((a,b)=>{const v=d=>{const n=String(d).match(/\d+/g)||[];return (+n[0]||0)*400+(+n[1]||0)*32+(+n[2]||0)};return v(a)-v(b)})};
}
function openPart(L,P,go){
 const t=P.B[0]?.title,km=P.len<1000?Math.round(P.len/10)*10+'m':(P.len/1000).toFixed(1)+'km',ab=P.s==='abolished';
 open(`<div class="head"><i style="background:${esc(L.color)}"></i><div><h2>${esc(L.name)}${t?`（${esc(t)}）`:''}</h2><span class="meta">${esc(L.operator||'')}　${SEC(P.s)}</span></div></div>
 <div class="chips"><button type="button" data-line="${esc(L.id)}">路線全体を見る</button></div>
 ${P.B[0]?.stations.length>1?toGame(L.id,L,`&from=${encodeURIComponent(P.B[0].stations[0].name)}&to=${encodeURIComponent(P.B[0].stations.at(-1).name)}`):''}
 <p style="margin-top:12px">${SEC(P.s)}です。長さは約${km}。${ab&&P.closed.length?(P.closed.length<2?esc(P.closed[0])+'に廃止されました。':'廃止の時期は場所で違います。くわしくは下の駅の並びを見てください。'):''}</p>
 ${P.B.map(b=>diagram({...L,status:P.s,hsr:0},b)).join('')||'<p class="small">この区間の駅の記録はありません。</p>'}
 <h3>路線全体の説明</h3><p>${esc(L.summary)}</p>${(L.notes||[]).map(n=>`<div class="card"><h4>${esc(n.title)}</h4><p>${esc(n.text)}</p></div>`).join('')}
 <h3>出典</h3><p class="small">${(L.sources||[]).map(([t,u])=>`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(t)}</a>`).join('、')}</p>`);
 setSel(null);setLine(L.id,P.G);cur=['s',[L.id],L.name];over.has('d')?setOnly(null):solo(...cur);
 if(go){const a=P.G.flat();fit([Math.min(...a.map(p=>p[0])),Math.min(...a.map(p=>p[1])),Math.max(...a.map(p=>p[0])),Math.max(...a.map(p=>p[1]))])}
}
async function select(id,go=true,pt){
 if(PICK)return pickLine(id,go,true);
 let L;try{L=await detail(id)}catch(e){toast('この路線のデータを読み込めませんでした');return}
 if(pt){const ps=await geo(id).catch(()=>null),P=ps&&section(L,ps,pt);if(P)return openPart(L,P,go)}
 const rel=lines.filter(l=>l.parent===id||l.id===L.parent);
 open(`<div class="head"><i style="background:${esc(L.color)}"></i><div><h2>${esc(L.name)}</h2><span class="meta">${esc([L.nickname,L.operator,(STATUS[L.hsr&&L.status==='active'?'hsr':L.status]||'')+(L.also?.length?`（一部は${L.also.join('・')}）`:'')].filter(Boolean).join('　'))}</span></div></div>
 <div class="copy">${copyBtn(L.name,'路線名')}${copyBtn(L.color.toUpperCase(),L.color.toUpperCase(),L.color)}</div>
 <div class="chips solo"><button type="button" data-solo="s" aria-pressed="${over.has('s')}">この路線だけ表示</button><span id="thb"></span></div>${toGame(id,L)}<p>${esc(L.summary)}</p>${(L.future||[]).length?`<h3>今後の予定</h3><ul>${L.future.map(f=>`<li><b>${esc(f.when)}</b>　${esc(f.text)}</li>`).join('')}</ul>`:''}
 ${rel.length?`<div class="chips">${rel.map(r=>`<button type="button" data-line="${esc(r.id)}">${esc(r.name)}を見る</button>`).join('')}</div>`:''}
 <div id="svl"></div><div id="thl"></div><div id="tk"></div>${(L.branches||[]).map(b=>diagram(L,b)).join('')}${(L.notes||[]).map(n=>`<div class="card"${n.status==='reused'?` style="border-color:${esc(L.color)}"`:''}><h4>${esc(n.title)}</h4><p>${esc(n.text)}</p></div>`).join('')}${hist(L)}
 <h3>出典</h3><p class="small">${(L.sources||[]).map(([t,u])=>`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(t)}</a>`).join('、')}<br>線の色：${esc(COLOR_SRC[L.colorSource]||'このマップで決めた色')}</p>`);
 setSel(null);setLine(id);cur=['s',[id],L.name];if(!over.has('d'))solo(...cur);if(go)fit(L.bbox);
 partners(id).then(P=>{if(curLine!==id)return;cur.P=P;showLine(id,L.name,P);if(!P.length)return;
  $('thb').innerHTML=`<button type="button" data-net aria-pressed="${over.has('d')}">直通先も表示</button>`;$('thl').innerHTML=`<h3>直通する路線</h3>${P.map(p=>lineRow(byId.get(p.id),p.t)).join('')}`}).catch(()=>{});
 services(id).then(([T,h])=>{if(curLine!==id||!$('svl'))return;$('svl').innerHTML=h;typeCols(T)}).catch(()=>{});
 geo(id).then(ps=>{const r=ps&&curLine===id&&build(L,ps);if(!r)return;const e=$('tk');if(e)e.innerHTML=r.h;setTun(r.g)}).catch(()=>{});
}
async function station(label,ll,ids){
 if(PICK&&only&&ids.includes(only.ids[0])){setSel(ll);return post({type:'station',name:label,ll})}
 const Ls=(await Promise.allSettled(ids.map(detail))).filter(r=>r.value).map(r=>r.value);let kana='',h='';
 for(const L of Ls){let best=null,bd=1;for(const b of L.branches||[])for(const s of b.stations){const d=Math.hypot(s.ll[0]-ll[0],s.ll[1]-ll[1]);if((s.name===label||s.label===label)&&d<bd||d<.0008&&d<bd){bd=d;best=s}}
  kana=kana||best?.kana||'';const i=[best&&STATUS[best.status],best?.opened&&best.opened+'開業',best?.closed&&best.closed+'廃止',best?.note].filter((x,j,a)=>x&&!(x==='現役')&&a.indexOf(x)===j).join('、');
  const pt=L.status==='active'&&best&&!['active','hsr','brt'].includes(best.status)&&STATUS[best.status]?` data-part="${esc([best.status,...best.ll].join())}"`:'';
  h+=`<button class="row" type="button" data-line="${esc(L.id)}"${pt}><i style="background:${esc(L.color)}"></i><span>${esc(L.name)}${i?`<br><small>${esc(i)}</small>`:''}</span></button>`}
 setLine('');open(`<h2>${esc(label)}</h2><p class="meta">${esc(kana)}</p><div class="copy">${copyBtn(label,'駅名')}</div>${soloBtn('t','この駅の路線だけ表示')}${h}`);setSel(ll);cur=['t',ids,`「${label}」の${ids.length}路線`];solo(...cur);
}

/* ---- 画面に出ている路線と駅を数える ---- */
const GK={abolished:'x',reused:'x',freight:'f',construction:'p',planned:'p',unbuilt:'p',brt:'b'};let nt,nseq=0;const cnt=()=>{clearTimeout(nt);nt=setTimeout(count,350)};
async function count(){
 const el=$('num');el.hidden=!over.has('k')||!!only;if(el.hidden||!map?.style)return;
 const T=act(),f=n=>n.toLocaleString('ja'),z=map.getZoom(),me=++nseq;let a=0,b=0;
 if(z<5.4){   // 引いた画面では、場所ごとの集計から数える
  const [C]=await Promise.all([getJSON('data/count.json?v='+I.countv),cat()]).catch(()=>[]);if(!C||me!==nseq)return;
  const m=map.getBounds(),w=m.getWest(),e=m.getEast(),all=z<1.8||e-w>=300,X=l=>Math.floor((l+180)/360*32),Y=l=>{const r=Math.max(-85,Math.min(85,l))*Math.PI/180;return Math.max(0,Math.min(31,Math.floor((1-Math.asinh(Math.tan(r))/Math.PI)*16)))},S=new Set();
  if(!all)for(let x=X(w);x<=X(e);x++)for(let y=Y(m.getNorth());y<=Y(m.getSouth());y++)S.add(((x%32)+32)%32*32+y);
  let i=0;for(const c of C.lines)for(const q of c){const l=lines[i++];if(!on.has(l.hsr&&l.status==='active'?'h':GK[l.status]||'a')||!on.has('u')&&l.name.includes('登録がない'))continue;if(all||q.some(k=>S.has(k)))a++}
  for(const k in C.st)if(all||S.has(+k))for(const g in C.st[k])if([...g].some(x=>on.has(x)))b+=C.st[k][g];
 }else{
  const id=new Set(),st=new Set(),W=map.getContainer(),box=[[0,0],[W.clientWidth,W.clientHeight]];
  const L=ORDER.flatMap(s=>T.map(t=>`l-${s}-0-${t}`)).filter(l=>map.getLayer(l)),P=T.map(t=>'st-'+t).filter(l=>map.getLayer(l));
  for(const q of map.queryRenderedFeatures(box,{layers:L}))id.add(q.properties.id);
  for(const q of map.queryRenderedFeatures(box,{layers:P}))st.add(q.properties.l+'|'+q.properties.i);
  a=id.size;b=st.size;
 }
 el.innerHTML=`<b>この画面</b> ${f(a)}路線・${f(b)}駅　<b>全部</b> ${f(I.count)}路線・${f(I.stcount)}駅`;
}

/* ---- 操作 ---- */
let off;
async function click(e){
 clearTimeout(off);
 const r=innerWidth>860?7:14,box=[[e.point.x-r,e.point.y-r],[e.point.x+r,e.point.y+r]],T=act(),d=f=>{const p=map.project(f.geometry.coordinates);return Math.hypot(p.x-e.point.x,p.y-e.point.y)};
 const st=map.queryRenderedFeatures(box,{layers:T.map(t=>'st-'+t)}).sort((a,b)=>d(a)-d(b))[0];
 if(st)return station(st.properties.l,st.geometry.coordinates,st.properties.i.split(','));
 /* 同じ路線でも、現役の区間と廃止の区間がある。指にいちばん近い線の種類を見る */
 const px=f=>{const g=f.geometry;let m=1e9;for(const c of g.type==='LineString'?[g.coordinates]:g.coordinates){let a;for(const q of c){const b=map.project(q);if(a){const u=b.x-a.x,v=b.y-a.y,t=Math.max(0,Math.min(1,((e.point.x-a.x)*u+(e.point.y-a.y)*v)/(u*u+v*v||1)));m=Math.min(m,Math.hypot(a.x+u*t-e.point.x,a.y+v*t-e.point.y))}a=b}}return m};
 const hit=new Map();for(const f of map.queryRenderedFeatures(box,{layers:ORDER.flatMap(s=>STYLE[s].flatMap((_,i)=>T.map(t=>`l-${s}-${i}-${t}`))).concat(map.getLayer('cut-0')?'cut-0':[])})){const i=f.properties.id,s=f.properties.s||'active',m=px(f),o=hit.get(i);if(!o||m<o.m-.5||m<o.m+.5&&s==='active')hit.set(i,{m:Math.min(m,o?.m??1e9),s})}
 const ids=[...hit.keys()];
 if(ids.length)await cat().catch(()=>{});
 const part=i=>{const s=hit.get(i).s;return byId.get(i)?.status==='active'&&!['active','hsr'].includes(s)?[s,e.lngLat.lng,e.lngLat.lat]:undefined};
 if(ids.length===1)return select(ids[0],false,part(ids[0]));
 if(ids.length){setSel(null);setLine('');return open(`<h2>ここを通る路線</h2>${ids.map(i=>byId.get(i)).filter(Boolean).map(l=>lineRow(l,'',part(l.id))).join('')}`)}
 /* 線も駅もない所を押したら、選ぶのをやめて全部の路線に戻す。2回押し（拡大）のときは戻さない */
 clearTimeout(off);off=setTimeout(()=>{const was=!!only;setOnly(null);if(panel!=='list')close();else{setLine('');setSel(null)}if(was&&PICK)post({type:'clear'})},only||curLine?260:0);
}
$('body').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const D=b.dataset;
 if(D.copy!=null)copy(b);
 else if(D.line)select(D.line,true,D.part?.split(',').map((v,i)=>i?+v:v));
 else if(D.base){base=D.base;store.set('base',base);restyle();pLayers()}
 else if(D.net!=null){const o=!over.has('d');if(o){over.add('d');over.delete('s')}else over.delete('d');store.set('over3',[...over].join(''));b.setAttribute('aria-pressed',o);$('body').querySelector('[data-solo=s]')?.setAttribute('aria-pressed',over.has('s'));setOnly(null);showLine(cur[1][0],cur[2],cur.P||[],o)}
 else if(D.solo){const k=D.solo,o=!over.has(k);o?over.add(k):over.delete(k);if(k==='s'&&o){over.delete('d');$('body').querySelector('[data-net]')?.setAttribute('aria-pressed',false)}store.set('over3',[...over].join(''));b.setAttribute('aria-pressed',o);if(!o)setOnly(null);else if(cur?.[0]===k&&panel==='')solo(...cur)}
 else if(D.over){over.has(D.over)?over.delete(D.over):over.add(D.over);store.set('over3',[...over].join(''));D.over==='k'?count():restyle();b.setAttribute('aria-pressed',over.has(D.over))}
 else if(D.on){on.has(D.on)?on.delete(D.on):on.add(D.on);store.set('on4',[...on].join(''));restyle();b.setAttribute('aria-pressed',on.has(D.on))}
 else if(D.view){size(false);fit(I.views.find(v=>v[0]===D.view)[2])}
 else if(D.st){const s=JSON.parse(D.st);station(s[0],[s[1],s[2]],s[5].split(',')).then(()=>goTo([s[1],s[2]]))}
 else if(D.ll){const ll=D.ll.split(',').map(Number);setSel(ll);size(false);goTo(ll)}});
if(PICK)addEventListener('message',e=>{
 if(e.origin!==location.origin||e.source!==parent||!e.data?.rail||!I||!map)return;const m=e.data;
 if(m.type==='line')m.id?pickLine(m.id,true,false):(setOnly(null),close());
 if(m.type==='draw'){ext=m.data;map.getSource('ext')?.setData(ext);if(m.bbox)fit(m.bbox)}
});
$('menu').addEventListener('click',e=>{const p=e.target.dataset.p;if(!p||!I||!map)return;if(p===panel)return close();setLine('');({list:pList,views:pViews,layers:pLayers})[p]()});
$('solo').onclick=()=>{setOnly(null);close();if(PICK)post({type:'clear'})};$('close').onclick=close;addEventListener('keydown',e=>{if(e.key==='Escape'&&map)close()});
let qt;$('q').oninput=()=>{clearTimeout(qt);qt=setTimeout(search,180)};$('q').onfocus=()=>{if(I)loadSt().catch(()=>{});if($('q').value)search()};
$('bar').onsubmit=e=>{e.preventDefault();$('q').blur()};
{let y0=null,mv=0;const g=$('grab');g.onpointerdown=e=>{y0=e.clientY;mv=0;g.setPointerCapture(e.pointerId)};g.onpointermove=e=>{if(y0!=null)mv=e.clientY-y0};
 g.onpointerup=()=>{const t=$('sheet').classList.contains('tall');y0=null;if(mv<-20)size(true);else if(mv>20)t?size(false):close();else size(!t)};g.onkeydown=e=>{if(e.key==='Enter'||e.key===' ')size(!$('sheet').classList.contains('tall'))}}

/* ---- 一度読んだ地図の部品をブラウザに保存して、次からは通信せずに出す ---- */
const box=globalThis.caches?caches.open('railmap-tiles').catch(()=>null):Promise.resolve(null);
class Saved{
 constructor(u){this.u=u}
 getKey(){return this.u}
 async getBytes(o,n,signal){
  const k=`${this.u}&r=${o}-${n}`,c=await box;
  try{const h=await c?.match(k);if(h)return {data:await h.arrayBuffer()}}catch(_){}
  const r=await fetch(this.u,{signal,headers:{range:`bytes=${o}-${o+n-1}`}});if(!r.ok)throw new Error(this.u+' '+r.status);
  let data=await r.arrayBuffer();if(r.status===200)data=data.slice(o,o+n);
  c?.put(k,new Response(data)).catch(()=>{});return {data};
 }
}
async function tidy(){   // 古くなった部品を消す。増えすぎたら全部消す
 try{const c=await box,ks=await c.keys(),ok=new Set([...I.tilesets.map(t=>t.v),I.landv,I.worldv]);if(ks.length>8000)return caches.delete('railmap-tiles');
  for(const k of ks)if(!ok.has(new URL(k.url).searchParams.get('v')))c.delete(k)}catch(_){}
}

/* ---- 起動 ---- */
async function start(){
 try{I=await (window.railIndex||fetch('data/index.json',{cache:'no-cache'})).then(r=>{if(!r.ok)throw 0;return r.json()})}catch(e){toast('データを読み込めませんでした。再読み込みしてください');return}
 if(!document.createElement('canvas').getContext('webgl2')){clearTimeout(tt);$('toast').textContent='このブラウザでは地図を描画できません（WebGL2が使えません）。別のブラウザで開くか、ハードウェアアクセラレーションを有効にしてください';$('toast').hidden=false;return}
 const pr=new pmtiles.Protocol();maplibregl.addProtocol('pmtiles',pr.tile);
 for(const [f,v] of [...I.tilesets.map(t=>[t.file,t.v]),['tiles/land.pmtiles',I.landv],['tiles/world.pmtiles',I.worldv]])pr.add(new pmtiles.PMTiles(new Saved(pm(f,v).slice(10))));
 const h=new URLSearchParams(location.hash.slice(1)),line=h.get('line'),v=I.views.find(x=>x[0]===I.defaultView)[2];curLine=line||'';if(line)cat().catch(()=>{});
 {const m=(h.get('m')||'').split('/').map(Number),z=m[0],d=360/2**z*(innerWidth/512)/2;for(const t of m.length>2&&m.every(Number.isFinite)?need(m[2]-d,m[1]-d*innerHeight/innerWidth,m[2]+d,m[1]+d*innerHeight/innerWidth,z):need(...v,5))live.add(t.id)}
 map=new maplibregl.Map({container:'map',style:await applyStyle(),bounds:[[v[0],v[1]],[v[2],v[3]]],fitBoundsOptions:{padding:20},hash:'m',maxZoom:18,minZoom:1,pixelRatio:Math.min(devicePixelRatio||1,2),refreshExpiredTiles:false,fadeDuration:150,attributionControl:false,dragRotate:false,pitchWithRotate:false,touchPitch:false,localIdeographFontFamily:'"Zen Kaku Gothic New","Hiragino Sans","Noto Sans JP",sans-serif'});
 window.railmap=map;map.touchZoomRotate.disableRotation();
 map.addControl(new maplibregl.AttributionControl({compact:true}),'bottom-left');
 map.addControl(new maplibregl.NavigationControl({showCompass:false}),'bottom-right');map.addControl(new maplibregl.GeolocateControl({trackUserLocation:true}),'bottom-right');map.addControl(new maplibregl.ScaleControl(),'bottom-right');
 map.on('click',click);map.on('dblclick',()=>clearTimeout(off));if(PICK)map.once('load',()=>post({type:'ready'}));map.once('load',()=>document.querySelector('.maplibregl-ctrl-attrib')?.classList.remove('maplibregl-compact-show'));
 let mt=0;map.on('move',()=>{const n=performance.now();if(n-mt>250){mt=n;ensure()}});map.on('moveend',()=>ensure());map.on('style.load',()=>ensure());map.on('idle',cnt);
 if(!line)await new Promise(r=>{map.once('idle',r);setTimeout(r,6000)});setTimeout(tidy,8000);
 try{await cat()}catch(_){return}
 if(line&&byId.has(line))select(line,!h.has('m'));
}
start();
