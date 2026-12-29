'use strict'
// O preset só lê arquivos locais. A saída é nova e não sobrescreve a fonte.
const fs=require('node:fs'), cp=require('node:child_process'), {once}=require('node:events'), pathLib=require('node:path')
const {PI,sin,cos,sqrt,max,min,abs,floor}=Math, tau=2*PI
const variant='B', white=variant==='A', film=variant==='C'
const [,,file,plan,dest,mode='proof']=process.argv
function check(ok,why){if(!ok)throw Error(why)}
check(file&&plan&&dest&&['proof','render','check'].includes(mode),'node lutz.cjs video plano.json saida.jpg|saida.mp4 [proof|render|check]')
const input=pathLib.resolve(file), output=pathLib.resolve(dest)
for(const p of [input,plan])check(fs.statSync(p).isFile(),'Arquivo inválido: '+p)
if(mode!=='check'){
 check(mode==='render'?/\.mp4$/i.test(output):/\.jpg$/i.test(output),'Use .jpg para proof e .mp4 para render')
 check(!fs.existsSync(output)&&fs.statSync(pathLib.dirname(output)).isDirectory(),'Crie a pasta de saída e escolha um nome livre')
}
const d=JSON.parse(fs.readFileSync(plan,'utf8').replace(/^\uFEFF/,''))
const root=pathLib.resolve(process.env.EDITOR_IA||process.cwd())
const {createCanvas,GlobalFonts,ImageData,Path2D}=require(require.resolve('@napi-rs/canvas',{paths:[root,__dirname]}))
const {gsap}=require(require.resolve('gsap',{paths:[root,__dirname]}))
const fontRoot=process.env.LUTZ_FONTES||pathLib.join(root,'fontes')
for(const [f,alias] of [['Anton-Regular','Anton'],['BebasNeue-Regular','Bebas']]){
 const fileFont=pathLib.join(fontRoot,f+'.ttf')
 check(fs.existsSync(fileFont)&&GlobalFonts.registerFromPath(fileFont,alias),'Verifique a fonte '+fileFont)
}
const probe=JSON.parse(cp.execFileSync('ffprobe',['-v','error','-show_entries','stream=codec_type,width,height,avg_frame_rate,start_time:stream_tags=rotate:stream_side_data=rotation:format=duration','-of','json',input],{encoding:'utf8'}))
const video=probe.streams.find(s=>s.codec_type==='video'),voice=probe.streams.find(s=>s.codec_type==='audio')
check(video&&voice,'Use um corte com vídeo e voz no mesmo arquivo.')
check(!+video.tags?.rotate&&!video.side_data_list?.some(s=>+s.rotation),'Normalize a rotação antes da composição.')
const [vw,vh]=[video.width,video.height], duration=Number(probe.format.duration)
check(vw>0&&vh>0&&vw*vh<=4096*2304,'Prepare uma base SDR com até 4K.')
check(abs(+(video.start_time||0)- +(voice.start_time||0))<.06,'Alinhe o início do áudio e do vídeo.')
const nums=x=>typeof x==='number'&&Number.isFinite(x)
const valid=x=>typeof x==='string'&&x.trim()===x&&x.length>0&&!/[\r\n]/.test(x)
check(nums(d.end)&&d.end>0&&d.end<=duration+.034,'Fim em segundos fora da base.')
const frames=Math.round(30*d.end), proof=mode==='proof'
check(frames>0,'Duração insuficiente.')
function ordered(rows,key,name){
 check(Array.isArray(rows)&&rows.length&&rows[0][key]===0,'Falta '+name+' no tempo zero.')
 for(let i=0;i<rows.length;i++){
  const n=rows[i][key]
  check(nums(n)&&n>=0&&n<d.end&&(!i||n>rows[i-1][key]),'Tempo inválido em '+name+' '+i)
 }
}
ordered(d.caps,'t','legenda')
ordered(d.camera,'t','câmera')
for(let [i,k] of d.camera.entries()) check(nums(k.x)&&k.x>0&&k.x<1&&nums(k.y)&&k.y>=0&&k.y<=1&&nums(k.zoom)&&k.zoom>=1&&k.zoom<=3,'Câmera '+i+' inválida.')
for(let [i,q] of d.caps.entries()){
 const n=d.caps[i+1]?.t??d.end
 q.b=q.b??n
 check(nums(q.b)&&q.b>q.t&&q.b<=n+.0001&&valid(q.s)&&!/  /.test(q.s)&&(q.s.match(/\*/g)||[]).length<=1,'Legenda '+i+' inválida.')
 const words=q.s.split(' ')
 check(Array.isArray(q.wt)&&q.wt.length===words.length&&q.wt.every((a,j)=>nums(a)&&a>=0&&a<q.b-q.t&&(!j||a>=q.wt[j-1])),'Revise os tempos de palavra da legenda '+i+' ('+q.s+').')
}
const title=d.intro
check(valid(title?.lead)&&valid(title?.main)&&nums(title.end)&&title.end>0&&title.end<=d.end,'Verifique intro.lead, main e end.')
check(title.pivot===undefined||valid(title.pivot),'Pivô vazio.')
check(title.end<=d.caps[0].b+.001,'A abertura cobriria a legenda seguinte.')
const items=d.items||[], nItems=items.length
check(Array.isArray(items)&&nItems<=3,'Use de 0 a 3 itens na abertura. Outras enumerações continuam no corpo.')
for(let [j,it] of items.entries()){
 const q=d.caps.find(q=>abs(q.t-it.t)<.001)
 check(q&&it.t>=title.end&&(!j||it.t>items[j-1].t)&&valid(it.lead)&&valid(it.tail),'Item desalinhado '+j)
 it.b=q.b
 check((it.lead+' '+it.tail).toUpperCase()===q.s.replace('*','').toUpperCase(),'Item não corresponde à legenda '+j)
 if(j)check(abs(it.t-items[j-1].b)<.001,'Itens precisam ser consecutivos.')
}
const T0=title.end,T1=items[0]?.t??T0,T2=items.at(-1)?.b??T0
d.vis=d.vis||[{t:0,what:'talk'}]
ordered(d.vis,'t','cena')
const catalog=["trio", "prato", "porcao", "relogio", "link", "dupla", "cafe", "grao", "choco", "medo", "pao", "geleia", "calc", "manha", "ordem", "mente", "cereal", "foco", "bola", "livro", "panela", "treino", "agenda", "fone", "ritmo", "cenoura", "coracao", "salada", "carne", "balde", "pessoas", "casal", "retorno", "consulta", "lembrar", "velcro", "laco", "aliancas", "carteira"]
for(const [i,v] of d.vis.entries()){
 v.b=d.vis[i+1]?.t??d.end
 check(v.what==='talk'||catalog.includes(v.what),'Ilustração não disponível neste estilo: '+v.what)
}
if(variant==='B'){
 check(Array.isArray(d.symbols)&&d.symbols.length>0&&d.symbols.length<=3&&d.symbols.every(x=>catalog.includes(x)),'Use de 1 a 3 símbolos disponíveis.')
 if(nItems)check(d.symbols.length===nItems,'Alinhe um símbolo a cada item da lista.')
}
const bg=white?'#FFFFFF':'#000000',fg=white?'#000000':'#FFFFFF',gray=white?'#535353':'#BDBDBD'
const keyRE={test:w=>d.keys?.includes(w)??false}
const warnings=new Set()
let clockTime=0
function review(s,x,y,size,face){
 const m=c.getTransform(), box=c.measureText(s)
 const l=-box.actualBoundingBoxLeft,r=box.actualBoundingBoxRight,a=-box.actualBoundingBoxAscent,b=box.actualBoundingBoxDescent
 for(let u of [l,r])for(let v of [a,b]){
   const xx=m.a*(x+u)+m.c*(y+v)+m.e, yy=m.b*(x+u)+m.d*(y+v)+m.f
   if(c===screen&&(xx<85||xx>950||yy<190||yy>1460||size<53))warnings.add('Confira tamanho ou área segura: '+s)
 }
}


const W=1080,H=1920,X=518,A='#F9F9F9',B='#050505',F='#FFFFFF',G='#BDBDBD',O='#F6C445'
const qs=gsap.parseEase('power3.out'), qb=gsap.parseEase('back.out(1.45)'),qe=gsap.parseEase('power2.inOut')
const clamp=(v,a=0,b=1)=>min(b,max(a,v)),E=x=>qs(clamp(x)),S=x=>qe(clamp(x)),K=x=>qb(clamp(x))
const slab=(w,h)=>{const s=createCanvas(w,h);return [s,s.getContext('2d')]}
const [out,screen]=slab(W,H),[raw,source]=slab(vw,vh),[object,oc]=slab(940,476),[sum,ac]=slab(940,476)
let c=screen
function group(x,y,z,r,draw,op=1){if(op<=0||z<=0)return;c.save();c.translate(x,y);c.rotate(r);c.scale(z,z);c.globalAlpha*=clamp(op);draw();c.restore()}
function tint(col,opacity){return col+Math.round(255*clamp(opacity)).toString(16).padStart(2,'0')}
function gr(x,y,u,v,...cols){let g=c.createLinearGradient(x,y,u,v);cols.forEach((s,i)=>g.addColorStop(i/(cols.length-1),s));return g}
function light(x,y,r,col,a){if(r<=0)return;let g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,tint(col,a));g.addColorStop(1,tint(col,0));c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)}
function style(fill,stroke,w,p){if(fill){c.fillStyle=fill;p?c.fill(p):c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=w||1;c.lineCap='round';c.lineJoin='round';p?c.stroke(p):c.stroke()}}
function el(x,y,r,b,fill,stroke,w,start=0,end=tau){c.beginPath();c.ellipse(x,y,max(r,.01),max(b,.01),0,start,end);style(fill,stroke,w)}
function rc(x,y,w,h,r,fill,stroke,sw){c.beginPath();c.roundRect(x,y,w,h,r);style(fill,stroke,sw)}
function path(p,f,s,w){style(f,s,w,new Path2D(p))}
function line(x,y,u,v,s,w){c.beginPath();c.moveTo(x,y);c.lineTo(u,v);style(null,s,w)}
function font(size,type='Anton'){c.font=size+'px '+type;c.textAlign='center';c.textBaseline='alphabetic'}
function fit(s,width,maxsize,type='Anton'){font(100,type);return min(maxsize,Math.floor(100*width/c.measureText(s).width))}
function typ(s,x,y,size,col,type='Anton',stroke=null,sw=0){font(size,type);review(s,x,y,size,type); if(stroke){c.lineWidth=sw;c.lineJoin='round';c.strokeStyle=stroke;c.strokeText(s,x,y)}c.fillStyle=col;c.fillText(s,x,y)}
function halo(col,b,dy=0){c.shadowBlur=b;c.shadowColor=col;c.shadowOffsetY=dy}
function deco(t,seed=1){let a=sin(t*17.135+seed*18.471)*9133.393;return a-floor(a)}
function swoosh(x,y,w,p,co=A){group(x,y,1,0,()=>{c.beginPath();c.rect(-w/2-10,-23,(w+20)*E(p),50);c.clip();path('M '+(-w*.5)+' 6 Q '+(-w*.08)+' -11 '+(w*.51)+' -3 Q '+(-w*.04)+' -3 '+(-w*.48)+' 14 Z',co);path('M '+(-w*.4)+' 16 Q '+(w*.02)+' 0 '+(w*.46)+' 1',null,tint(co,.72),1.65)})}


function caption(q,t,motion=false,film=false){
 let u=t-q.t,phrase=q.s.toUpperCase(),em=phrase.includes('*'),ws=phrase.replace('*','').split(' ')
 let id=em?phrase.split(' ').findIndex(w=>w.includes('*')):ws.map(w=>keyRE.test(w.replace(/[^A-ZÀ-Ú]/g,''))).lastIndexOf(true)
 let last=q===d.caps.at(-1),emph=(em||last)&&!motion
 let a=ws.length,cut=0
 if(emph&&a>1&&id>0&&id>=a-2)cut=id
 else if((phrase.length>15||fit(ws.join(' '),790,128,'Bebas')<110)&&a>1){
   let score=1e6
   for(let j=1;j<a;j++){let delta=abs(ws.slice(0,j).join(' ').length-ws.slice(j).join(' ').length)+(j===id?0:2.4)+(/^(O|A|DE|OS|E|QUE|NA|DO|NO|DA|UM|UMA|COM|AS|PRA|PRO|EM|POR|PRA|NAS|PARA)$/.test(ws[j-1])?8:0)
   if(delta<score){score=delta;cut=j}}
 }
 const lines=cut?[ws.slice(0,cut),ws.slice(cut)]:[ws]
 const sizes=lines.map((words,k)=>{
   const start=k===0?0:cut, heavy=(!cut||k===1)&&(emph||id>=start||film)
   const face=heavy?'Anton':'Bebas'
   const maxsize=heavy?(cut?(motion?94:125):(motion?119:149)):(cut?(k===0?(motion?84:99):(motion?108:130)):(motion?127:152))
   let s=fit(words.join(' '),766,maxsize,face)
   font(s,face)
   let widths=words.map(x=>c.measureText(x).width),space=c.measureText(' ').width+(heavy?4:1),w=widths.reduce((l,r)=>l+r,0)+space*(words.length-1)
   return {s,w,space,widths,face,heavy,start}
 })
 let base=(cut?1393:(motion?1365:1350))
 for(let [k,words] of lines.entries()){
   let {s,w,space,widths,face,heavy,start}=sizes[k]
   let x=X-w/2,y=base-((cut&&k===0)?sizes[1].s*(sizes[1].heavy?1.04:.84)+17:0)
   for(let [j,word] of words.entries()){
    let ix=start+j,a=u-q.wt[ix],lit=ix===id,active=a>=-.033&&(ix===ws.length-1||u<q.wt[ix+1]-.033)
    let op=E((u+.076-ix*.01)/.225)
    let pulse=sin(PI*clamp((a+.033)/.265))
    let width=widths[j]
    let col=lit||active||film||a>=0?fg:gray
    group(x+width/2,y+(1-op)*19-pulse*4,.975+.025*op+pulse*(lit?.036:.016),0,()=>{
     if(film)halo('#000000bb',12,5)
     typ(word,0,0,s,col,face,film?'#000000A6':null,film?6:0)
     if(lit&&a>=-.033&&(!cut||k>0)&&width>75)swoosh(0,13,min(761,width*.97),(a+.033)/.28,fg)
    },.85+.15*op)
    x+=width+space
   }
 }
}


function frameCamera(t,h,scale){
 const i=d.camera.findLastIndex(k=>k.t<=t+.000001),k=d.camera[i],j=d.camera[i+1]
 const blend=j&&!j.cut?S((t-k.t)/(j.t-k.t)):0
 const mix=(key)=>k[key]+blend*((j||k)[key]-k[key])
 const x=mix('x')*vw
 const target=film&&vw/vh>1?1480:h
 const ref=film?2.12:h/720
 let z=max(target/vh,W/vw)*mix('zoom')*(scale/ref)
 if(film&&vw/vh>1)z=vh>0?max(W/vw,scale*720/vh*mix('zoom')):z
 if(vw/vh>1&&!film)z=max(z,(W/2+3)/max(.37*vh,min(x,vw-x)))
 z=max(z,W/vw,target/vh)
 const dx=clamp(W/2-z*x,W-vw*z,0),dy=-(max(vh*z-h,0))*mix('y')
 if(abs(dx+z*x-W/2)>90)warnings.add('Confira o eixo do plano de '+k.t+' s.')
 c.fillStyle=bg;c.fillRect(0,0,W,H)
 c.save();c.beginPath();c.rect(0,0,W,Math.round(h));c.clip()
 c.imageSmoothingEnabled=true;c.imageSmoothingQuality='low'
 c.drawImage(raw,dx,dy,vw*z,vh*z);c.restore()
 return {z,dx,dy}
}
function titleText(){
 const lead=title.lead.toUpperCase(),main=title.main.toUpperCase(),pivot=(title.pivot||'').toUpperCase()
 return {lead,main,pivot,full:[pivot,main].filter(Boolean).join(' ')}
}
function which(t){return items.findLastIndex(it=>it.t<=t+.00001)}
function current(t){const q=d.caps.findLast(q=>q.t<=t+.00001);return q&&t<q.b?q:null}
function tick(t){
 const k=d.camera.findLastIndex(p=>p.t<=t+.00001&&p.cut)
 return [k<0?0:k,t-(d.camera[k]?.t||0)]
}


function chrome(x,y,w,h){return gr(x,y,x+w,y+h,'#646464','#FAFAFA','#898989','#272727','#DCDCDC','#4B4B4B')}
function steel(x,y,w,h){return gr(x,y,x+w,y+h,'#616161','#363636','#151515','#212121','#373737')}
function gold(x,y,w,h){return gr(x,y,x+w,y+h,'#FFE29B',O,'#BE7C17','#643A0F')}
function glow(x,y,r){light(x,y,r,fg,.085);light(x,y,r*.64,fg,.04)}
function shade(x,y,r,h){for(let i=0;i<8;i++)el(x,y,r*(1-i*.08),h*(1-i*.075),white?'#00000013':'#00000022')}
function arrow(x,y,u,v,p){let l=Math.hypot(u-x,v-y)*E(p)
 group(x,y,1,Math.atan2(v-y,u-x),()=>{line(0,0,l,0,fg,5);line(l-18,-14,l,0,fg,5);line(l-18,14,l,0,fg,5)},E(p*2))}
function arc(r,p,color=A,w=4,s=-PI/2){el(0,0,r,r,null,color,w,s,s+tau*clamp(p))}
function dial(r,u){
 el(0,0,r,r,steel(-r,-r,r*2,r*2),chrome(-r,-r,r*2,r*2),7)
 arc(r*.9,1,'#050505',7)
 for(let k=0;k<60;k++)group(0,0,1,k*PI/30,()=>line(0,-r*.84,0,-r*(k%5?.8:.72),k%5?'#737373':F,k%5?2:4))
 group(0,0,1,1.4+u*.42,()=>line(0,0,0,-r*.52,F,10))
 group(0,0,1,-.5+u*2.1,()=>{halo(tint(A,.6),9);line(0,16,0,-r*.72,A,7)})
 el(0,0,10,10,A,B,4);arc(r*.916,u*.24,A,6)
}
function carrot(){
 for(let i=0;i<5;i++)group(0,-69,1,(i-2)*.365,()=>{path('M0 6 Q -26 -24 -6 -38 L -14 -56 L -4 -54 L 0 -84 Q 31 -56 14 -32 L 20 -37 Q 21 -17 0 6',gr(-15,-80,11,-18,A,'#8D9710','#3D4407'),'#202302',1.6);line(0,-60,0,0,'#606E12',1.6)})
 path('M -45 -49 C -46 -88 42 -98 46 -49 Q 44 2 9 139 Q 2 157 -4 144 Q -39 34 -45 -49Z',gold(-41,-40,91,1),'#341E0C',2)
 path('M-39 -28 Q -44 -73 0 -74 Q -30 -67 -28 -33Z','#FFF7CBac')
 for(let i=0;i<10;i++){let y=-42+i*17,r=41-i*3;group(0,y,i%2?1:.9,0,()=>{c.scale(i%2?1:-1,1);path('M '+(-r)+' 2 Q '+(-r*.8)+' 5 '+(-r*.3)+' 1',null,'#8B5314ac',3)})}
}
function rings(u){
 for(let i=0;i<4;i++)group([-33,37,-28,29][i],[39,53,-25,-54][i]-48*(1-K((u-i*.105)/.44)),1-i*.032,[.34,-.35,-.43,.29][i],()=>{
  c.scale(1,.68)
  el(1,16,72,72,null,'#2F1C09',36);el(0,9,72,72,null,'#854811',37)
  el(0,0,72,72,null,gold(-51,-74,118,157),36);el(0,0,87,87,null,'#FCE09A',2.2,3.1,5.82)
  for(let j=0;j<100;j++){let a=deco(j,i+1)*tau,r=70+deco(j,17)*32-14;el(cos(a)*r,sin(a)*r,1+j%3,2.8,j%3?'#FFF1BD85':'#6D33088C')}
 },E((u-i*.105)/.3))
}
function leaf(x,y,a,z,col=A){
 group(x,y,z,a,()=>{
  path('M0 60 Q-83 -2 0 -82 Q81 -4 0 60Z',gr(-19,-53,38,58,col,'#919B13','#414701'),'#32380B',2)
  line(0,-62,0,68,'#EBEF8D',2.1)
  for(let i=0;i<5;i++){line(-23,-34+15*i,0,-12+15*i,'#E5F918a1',1.9);line(24,-34+15*i,0,-12+15*i,'#555C05',1.9)}
 })
}
function egg(){
 path('M -78 -7 C -87 -66 -31 -68 9 -77 C 72 -91 88 -33 82 13 C 72 89 -75 87 -78 -7Z',gr(-64,-71,81,52,F,'#F7F5EF','#B8B8AD'),'#76582A',3)
 el(10,-4,41,40,gold(-20,-31,67,63));el(1,-25,17,7,'#FFF0B9aa')
}
function steak(){
 path('M -79 -46 C -70 -93 35 -121 83 -62 C 118 -21 42 8 29 47 Q 16 95 -45 73 C -106 44 -90 -7 -79 -46Z',gr(-77,-86,77,71,'#D4AE74','#996138','#673819'),'#F6CCA0',8)
 for(let i=0;i<5;i++)line(-67,-52+21*i,66-i*16,-77+21*i,'#46220E',6)
}
function plateBase(r){
 shade(2,20,r*1.09,r*.97)
 el(0,9,r,r,'#434343')
 el(0,0,r,r,gr(-69,-r,110,r,'#FDFDFD','#E3E3E3','#A0A0A0'),F,2)
 el(0,0,r*.91,r*.91,null,'#BDBDBD',2)
 el(0,0,r*.81,r*.81,gr(-20,-r*.83,20,r*.82,'#999999',F,'#F4F4F4'),'#E7E7E7',3)
}
function utensils(r){
 for(let s of [-1,1])group(s*(r+52),4,1,0,()=>{
  let metal=chrome(-15,0,30,0)
  if(s<0){
    rc(-8,-47,16,174,8,metal);rc(-19,-79,38,34,12,metal)
    for(let i=0;i<4;i++)rc(-19+10.6*i,-130,6,67,3,metal)
  }else {path('M-7 -20 Q-11 -113 7 -134 Q12 -137 12 -106 L12 123 Q 0 134 -4 122 L-4 -5 L-7 -5 Z',metal)}
 })
}
function plate(kind,r,u,q=1){
 group(0,0,r/153,0,()=>{
  plateBase(153)
  group(0,0,1,.05*sin(u),()=>{
   if(kind==='salad'){
    for(let k=0;k<7;k++)group(0,0,1,.898*k+u*.08,()=>leaf(0,-66,0,.7))
    group(0,0,.86,-.14,egg)
   }else if(kind==='steak'){group(0,0,1,-.12,steak);leaf(59,48,.77,.54)}
   else if(kind==='carrot')group(0,0,.8,.7,carrot)
   else if(kind==='rings')group(0,0,1,0,()=>rings(u))
   else if(kind==='empty')return;else if(kind==='rice'){
    for(let i=0;i<242;i++){let a=deco(i)*tau,z=sqrt(deco(i,2))*89;group(z*cos(a),z*sin(a),1,deco(i,3)*PI,()=>el(0,0,12,5,i%2?'#F4F3ED':'#EEE4BF','#8B8067',1.3))}
   }else{
    for(let i=0;i<3;i++){let on=clamp(q-i);if(on>0)group([-56,40,9][i]*min(1,q-1),[-30,-40,54][i]*min(1,q-1),(.73-.15*min(1,q-1))*K(on),-.44+i*.44,egg)}
   }
  })
 })
}
function nodeArc(x,r,p,on){group(x,0,1,0,()=>{arc(r,1,'#494949',2);arc(r,p,on?A:G,4);if(on)glow(0,0,r)})}
function food(id,u,D){
 switch(id){
  case 'trio':
    line(-264,0,264,0,'#858585',2)
    for(let i=0;i<3;i++){let a=u-.66*i,live=a>=0&&(i===2||a<.66)
     group((i-1)*272,0,.92+.08*K(a/.33),0,()=>{el(0,0,126,126,B);nodeArc(0,123,E(a/.65),live)
     if(i===0)group(0,0,.65,.65,carrot)
     else if(i===1)plate('portion',94,a,1+2*E(a/.72))
     else dial(88,max(a,0))},live?1:a<0?.28:.77)
    } break
  case 'prato':{
    let a=u
    let mode=a<3.03?'salad':a<4.2?'steak':'salad'
    let step=a<3.03?0:a<4.2?3.03:4.2
    let p=E((a-step)/.39)
    glow(0,0,239);utensils(158)
    group(0,0,1+.04*sin(u*3)-.17*(1-p),u*.25-(1-p)*1.3,()=>plate(mode,154,u))
    for(let i=0;i<3;i++)group(0,0,1,u*.48+i*2.094,()=>arc(176,.21,tint(fg,.72),3))
   }break
  case 'porcao':{
    let p=1+S((u-.64)/.6)+S((u-1.8)/.64)-S((u-3.12)/.66)+S((u-4.91)/.6)-S((u-6.17)/.7)
    group(-104,0,1,u*.125,()=>plate('portion',161,u,p))
    for(let i=0;i<3;i++){let k=1-clamp(i+1-p),y=82-i*83;rc(143,y-25,128,51,24,steel(142,y-25,100,56),'#8A8A8A',2);if(k>0)rc(145,y-23,124*k,47,18,gr(145,0,269,0,'#777777',A))}
    for(let i=0;i<13;i++)line(110,-112+i*19,(i%3?124:131),-112+i*19,G,2)
    group(-104,0,1,0,()=>arc(177,p/3,fg,5))
   }break
  case 'relogio':{
    for(let j=-1;j<=1;j+=2)for(let i=0;i<8;i++){let x=j*(192+i*25),h=8+28*(.5+.5*sin(u*4-i*.78))**3;line(x,-h,x,h,i%3===1?fg:'#878787',4)}
    glow(0,0,221);dial(150,u)
   }break
  case 'link':
    group(-198,0,1,.78+sin(u)*.14,carrot)
    arrow(-40,0,39,0,(u-.51)/.62)
    group(211,0,.89+.11*K((u-1.16)/.4),0,()=>plate('portion',131,u,1+2*S((u-1.11)/.7)),.36+.64*E((u-.7)/.6));break
  case 'dupla':
    for(let i of [0,1]){let a=u-(i?2.42:.1),x=i?211:-211
     group(x,3,.94+.06*K(a/.4),0,()=>{glow(0,0,190)
       plate('empty',149,a);if(a>=0)group(0,0,.83*K(a/.46),0,()=>i?rings(a):group(0,0,.69,.63+.09*sin(a*2),()=>{for(let i=-1;i<=1;i++)group(i*61,i===0?-19:14,.91,i*.33,carrot)}))
       arc(166,S(a/.98),fg,4)
     },.4+.6*E(a/.47))
    }
    group(0,22,K((u-3.66)/.38),0,()=>typ('?',0,0,81,fg));break
  default:return false
 }return true
}
function bean(){
 el(0,0,38,59,gr(-34,-37,32,42,'#AD7F50','#67401F','#341A0C','#744424'),'#D09455',1.7)
 path('M7 -58 C -31 0 22 17 -5 56',null,'#21120B',7)
 path('M11 -55 C -24 0 24 14 1 54',null,'#AD764B',2)
 path('M-10 -49 Q-31 -36 -33 -5',null,'#E8B96C94',3)
}
function cup(u){
 shade(0,91,173,48)
 el(0,79,175,51,chrome(-150,38,288,97),F,3);el(0,73,167,46,gr(0,24,0,121,'#858585','#DADADA','#FFFFFF'))
 el(0,76,136,31,null,'#999999',2);el(0,77,85,23,'#53535375')
 el(98,-1,51,39,null,'#6C6C6C',25);el(98,-6,51,39,null,gr(107,-42,129,26,'#FFFFFF','#AAAAAA','#EDEDED'),18)
 path('M-116 -55 Q-110 51 -58 84 Q 0 103 58 84 Q111 53 116 -55Z',gr(-109,-53,111,2,'#777777','#C6C6C6','#FFFFFF','#DCDCDC','#8C8C8C'),'#ECECEC',3)
 el(0,-55,116,34,'#BDBDBD',F,5);el(0,-51,106,26,'#522F17','#BF9464',4);el(0,-49,90,22,gr(0,-76,0,-24,'#1E1009','#4A2A18'))
 el(6,-48,90,18,null,'#E3A858',2.7,.3+sin(u)*.15,2.2)
 for(let i=0;i<21;i++){let a=deco(i)*5;el(98*cos(a),-50+21*sin(a),i%4+1,1.8,'#F8CC85a8')}
 for(let i=-1;i<2;i++)group(i*31,-73,.98,0,()=>{
   let yy=sin(u*3+i)*13;let g=gr(0,-116,0,-2,tint(fg,0),tint(fg,.68),tint(fg,.10))
   path('M0 0 C '+(yy-31)+' -46 '+(48+yy)+' -61 '+yy+' -116',null,g,7)
 })
}
function caffeine(u){
 group(0,0,1,-.64,()=>{
  for(let i=0;i<52;i++){let h=deco(i),x=deco(i,7)*32-16,y=(h-.5)*163*S(u/.75)
   el(x,y,3+i%3,3+i%3,i%3===0?fg:gray)}
  let y=S(u/.74)*64
  group(0,-y,1,0,()=>{path('M-60 0 L-60 -98 A60 60 0 0 1 60 -98 L60 0Z',gr(-60,0,60,0,'#545454',A,'#FAFAFA','#7E7E7E','#414141'),A,2);el(0,0,60,13,'#111111',A,4)})
  group(0,y,1,0,()=>{path('M-57 0 L-57 93 A57 57 0 0 0 57 93 L57 0Z',gr(-57,0,57,0,'#858585',F,'#EEEEEE','#BDBDBD','#686868'),F,2);el(0,0,57,12,'#717171',F,4)})
 })
}
function toast(u,jam,whole=false){
 path('M-111 115 L-111 -23 C-207 -118 -68 -154 2 -143 C131 -156 181 -72 111 -23 L111 115 Q110 140 88 138 L-90 138 Q-113 139 -111 115Z',gr(-125,-91,99,129,'#FBD885','#BC7A2D','#6F4118','#AE6921'),'#552F11',5)
 path('M-99 101 L-99 -34 C-182 -123 -29 -136 8 -128 C118 -139 159 -77 99 -33 L99 103 Q98 122 86 121 L-88 121 Q-99 121 -99 101Z',gr(-86,-113,88,135,whole?'#D6A05C':'#FFF1CD',whole?'#B87C38':'#F2C478',whole?'#855026':'#FBE2A4'))
 for(let i=0;i<140;i++){let x=(deco(i)-.5)*183,y=(deco(i,2)-.5)*215;group(x,y,1,deco(i,3)*3,()=>el(0,0,1+i%3,whole?6:2,i%2?'#80380854':'#FFF3BAA6'))}
 if(jam){
   let p=S((u-3.27)/1.33)
   group(0,0,1,0,()=>{
     c.beginPath();c.rect(-110,-128,220,255*p);c.clip()
     path('M-74 -36 Q-115 -97 -9 -98 Q113 -104 72 -20 Q 60 15 80 46 Q95 99 12 93 Q-91 106 -73 55 Q-56 8 -74 -36Z',gr(-77,-63,71,75,'#D76537','#952E1D','#631E14','#A74018'),'#803318',3)
     for(let k=0;k<61;k++)el((deco(k,3)-.5)*118,(deco(k,5)-.5)*168,3,1.5,'#F6C445A8')
     path('M-58 -63 Q-55 -89 17 -84 M-47 74 Q-12 88 10 74 M55 -9 Q46 5 66 57',null,'#FCE5C37A',6)
   })
   if(p>0&&p<1)group(0,-122+244*p,1,.2,()=>{rc(-92,-17,208,34,16,chrome(-87,-18,18,34));rc(106,-17,161,32,13,steel(117,-15,5,30),G,3)})
 }
}
function calc(u,s){
 shade(0,145,137,26)
 rc(-128,-157,256,334,30,chrome(-117,-159,244,337))
 rc(-128,-166,256,330,30,steel(-145,-167,210,338),G,3)
 rc(-108,-146,216,89,13,'#050505','#818181',2)
 group(0,0,1,0,()=>{halo(tint(A,.24),10);typ(s,0,-73,fit(s,191,63,'Bebas'),A,'Bebas')})
 for(let i=0;i<12;i++){let x=i%4*55-105,y=floor(i/4)*63-35,h=floor(u*6)%12===i
  rc(x,y,45,50,8,h?A:i%4===3?gold(x,y,26,42):gr(x,y,x,y+55,'#656565','#252525'),h?A:'#838383',1.3)
  if(i%4===3){line(x+12,y+25,x+33,y+25,B,4);if(i===3)line(x+22,y+14,x+22,y+35,B,4);if(i===11)line(x+12,y+35,x+33,y+35,B,4)}
  else el(x+22,y+23,4,4,h?B:F)
 }
}
function choco(u){
 for(let j=0;j<3;j++)for(let i=0;i<4;i++){
  let p=K((u-(j*4+i)*.065)/.48),focus=i===3&&j===0
  let sep=focus?S((u-1.69)/.6):0
  group((i-1.5)*113+sep*80,(j-1)*98-34*sep,p,-.16*sep,()=>{
   rc(-57,-48,114,110,3,'#341C12')
   rc(-57,-53,114,106,3,'#63361F')
   path('M-52 -47 H52 L40 -34 H-37 L-37 32 L-52 46Z','#AE704D')
   path('M52 -47 V45 H-51 L-38 34 H38 V-34Z','#301407')
   rc(-41,-36,82,72,4,gr(-40,-34,34,36,'#A0623F','#68371C'))
   rc(-32,-28,64,56,4,null,'#552A1D',2)
   group(0,0,.34,.61,bean)
  })
 }
}
function kitchen(id,u,D){
 switch(id){
 case 'cafe':
   group(-175,26,1,-.04,()=>cup(u))
   group(216,0,.79,.1*sin(u),()=>caffeine(max(0,u-.71)))
   group(28,12,E((u-.57)/.3),0,()=>{line(-25,-12,25,-12,fg,6);line(-25,12,25,12,fg,6);line(13,-30,-13,30,fg,7)});break
 case 'grao':
   for(let k=0;k<5;k++){let t=(u+.42*k)%2.1/2.1
    group(-330+220*t,-137+253*t*t,.54+.18*t,1.42+6*t,bean,sin(PI*t))}
   group(118,27,1.06+.06*sin(u*2),.03*sin(u*2),()=>cup(u));break
 case 'choco':group(0,-4,.92,-.12+.07*sin(u),()=>choco(u));break
 case 'medo':
   group(-185,0,.86,-.13,()=>plate('rice',153,u))
   group(185,0,.88,.18,()=>toast(u,false),E((u-1.3)/.45))
   for(let i=0;i<2;i++){let p=E((u-1.1-1.35*i)/.35);if(p>0)group(i?185:-185,0,1,-.72,()=>{line(-161,0,-161+322*p,0,B,15);line(-161,0,-161+322*p,0,A,7)})}break
 case 'pao':
   group(-61,0,.87,-.28-.07*sin(u*1.7),()=>toast(u,false));group(25+76*S((u-1.65)/.76),-9,.91,.09+.22*S((u-1.5)/.88),()=>toast(u,false,true));break
 case 'geleia':group(-10,0,1.1+.04*cos(2*u),-.1+.2*S((u-3.32)/.87),()=>toast(u,true));break
 case 'calc':
    group(0,0,.99+.058*sin(3*u),.085-.13*sin(u*1.54),()=>calc(u,'?'))
    for(let j=0;j<4;j++){let a=(j-1.5)*.95+u*.71,x=(j<2?-1:1)*(230+32*cos(a)),y=(j%2?102:-56)+23*sin(3*a);group(x,y,.89+.09*sin(u*3+j),.22*cos(a),()=>typ(['+','−','×','='][j],0,0,88,j%2===0?fg:gray))}break
 case 'manha':
    group(-164,21,.92,-.11,()=>cup(u))
    group(174,2,.92*K((u-.29)/.48),.19+.08*cos(u*2),()=>toast(u,false,true));break
 case 'ordem':
    group(-235,0,.69,.19,()=>toast(u,false,true))
    arrow(-98,0,83,0,(u-.32)/.64)
    group(226,0,.69+.1*K((u-.64)/.35),.082,()=>calc(u,'KCAL'),.2+.8*E((u-.59)/.51));break
 default:return false
 }return true
}


function heart(u){
 let bulge=1+.075*Math.pow((1+sin(u*7))*.5,5)
 group(0,5,bulge,-.1,()=>{
  let shape='M0 104 C-23 85 -132 13 -110 -54 C-95 -108 -34 -115 0 -62 C45 -122 105 -99 113 -42 C123 14 56 60 0 104Z'
  group(0,9,1,0,()=>path(shape,'#3A3A3A'))
  path(shape,gr(-101,-100,45,105,'#FFFFFF','#DCDCDC','#A3A3A3','#454545'),fg,2)
  path('M-91 -42 C-88 -86 -50 -91 -32 -72 M66 -75 Q85 -70 92 -49',null,'#FFFFFFAB',8)
  path('M-76 10 H-45 L-32 -10 L-10 43 L10 -27 L26 10 H66',null,'#141414',6)
 })
}
function gear(x,y,r,a){
 group(x,y,r/100,a,()=>{
  for(let i=0;i<12;i++)group(0,0,1,i*PI/6,()=>rc(-13,-105,27,36,4,chrome(-17,-96,44,14),G,1))
  el(0,0,87,87,chrome(-69,-78,140,160),F,2)
  el(0,0,68,68,steel(-73,-64,138,128),'#B4B4B4',3)
  for(let i=0;i<6;i++)group(0,0,1,i*PI/3,()=>el(0,-50,10,10,B,G,1.7))
  el(0,0,27,27,B,A,7);el(0,0,15,15,'#222222',G,2)
 })
}
function corn(x,y,z,a){
 group(x,y,z,a,()=>{
  path('M-24 -9 C-18 -26 18 -18 21 -6 Q32 21 5 20 Q-22 19 -24 -9',gr(-12,-17,22,14,'#FFE8AD',O,'#B46308'),'#552C04',2)
  path('M-15 -5 Q-6 8 14 -4',null,'#8A4B09',3)
  path('M-18 -7 Q-14 -16 2 -13',null,'#FFEEBB',3)
 })
}
function cereal(u){
 shade(0,127,168,22)
 let v=clamp(u/1.6)
 for(let i=0;i<12;i++){
  let t=(u*.76+deco(i,4))%1
  group(0,0,1,0,()=>corn(-82+deco(i,3)*182,-201+182*t*t,.72+deco(i)*.38,i+t*7),sin(PI*t)*clamp((3.5-u)*2))
 }
 path('M-178 -23 Q-139 119 -55 129 L55 129 Q140 121 178 -23Z',gr(-179,-5,167,59,'#9C9C9C','#FDFDFD','#E6E6E6','#898989','#545454'),G,3)
 el(0,-26,178,51,gr(0,-78,0,27,'#5B5247','#EBE7D8'),F,6)
 for(let i=0;i<53;i++){
  let a=deco(i)*tau,r=sqrt(deco(i,2))
  corn(140*cos(a)*r,-25+42*r*sin(a)-v*24,.68+deco(i,6)*.44,i*.41+.05*sin(u*4+i))
 }
 path('M-169 -5 Q0 62 169 -5',null,'#FDFDFD',7)
 path('M-133 43 Q-30 89 90 61',null,'#FCFCFC8A',6)
}
function choice(id,u,D){
 switch(id){
  case 'mente':{
    let p=S((u-1.25)/.48)
    group(-184,0,1.18-.17*p,0,()=>{glow(0,0,152);heart(u)},1-.28*p)
    group(178,0,.83+.17*p,0,()=>{if(p>.1)glow(0,0,189);gear(-34,18,111,u*.77);gear(85,-80,63,-1.36*u)},.25+.75*p)
    line(8,-92,8,92,'#97979777',2)
   }break
  case 'cereal':{
    let p=S((u-1.93)/.79)
    group(-181*p,20,1.14-.14*p,-.05+.04*sin(u*2),()=>cereal(u))
    arrow(19,0,107,0,(u-2.42)/.43)
    group(240,0,K((u-2.67)/.51)*(.93+.07*cos(u*4)),.1*sin(u*2),()=>{
     glow(0,0,175)
     arc(138,E((u-3)/.82),tint(fg,.63),3)
     path('M13 -113 L-81 21 H-17 L-39 123 L84 -21 L14 -17 L59 -113Z',gr(-35,-113,64,105,'#F6C445','#F6C445','#BE7C17'),fg,4)
    })
   }break
  case 'foco':{
    let p=E((u-1.67)/1.77)
    glow(0,0,170)
    group(0,0,.43+.53*p,0,()=>heart(u))
    for(let j=0;j<3;j++){
     let r=96+j*38,v=S((u-1.57-j*.33)/.79)
     for(let side of [-1,1])group(side*v*(144+j*39),0,1,side<0?PI:0,()=>{
      el(0,0,r,r,null,chrome(-57,-r,72,r*2),16,-1.51,1.51)
      el(0,0,r-11,r-11,null,A,2,-1.24,1.24)
     },1-.67*v)
    }
   }break
  default:return false
 }return true
}
function ball(u){
 const phi=(1+sqrt(5))/2,points=[]
 for(let a of [-1,1])for(let b of [-phi,phi])points.push([0,a,b],[b,0,a],[a,b,0])
 const norm=v=>v.map(x=>x/Math.hypot(...v))
 const cam=v=>{
   let [x,y,z]=norm(v),a=u*1.6,b=.41+u*.37
   return [x*cos(a)+z*sin(a),y*cos(b)-(z*cos(a)-x*sin(a))*sin(b),y*sin(b)+(z*cos(a)-x*sin(a))*cos(b)]
 }
 const proj=v=>cam(v).map(x=>x*120)
 let skin=c.createRadialGradient(-48,-53,5,-26,-28,147)
 skin.addColorStop(0,F);skin.addColorStop(.57,'#E9E9E9');skin.addColorStop(.86,'#A8A8A8');skin.addColorStop(1,'#535353')
 el(0,0,120,120,skin,'#E2E2E2',2)
 c.save();c.beginPath();c.arc(0,0,120,0,tau);c.clip()
 for(let p of points){
  let [x,y,z]=proj(p)
  if(z < -40)continue
  let list=[]
  for(let q of points)if(abs(Math.hypot(...q.map((k,i)=>k-p[i]))-2)<.001){
    let f=proj(q.map((k,i)=>k+2*p[i])),g=proj(q.map((k,i)=>2*k+p[i]))
    list.push(f)
    if(f[2]>0&&g[2]>-5)line(f[0],f[1],g[0],g[1],'#626262',2.5)
  }
  if(z<0)continue
  list.sort((p,q)=>Math.atan2(p[1]-y,p[0]-x)-Math.atan2(q[1]-y,q[0]-x))
  c.beginPath();for(let [j,v] of list.entries())j===0?c.moveTo(v[0],v[1]):c.lineTo(v[0],v[1])
  c.closePath();style(steel(x-49,y-43,86,76),'#2D2D2D',1.7)
 }
 light(-54,-58,72,F,.29);c.restore()
}
function cookbook(u){
 shade(0,115,262,42)
 let y=sin(u*1.6)*4
 group(0,y,1,-.04+.03*sin(u*2),()=>{
  for(let side of [1,-1])group(0,0,1,0,()=>{
    c.scale(side,1)
    path('M-5 -108 Q 122 -165 244 -106 L244 148 Q 110 119 -5 159 Z',steel(0,-95,244,201),A,5)
    for(let i=3;i>=0;i--)group(0,i*6,1,0,()=>path('M0 -111 Q 97 -161 231 -119 L231 115 Q107 86 0 136Z',gr(0,0,231,0,'#939393','#F9F9F9','#EDEDED','#FEFEFE'),'#A9A9A9',2))
  })
  path('M-11 -112 L-11 133 L-49 148 L-49 -126Z','#34230928');path('M-178 62 L-144 58 L-144 156 L-161 144 L-178 160Z',gold(-178,55,45,80))
  function page(k){
   group(-121,-31,.61,-.26,()=>k%2?egg():carrot())
   for(let i=0;i<3;i++)line(-203,60+16*i,-41-14*i,56+16*i,'#626262',5)
   group(113,-87,.37,.82,()=>leaf(0,0,0,1.29))
   for(let i=0;i<6;i++){
     line(71,-38+i*23,201-(i%3)*20,-41+i*23,'#666666',6)
     rc(41,-45+i*23,12,12,2,null,'#515151',2)
     if((u%2.62)>.17+i*.3)path('M39 '+(-42+i*23)+' l8 7 l14 -18',null,'#687809',5)
   }
  }
  page(floor((u+.33)/2.62))
  let p=S((u%2.62-1.97)/.65)
  if(p>0&&p<1){
    c.save();c.scale(cos(PI*p),1)
    path('M0 -111 Q 97 -181 231 -129 L231 107 Q107 79 0 136Z',gr(0,0,231,0,'#919191','#FAFAFA','#D8D8D8','#FFFFFF'),'#C7C7C7',2)
    c.restore()
  }
 })
}
function pan(u){
 let t=u%1.64/1.64,w=Math.max(0,sin(t*PI)),kick=sin(t*tau)
 shade(-45,154,216,18)
 group(-54,58-26*kick,1,.11*kick-.08,()=>{
  rc(135,-5,191,24,11,chrome(137,-5,13,22))
  rc(218,-16,182,44,19,steel(201,-16,9,44),G,3)
  el(361,5,14,7,B,G,2)
  el(0,0,190,57,gr(0,-55,0,43,'#080808','#3A3A3A','#242424'),G,6)
  for(let j=0;j<27;j++){
    let h=deco(j,4)*128+71,x=(deco(j)-.5)*268+kick*37,yy=3+(deco(j,3)-.5)*37-h*w
    group(x,yy,.59,j+u*4,()=>{
     if(j%3===0)leaf(0,0,.4,.63)
     if(j%3===1){el(0,0,31,16,gold(-27,-19,59,32),'#FABC53',2);el(1,-2,15,8,'#C97518')}
     if(j%3===2){el(0,0,27,26,null,'#FAEDBB',7);el(0,0,18,18,null,'#ECB45E',4)}
    })
  }
  path('M-190 0 C-177 62 -145 92 0 94 Q167 94 190 0 Q180 62 0 60 Q-169 60 -190 0Z',steel(-181,26,366,63),G,3)
  el(0,0,190,57,null,chrome(-190,0,376,6),5,0,PI)
  path('M-130 73 Q-64 91 50 86',null,'#CFCFCF99',3)
 })
}
function practice(id,u,D){
 switch(id){
  case 'bola':{
   let p=u%1.41/1.41,h=4*p*(1-p)
   shade(13,151,148-64*h,22-11*h)
   group(92*sin(u*2.2),36-h*117,1-.08*h,0,()=>{c.scale(1+max(0,.11-h),1-max(0,.13-h));ball(u)})
   for(let i=-1;i<=1;i+=2)group(0,0,1,0,()=>{c.scale(i,1);path('M137 142 Q203 128 229 90 M168 153 Q205 153 251 117',null,A,5)},clamp(1-2*h))
  }break
  case 'livro':group(0,-25,.97,0,()=>cookbook(u));break
  case 'panela':pan(u);break
  default:return false
 }return true
}
function dumbbell(u){
 let p=1-S(abs((u%1.48)/.74-1)),h=64-142*p
 shade(0,168,243-74*p,27-13*p)
 group(0,h,1+.06*p,.11*sin(4.24*u)-.09,()=>{
  rc(-298,-24,596,48,18,chrome(0,-24,0,48),'#9B9B9B',2)
  for(let i=-14;i<15;i++)line(i*7-7,-21,i*7+7,21,'#30303093',2.3)
  for(let k of [-1,1])group(0,0,1,0,()=>{
   c.scale(k,1)
   rc(106,-43,35,86,10,chrome(0,-43,0,86))
   for(let j=0;j<2;j++){
    let x=137+j*68,r=110-j*20
    rc(x,-r,69,2*r,21,steel(x,-r,6,2*r),G,3)
    rc(x+7,-r+4,49,r*2-8,15,gr(x,-r,x,r,'#242424','#7E7E7E','#252525','#050505','#353535','#161616'),B,4)
    rc(x+17,-r+4,8,2*r-8,4,gr(x,-r,x,r,'#444444',A,'#878787','#2D2D2D',A))
    line(x+17,-r+14,x+48,-r+14,'#FFFFFFAA',4)
   }
   rc(276,-34,26,68,9,chrome(0,-34,2,68),G,2)
   for(let i=0;i<3;i++){let y=55-i*49,z=355;group(z,y,.86,0,()=>path('M-24 16 L0 -5 L24 16',null,A,7),.17+.82*clamp(p*3-i))}
  })
 })
}
function calendar(u){
 let p=clamp(u/2.2),flip=clamp((u-2.52)/1.5)*2
 shade(1,159,179,27)
 group(-52,2,1,.045*sin(u*2),()=>{
  rc(-206,-120,412,281,28,chrome(-206,-120,412,281),G,2)
  rc(-206,-134,412,281,27,steel(-206,-134,412,281),G,3)
  function page(fill){
   rc(-200,-85,400,226,21,gr(-194,-114,201,141,'#C0C0C0',F,'#DBDBDB'))
   for(let i=0;i<28;i++){
    let x=i%7*53-178,y=floor(i/7)*49-67
    rc(x,y,39,37,6,'#ADADAD')
    if(i<fill){
     rc(x,y,39,37,6,B)
     group(x+17,y+19,K((fill-i)*1.11),0,()=>path('M-9 -1 L-2 7 L12 -9',null,A,5))
    }
   }
  }
  page(u>2.52?(flip%1)*28:p*28)
  if(flip>0&&flip<2){
   let a=flip%1
   c.save();c.translate(0,-86);c.scale(1,1-S(a)*1.22);c.translate(0,86)
   page(28);c.restore()
  }
  for(let j of [-1,1]){
   el(j*133,-114,16,16,B,G,2)
   rc(j*133-10,-167,20,61,9,chrome(j*133-10,-167,18,0),F,1)
  }
 })
 group(205,60,.97*K((u-2.1)/.5),0,()=>{shade(0,28,103,98);dial(110,2*u)})
}
function message(x,y,z,u){
 group(x,y,z,.02*sin(3*u),()=>{
  path('M-76 -62 H76 Q120 -62 120 -24 V16 Q120 54 83 54 H-38 L-92 86 L-84 54 Q-120 54 -120 19 V-25 Q-120 -62 -76 -62Z',gr(-65,-50,53,96,'#E9E9E9',A,'#A0A0A0'),'#818181',3)
  if(u<1.79){
   for(let j=-1;j<=1;j++)el(j*41,-4-10*sin(u*7-j*1.46),11,11,B)
  }else group(0,0,K((u-1.79)/.39),0,()=>{
   path('M-50 3 L-28 22 L10 -24 M-14 8 L3 22 L46 -24',null,B,10)
  })
 })
}
function phone(u){
 let p=S((u-1.36)/.74)
 shade(-107*p,175,119,17)
 group(-103*p,1,.97+.033*sin(2*u),-.21+.27*p+.035*sin(u*4),()=>{
  rc(-103,-180,215,374,31,chrome(-108,-127,199,125))
  rc(-103,-187,206,374,31,B,'#DEDEDE',4)
  rc(-94,-177,188,354,23,gr(-93,-126,92,142,'#373737','#111111','#1D1D1D'),G,1.5)
  rc(-42,-171,84,19,12,B)
  el(28,-162,6,6,'#545755')
  rc(-31,158,62,5,3,F)
  el(0,-45,48,48,steel(-43,-85,85,85),A,2)
  el(0,-58,15,15,F);path('M-28 -21 Q-24 -43 0 -39 Q24 -43 28 -21 Q1 -7 -28 -21Z',F)
  for(let i=0;i<3;i++)rc(-56,40+i*22,i===2?76:112,8,4,i?G:A)
  path('M-93 -101 L93 15 V55 L-93 -59Z','#FFFFFF0B')
 })
 if(p>.01){
  let b=u-1.53
  group(111,-8,1,0,()=>{for(let i=0;i<3;i++)arc(124+((i/3+u*.53)%1)*99,1,tint(A,.38*(1-(i/3+u*.53)%1)),3)})
  message(127,2+sin(u*3)*7,K(b/.4)*1.16,b)
 }
}
function contactRhythm(u){
 for(let j=0;j<2;j++){
  let y=j?86:-86,a=u-j*.44
  group(-269,y,K(a/.44),0,()=>{
   el(0,0,65,65,steel(-67,-64,133,129),j?A:G,3)
   el(0,-15,21,21,j?A:F)
   path('M-40 34 Q-32 -3 0 6 Q32 -3 40 34 Q0 57 -40 34Z',j?A:F)
  })
  let speed=j?1.39:.64,r=.5+.5*sin(u*speed*3.3)
  line(-156,y,309,y,'#646464',3)
  for(let i=0;i<29;i++){
   let x=-148+i*16
   let val=(.5+.5*cos((x+152)*.027*(j?2:1)-u*speed*3.3))**5,h=4+val*(21+19*deco(i,j+1))
   if(a>.14+i*.045)line(x,y-h,x,y+h,j?fg:gray,5)
  }
  if(a>1.79)group(344,y,.36+.032*r,0,()=>message(0,0,1,(u*(j?1.8:1))%3))
 }
}
function contact(id,u,D){
 switch(id){
  case 'treino':group(0,-15,.956,0,()=>dumbbell(u));break
  case 'agenda':calendar(u);break
  case 'fone':group(0,-24,.91,0,()=>phone(u));break
  case 'ritmo':contactRhythm(u);break
  default:return false
 }return true
}
// Todas as peças no plano preto são desenhadas na escala da composição.
// Os perfis claros e escuros permitem acompanhar o casal na segunda metade.
const alu=(w=100)=>gr(-w,0,w,0,'#313233','#999A9B','#FDFDFD','#A7A7A7','#565657','#292929','#8D8D8D','#DFDFDF','#545454')
const milk=(w=80)=>gr(-w,-w,w,w,'#858585','#FFFFFF','#FAFAFA','#898989')
function glint(x,y,p,s=1) {
 const h=sin(PI*clamp(p)); if(h<.02)return
 group(x,y,h*s,p*.51,()=>{light(0,0,62,F,.42);path('M0 -39 Q3 -4 26 0 Q3 2 0 39 Q-4 3 -26 0 Q-3 -4 0 -39Z',F)})
}
function track(r,p,t,extra=0){
 group(0,0,1,t*.18,()=>{
  arc(r,1,'#353535',2); arc(r,p,F,4.4,-PI/2+.05*t)
  for(let i=0;i<48;i++){
   let a=i/48*tau,g=i%4?5:12
   line((r+9)*cos(a),(r+9)*sin(a),(r+9+g)*cos(a),(r+9+g)*sin(a),i%4?'#535353':'#A8A8A8',i%4?1.4:2.6)
  }
  if(extra){let a=tau*p-PI/2+.05*t;el(r*cos(a),r*sin(a),6,6,F)}
 })
}
function avatar(x,y,s,kind=0,p=1,t=0){
 group(x,y,s,0,()=>{
  let dark=kind%2
  el(0,6,83,83,steel(-88,-88,177,177),'#242424',4)
  el(0,0,84,84,dark?milk(103):steel(-88,-88,177,177),chrome(-75,-77,149,149),5)
  el(0,0,76,76,null,dark?'#969696':'#666666',1.7)
  c.save();c.beginPath();c.arc(0,0,72,0,tau);c.clip()
  let body='M-62 78 C-57 -16 57 -16 62 78Z'
  path(body,dark?steel(-40,12,94,77):milk(60),dark?'#151515':'#888888',2)
  el(0,-23,31,31,dark?steel(-17,-53,57,60):milk(47),dark?'#383838':F,2)
  path('M-74 -12 Q-41 -100 57 -76 L-74 25Z','#FFFFFF0E')
  c.restore()
  if(p>0)arc(94,E(p),A,3,-PI/2+.34*t)
 })
}
function pair(t,heartOn=false){
 let a=E(t/.62),b=K((t-.14)/.52)
 let l=124+(1-a)*157+9*sin(1.75*t)
 let r=121+(1-b)*137+7*sin(1.8*t+.54)
 group(0,0,1,0,()=>{line(-l,0,r,0,'#343434',3);line(-l,0,-l+(r+l)*E((t-.2)/.76),0,F,3)})
 avatar(-l,3+sin(3*t)*3,1.13,0,(t-.16)/.85,t)
 avatar(r,-3+cos(2.4*t)*4,1.13,1,(t-.3)/.87,-t)
 if(heartOn)group(0,2,.54*K((t-.5)/.45),0,()=>heart(t))
 else group(0,0,.98*K((t-.48)/.37),0,()=>{el(0,0,24,24,B,A,2.6);line(-10,0,10,0,F,4);line(0,-10,0,10,F,4)})
}
function bucket(t){
 const gush=S((t-1.05)/.85)
 const drift=sin(t*2.17)
 let x=8*drift, y=-4-9*S((t-1.25)/.28)+3.7*sin(3.5*t)
 let r=-.107+.09*sin(3*t)+.18*gush
 glow(x,y,236)
 group(x,y,1.02+.15*gush,r,()=>{
  // Escova do metal e alça articulada.
  const bowl='M-112 -46 Q-108 -64 0 -70 Q105 -62 112 -46 L86 75 Q80 111 0 111 Q-79 111 -86 75Z'
  path('M-104 -15 C-137 -187 143 -173 104 -15',null,'#343434',13)
  path('M-105 -16 C-137 -187 143 -173 105 -16',null,chrome(-110,-111,210,86),8)
  path('M-37 -123 Q0 -136 38 -121',null,'#141414',20)
  path('M-37 -123 Q0 -136 38 -121',null,chrome(-37,-132,70,16),11)
  path(bowl,alu(120),'#ACACAC',2.4)
  c.save();c.clip(new Path2D(bowl))
  for(let i=0;i<110;i++){let v=i*1.46-44;line(-116,v,119,v-4,i%2?'#0000000D':'#FFFFFF13',.74)}
  for(let i of [0,1,2]) {
   let v=45+i*21,w=93-i*3
   path('M-'+w+' '+v+' Q0 '+(v+35)+' '+w+' '+v,null,'#1114',5)
   path('M-'+w+' '+(v-2)+' Q0 '+(v+32)+' '+w+' '+(v-2),null,'#FFFFFF86',2)
  }
  let z=-250+(t*.58%1)*500
  path('M'+z+' -66 l55 0 l-49 195 h-47Z','#FFFFFF21');c.restore()
  for(let s of [-1,1]){
   el(96*s,-13,10,12,B);el(96*s,-15,9,10,chrome(-4+96*s,-24,8,20))
  }
  el(0,-43,119,29,alu(121),A,2)
  el(0,-49,118,29,chrome(-93,-70,193,40),F,2.5)
  el(0,-50,110,22,steel(-72,-79,154,30),B,2)
  c.save();c.beginPath();c.ellipse(0,-50,109,22,0,0,tau);c.clip()
  for(let w=0;w<3;w++){
   c.beginPath()
   for(let i=-113;i<=114;i+=4){let h=-55+w*6+5*sin(i*.047+6*t+w*1.7)+4*sin(t*4.1-w*2+i*.027)-i*r+.04*i*drift; if(i===-113)c.moveTo(i,h);else c.lineTo(i,h)}
   c.lineTo(114,0);c.lineTo(-115,0);c.closePath();style(['#617986','#9FB7C3','#C5D7DB'][w],F,1.7)
  } c.restore()
  glint(-78,-68,t/.86,.77);glint(86,-61,(t-1.76)/.83,.74)
  for(let s of [-1,1]){
   let xx=79*s,yy=s>0?10:31
   el(xx,yy,9,10,B,'#DDD',2.1)
   for(let j=0;j<19;j++){
    let q=(j/19+t*(1.52+.19*gush)+(s<0?.5:0))%1
    let reach=(91+89*gush)*(1+.07*sin(3*t+s))
    let a=xx+s*reach*q, b=yy-74*q+162*q*q
    let v=(1-q*.57)*(4.8+gush*2.1+1.7*sin(50*q))
    group(a,b,1,Math.atan2(-74+324*q,reach*s),()=>{el(0,0,1.8*v,v,'#A2BBC8');el(-1,-v*.36,v,v*.34,'#FCFEFF')},1-.84*S((q-.68)/.33))
   }
  }
 })
 for(let s of [-1,1])for(let i=0;i<3;i++){
  let k=(t*1.24+i*.33+.1*s)%1
  el(s*(189+76*gush),129+gush*6,65*k,10*k,null,tint('#DBEEF5',.72*(1-k)),2)
 }
 for(let i=0;i<3;i++){
  let a=t*2.6+i*tau/3,z=1-S((t-1.13)/.54)
  if(z>0){
   let xp=[-268,232,333][i]+[36,25,19][i]*sin(a)
   let yp=[-47,-94,27][i]+27*cos(a)
   line(xp,yp,i===0?-128:126,-34,'#656565',2.3)
   avatar(xp,yp,.61*z,i,t/.91,t)
  }
 }
}
function lineUp(t){
 let z=clamp(t/1.9),b=S(z)*2.15
 line(-350,0,350,0,'#777',2)
 for(let j=-3;j<6;j++){
  let x=(j-b)*157, v=1-S((abs(x)-209)/161)
  avatar(x,sin(t*4+j)*6,(.7+.39*Math.exp(-x*x/7500))*v,j+4,0,t)
 }
 track(108,clamp(t/1.8),t,1)
}
function returning(t){
 const p=E((t-.32)/1.53)
 group(0,0,.75,0,()=>pair(t+1.8))
 group(0,0,1,0,()=>{
  c.scale(1.82,1)
  arc(128,1,'#353535',2)
  let a=-PI*.83+tau*.93*p
  arc(128,.93*p,F,3.7,-PI*.83)
  group(cos(a)*128,sin(a)*128,1,a+PI/2,()=>path('M-12 -10 L4 0 L-12 9',null,A,4))
 })
 if(t>1.54)group(224,-68,.75*K((t-1.54)/.28),0,()=>{el(0,0,42,42,F);path('M-19 0 L-4 15 L21 -16',null,B,9)})
}
function book(t,mode){
 const quick=mode==='agenda2',end=mode==='consulta'
 const turns=quick?2.66:end?.82:1.32
 const progress=clamp(t/(quick?1.64:2.26))
 const flap=((progress*turns)%1)
 const off=end?135*S((t+.08)/1.3):0
 group(off,0,end?.82:1,-.07+.052*sin(2*t),()=>{
  rc(-146,-110,292,248,24,chrome(-146,-110,293,230),G,2)
  for(let i=0;i<3;i++)rc(-141,-108-i*5,282,238,17,gr(0,-113,86,153,F,'#D5D5D5','#888'),G,2)
  function sheet(){
   rc(-141,-117,282,234,16,gr(-122,-98,148,121,'#B4B4B4',F,'#C6C6C6'))
   path('M-141 -67 V-104 Q-141 -117 -125 -117 H125 Q141 -117 141 -104 V-67Z',steel(-130,-138,178,114))
   for(let i=0;i<28;i++){
    let x=(i%7-3)*36,y=floor(i/7)*38-37
    el(x,y,8.5,8.5,i==17?'#0A0A0A':'#A0A0A0')
   }
  }
  sheet()
  if(flap>.01&&flap<.93&&progress<1){
   c.save(); c.translate(0,-107);c.scale(1,1-S(flap/.92)*.97);c.translate(0,107);sheet();c.restore()
  }
  for(let s of [-1,1]){
   el(s*90,-91,13,13,B,'#9A9A9A',3)
   rc(s*90-8,-144,16,58,8,chrome(-8+s*90,-130,16,0),F,1)
  }
  let q=E((t-(end?.89:quick?1.12:1.74))/.52)
  if(q>.01)group(0,39,1,0,()=>{arc(24,q,B,5,-2.0);arc(26,q,B,1.7,-1.8)})
  if(!end){
   let s=E((t-(quick?1.15:2.72))/.35)
   if(s>0){line(-100,86,-100+210*s,86-156*s,F,18);line(-100,86,-100+210*s,86-156*s,B,10)}
  }
 })
 if(end){
   let s=K((t-.18)/.58)
   group(-143,0,s*.63,0,()=>pair(t+.6,true))
   if(t>1.18)glint(231,-95,(t-1.18)/1.12,1.1)
 }else{
  for(let s of [-1,1])group(232*s,0,.8*K((t-.31)/.45),0,()=>{for(let i=0;i<9;i++){let k=sin(i*.68-t*4);line(i*s*13-55*s,-10-16*k, i*s*13-55*s,10+16*k,'#BBB',3)}})
 }
}
function thinking(t,food){
 const p=E((t-.11)/.78),b=K((t-.42)/.62)
 avatar(-161*p,30,1.09,1,t/.73,t)
 for(let i=0;i<3;i++)group(-33+33*i,50-27*i,K((t-.12-i*.1)/.37),0,()=>el(0,0,7+i*2.1,7+i*2.1,A))
 group(158,-20,b,0,()=>{
   path('M-88 57 C-172 54 -159 -55 -85 -57 C-60 -140 56 -138 79 -72 C162 -89 185 45 108 60 C103 101 38 119 8 95 C-31 126 -90 101 -88 57Z',steel(-90,-122,170,244),'#DBDBDB',4)
   if(!food)avatar(6,-6,.8,0,0)
   else group(4,-5,.77,0,()=>dial(92,t))
 })
}
function band(t){
 let p=E((t-.27)/.8),w=E((t-1.45)/.9),s=1-S((t-3.82)/.64)
 avatar(0,0,1.23,1,p,t)
 for(let j of [-1,1]){
  group(0,0,1,j*(.21+.09*w),()=>{
   let a=(j<0?p:w)*s
   if(!a)return
   let left=-390,right=left+a*780
   c.save();c.beginPath();c.rect(-390,-146,right-left,300);c.clip()
   let strip='M-390 -12 Q0 79 390 -12'
   path(strip,null,'#050505',37);path(strip,null,chrome(-170,0,371,84),29)
   for(let k=-20;k<20;k++){let x=k*18,y=33-x*x*.00029;line(x,y-8,x+5,y+6,'#333333AA',2.7)}
   c.restore()
  })
 }
 if(t>2.95)group(0,34,K((t-2.95)/.42)*s,0,()=>{el(0,0,26,26,alu(28),F,3);path('M-10 -7 L8 9 M-10 9 L8 -7',null,B,4)})
}
function hook(t){
 const gap=67-54*S(t/.43)+64*S((t-.79)/.48)
 for(let j of [-1,1])group(0,gap*j,1,j*.04*sin(t*5),()=>{
  rc(-235,j<0?-37:6,470,33,9,alu(233),G,2)
  for(let i=-230;i<231;i+=10){
   group(i+5*(j<0?0:1),0,1,0,()=>{
    if(j===1)path('M-2 7 Q-8 -30 3 -15 Q8 -7 2 0',null,'#D4D4D4',3)
    else path('M-1 -5 Q-7 27 4 12 Q8 6 3 2',null,A,2.5)
   })
  }
 })
 for(let j of [-1,1])if(t>.72)arrow(0,65*j,0,130*j,(t-.72)/.53)
}
function sparkleRings(t){
 let p=E((t-.02)/.77)
 const ring=(x,r,col,part=false)=>group(x,0,1,r,()=>{
  for(let i=0;i<3;i++){
   let a=part?.03:0,b=part?1.64:tau
   el(0,0,89,112,null,i===0?'#101010':i===1?col:gr(0,-104,0,112,'#FFFA','#FFFFFF06','#FAFAFA7D'),[32,25,11][i],a,b)
  }
 })
 let x=209-149*p
 ring(x,.48,chrome(-70,-100,159,182));ring(-x,-.49,gold(-133,-134,218,267));ring(x,.48,chrome(-70,-100,159,182),true)
 glint(13,-76,(t-.72)/.65,1.1)
}
function wallet(t){
 const p=E((t-.12)/1.04)
 group(0,9,1,-.1+.1*p,()=>{
  for(let j of [-1,1]){
   group((125*p)*j,0,1,0,()=>{
    rc(-131,-99,262,198,21,gr(-113,-92,131,107,'#454545','#222','#060606'),'#BBB',3)
    c.save();c.setLineDash([6,6]);rc(-120,-88,240,176,13,null,'#898989',1.6);c.restore()
    for(let k=0;k<3;k++)rc(-101,-58+k*31,202,81,11,steel(-95,-100,88,180),'#797979',2)
    if(j>0) {
      rc(-5,-32,117,63,13,gr(-21,-33,66,35,'#151515','#424242','#090909'),'#777',3)
      el(26,0,13,13,chrome(9,-14,24,26),F,2)
    }
   })
  }
  if(p>.2)line(0,-91,0,91,'#777',2.5)
 })
 if(t>1.08)for(let j=0;j<5;j++){
  let a=(j-2)*.54-1.57,r=66+61*E((t-1.12)/.52)
  group(0,-17,1,0,()=>line(r*cos(a),r*sin(a),(r+26)*cos(a),(r+26)*sin(a),A,3.7),1-S((t-1.72)/.54))
 }
}

function art(id,u,D){
 switch(id){
 case 'cenoura':return group(0,0,1.04,.69+.10*sin(3*u),carrot)
 case 'coracao':return heart(u)
 case 'salada':return plate('salad',150,u)
 case 'carne':return plate('steak',150,u)
 case 'balde':return bucket(u)
 case 'pessoas':return lineUp(u)
 case 'casal':return pair(u)
 case 'retorno':return returning(u)
 case 'consulta':return book(u,'consulta')
 case 'lembrar':return thinking(u,false)
 case 'velcro':return hook(u)
 case 'laco':return band(u)
 case 'aliancas':return sparkleRings(u)
 case 'carteira':return wallet(u)
 }
 if(!(food(id,u,D)||kitchen(id,u,D)||choice(id,u,D)||practice(id,u,D)||contact(id,u,D)))throw Error('Sem desenho '+id)
}
function paper(t){
 // Filetes móveis no espaço coberto pela interface do aplicativo.
 const amp=.6+.4*cos(t*.9)
 c.save()
 for(let i=0;i<22;i++){
   let a=i/21
   c.beginPath()
   c.moveTo(-10,1580+a*320+28*cos(.9*t+.8*a))
   c.bezierCurveTo(240+67*cos(.69*t+a),1505+750*a+44*sin(.63*t),590+68*sin(.9*t),2070-685*a+32*cos(.91*t),1100,1875-a*295+51*sin(.82*t+a))
   c.lineWidth=1.8;c.strokeStyle=tint(fg,.046+.051*a+.019*amp);c.stroke()
 }
 c.restore()
}
function camera(t,h,z){frameCamera(t,h,z);paper(t)}
function body(t,q){
 const i=d.vis.findLastIndex(v=>v.t<=t+.00001),v=d.vis[i]
 const u=t-v.t,mo=v.what!=='talk',next=d.vis[i+1]?.what,prev=d.vis[i-1]?.what
 let depth=mo?1:0
 if(!mo&&next&&next!=='talk')depth=S(1-(v.b-t)/.32)*.67
 if(mo&&prev==='talk')depth=.67+.33*E(u/.18)
 if(!mo&&prev&&prev!=='talk')depth=max(depth,1-S(u/.29))
 const [n,elapsed]=tick(t)
 const punch=q?.s.includes('*')?E((t-q.t+.02)/.25)*(1-S(1-(q.b-t)/.22)):0
 const close=[1.59,1.65,1.63,1.57][n%4]+min(elapsed*.015,.085)+punch*.058
 const h=1112-287*depth,z=close*(1-depth)+(1.175+.025*sin(t*1.55))*depth
 camera(t,h,max(z,h/720+.004))
 if(mo){
  ac.clearRect(0,0,940,476);ac.globalCompositeOperation='lighter'
  for(let k=0;k<3;k++){
   const a=u+(k-1)/177,enter=E(a/.32),leave=S(1-(v.b-v.t-a)/.20)
   c=oc;c.clearRect(0,0,940,476)
   group(470+(1-enter)*76-leave*54,239+(1-enter)*41+sin(t*1.85)*5,(.90+enter*.076+.023*sin(.82*a))*(1-leave*.08),.045*(enter-1)-leave*.065,()=>art(v.what,max(0,a),v.b-v.t),enter*(1-leave))
   ac.globalAlpha=k===1?.5:.25;ac.drawImage(object,0,0)
  }
  c=screen;c.drawImage(sum,X-421,1009-213,842,426)
 }
 if(q)caption(q,t,mo)
}


function symbol(name,t,u){
 if(name==='cenoura')group(0,0,.635,.68+.09*sin(3*t),carrot)
 else if(name==='porcao')plate('portion',91,t,1+2*E(u/.52))
 else if(name==='relogio')dial(88,t)
 else if(name==='cafe')group(0,15,.49,0,()=>cup(t))
 else group(0,0,.29,0,()=>art(name,max(.76,t),4))
}
function scene(t){
 const q=current(t)
 if(t>=T2)return body(t,q)
 camera(t,816,1.264+.018*sin(t*1.6)+(t<T0?.024:.017))
 const {lead,main,pivot}=titleText(),open=S((t-T0+.032)/.46)
 const center=1006,y0=1069-41*open,count=d.symbols.length,show=pivot&&pivot.length<=2
 if(show&&open<1){
  group(X,y0,1-.94*S((t-T0+.033)/.24),0,()=>{
   for(let k=0;k<42;k++){
    const a=k*tau/42+sin(.7*t)*.09
    line(cos(a)*113,sin(a)*113,cos(a)*(k%7?116:121),sin(a)*(k%7?116:121),tint(fg,k%7?.39:.8),2)
   }
   arc(132,1,'#4A4A4A',2);arc(132,E(t/.99),fg,4)
   group(0,0,1+.057*sin(PI*clamp((t-T0*.36)/.37)),0,()=>typ(pivot,0,78,fit(pivot,182,178),fg))
  },1-S((t-T0+.047)/.22))
 }
 if(open>0&&count>1)line(X-(count-1)*136,center,X+(count-1)*136,center,tint(F,.5*open),2.5)
 for(let [j,name] of d.symbols.entries()){
  const target=(j-(count-1)/2)*272
  const orig=show?[-285+21*sin(3*t),247+58*sin(2*t),293-45*sin(2*t)][j]:target
  const x=X+(1-open)*orig+open*target
  const y=y0+(1-open)*(show?[-56+93*sin(t*1.91),-79+15*sin(2.65*t),74+15*sin(2.65*t)][j]:sin(t*2+j)*6)+open*(center-y0)
  const u=t-(items[j]?.t??T1),live=clamp(S((u+.095)/.18)-(j<count-1?S((t-(items[j+1]?.t??T2)+.10)/.2):0))
  const z=(show?.536+.274*open:.87-.06*open)+.183*live+.035*sin(3*t+j)
  group(x,y,z,0,()=>{
   el(0,0,125,125,bg);arc(122,1,'#6A6A6A',2.5)
   arc(122,open<1?S((t-.01)/.77):E(u/.46),F,open<1?3:5)
   symbol(name,t,u)
  },(1-.4*open)+.4*max(live,u>0?.72:0))
 }
 if(t<T0){
  typ(lead,X,911,fit(lead,756,81,'Bebas'),F,'Bebas')
  const base=show?main:titleText().full
  typ(base,X,1405,fit(base,760,151),F)
 }else if(t<T1){if(q)caption(q,t,true)}
 else{
  const it=items[which(t)],a=t-it.t,word=it.lead.toUpperCase(),tail=it.tail.toUpperCase()
  group(X,1290,.95+.05*K((a+.043)/.28),0,()=>{
   typ(word,0,0,fit(word,746,121),F)
   typ(tail,0,109,fit(tail,733,93,'Bebas'),F,'Bebas')
  })
 }
}


async function run(){
 const set=new Set([0,frames-1])
 const mark=t=>set.add(clamp(Math.round(t*30),0,frames-1))
 mark(T0*.68)
 for(let it of items)mark(it.t+.55*(it.b-it.t))
 for(let v of d.vis){mark(v.t+.45*(v.b-v.t));mark(v.t+.82*(v.b-v.t))}
 for(let q of d.caps)mark(q.t+.5*(q.b-q.t))
 if(mode==='check'){
  for(let f of [...set])scene(f/30)
  if(!film)for(const id of catalog)for(const t of [.16,1.75,3.72]){
    c=oc;c.clearRect(0,0,940,476);group(470,239,1,0,()=>art(id,t,4));c=screen
  }
  return
 }
 const list=[...set].sort((a,b)=>a-b)
 const picks=new Set(list.length<=24?list:Array.from({length:24},(_,i)=>list[Math.round((list.length-1)*i/23)]))
 const cols=min(picks.size,4)
 const board=proof?slab(cols*270,Math.ceil(picks.size/cols)*480):null
 const ff=cp.spawn('ffmpeg',['-v','error','-nostdin','-i',input,'-map','0:v:0','-an','-vf','fps=30','-frames:v',String(frames),'-pix_fmt','rgba','-f','rawvideo','pipe:1'],{stdio:['ignore','pipe','inherit'],windowsHide:true})
 const decoded=once(ff,'close')
 let enc,finished,writeError,idx=0
 try{
  if(!proof){
   enc=cp.spawn('ffmpeg',['-v','error','-nostdin','-n','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-framerate','30','-i','pipe:0','-i',input,'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-t',String(frames/30),'-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-threads','6','-preset','veryfast','-crf','17','-g','60','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',output],{stdio:['pipe','ignore','inherit'],windowsHide:true})
   finished=once(enc,'close')
   enc.stdin.on('error',e=>{writeError=e})
  }
  const bytes=vw*vh*4,buf=Buffer.alloc(bytes)
  const frame=new ImageData(new Uint8ClampedArray(buf.buffer,buf.byteOffset,bytes),vw,vh)
  let pos=0,f=0
  for await(const chunk of ff.stdout){
   let offset=0
   while(offset<chunk.length){
    const n=min(bytes-pos,chunk.length-offset)
    chunk.copy(buf,pos,offset,offset+n);offset+=n;pos+=n
    if(pos<bytes)continue
    pos=0
    if(!proof||picks.has(f)){
     frame.data.set(buf);source.putImageData(frame,0,0);scene(f/30)
     if(proof){
      board[1].drawImage(out,idx%cols*270,floor(idx/cols)*480,270,480)
      idx++
     }else{
      if(writeError)throw writeError
      if(!enc.stdin.write(Buffer.from(out.data())))await once(enc.stdin,'drain')
     }
    }
    f++
   }
  }
  check((await decoded)[0]===0&&f===frames,'Quantidade de quadros divergente. Verifique end e a base.')
  if(enc){
   enc.stdin.end();check((await finished)[0]===0,'Falha de codificação.')
  }else fs.writeFileSync(output,board[0].toBuffer('image/jpeg',93),{flag:'wx'})
 }finally{
  if(ff.exitCode===null)ff.kill()
  if(enc&&enc.exitCode===null){enc.stdin.destroy();enc.kill()}
 }
}
run().then(()=>{
 console.log(JSON.stringify({estilo:variant,modo:mode,quadros:frames,legendas:d.caps.length,objetos:catalog.length,alertas:[...warnings]}))
 if(warnings.size)process.exitCode=2
}).catch(e=>{console.error(e.message);process.exitCode=1})
