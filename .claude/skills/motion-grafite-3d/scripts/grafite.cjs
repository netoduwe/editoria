'use strict';
// Motion Grafite 3D. Tempo em segundos. Todos os caminhos de mídia são locais.
// O plano decide as ideias. O motor resolve geometria, luz, tempo e saída.
const fs = require('node:fs'), P = require('node:path')
const {spawn,execFileSync} = require('node:child_process')
const {once} = require('node:events')
const {createCanvas,loadImage,GlobalFonts,Path2D} = require('@napi-rs/canvas')
const {gsap} = require('gsap')
const [modo, arquivo, destino, faixa] = process.argv.slice(2)
const FPS=60, PI=Math.PI, TAU=PI*2
const {cos,sin,abs,min,max,pow,sqrt,exp,floor,round}=Math
const cenasTipos={
 lente:'Anéis da objetiva se alinham em profundidade',
 celular:'A traseira gira e revela a frente do aparelho',
 texto:'A palavra dominante sobe letra a letra',
 troca:'Um termo muda, o restante fica ancorado',
 selecao:'A faixa de seleção inverte o contraste da palavra',
 escrita:'A escrita se inclina e recebe um risco contínuo',
 moeda:'A moeda gira, mostra a espessura e pousa',
 pilha:'As moedas entram e saem por trajetórias opostas',
 falante:'O cone e o espectro pulsam com a faixa',
 onda:'A forma da onda atravessa o cursor',
 pausa:'As barras se afastam para abrir espaço',
 disco:'Os sulcos giram em torno de um selo fixado ao vinil',
 tecla:'A tecla desce, recebe pressão e retorna',
 digitar:'O campo recebe o texto e o ponteiro confirma',
 imagem:'A imagem autorizada entra em foco com luz na borda',
 volume:'A tipografia ganha profundidade e reflexos'
}
const entradas=['corte','subida','iris','encaixe','mergulho']
const check=(ok,m)=>{if(!ok)throw Error(m)}
let plano,D,N,cenas,audio,ENV,c,screen,Q,t
function lerPlano(){
 check(['prancha','previa','render'].includes(modo)&&arquivo&&destino,
  'Uso: node scripts/grafite.cjs prancha|previa|render plano.json saida [audio.wav]')
 plano=JSON.parse(fs.readFileSync(arquivo,'utf8').replace(/^\uFEFF/,''))
 check(Number.isFinite(plano.duracao)&&plano.duracao>0,'Defina duracao em segundos')
 check(Array.isArray(plano.cenas)&&plano.cenas.length>0,'Inclua cenas')
 check(plano.loop==null||typeof plano.loop==='boolean','loop precisa ser true ou false')
 N=round(plano.duracao*FPS);D=N/FPS
 cenas=plano.cenas.map((s,i)=>{
  check(s&&Object.hasOwn(cenasTipos,s.tipo),'Tipo desconhecido na cena '+(i+1))
  check(Number.isFinite(s.t)&&s.t>=0&&(i>0||s.t===0),'Tempo inválido, inicie em 0')
  const entrada=s.entrada??(i?'subida':'corte')
  const fundo=s.fundo??(['pilha','pausa','tecla','selecao'].includes(s.tipo)?'claro':'escuro')
  check(['escuro','claro'].includes(fundo)&&entradas.includes(entrada),'Entrada ou fundo inválido na cena '+(i+1))
  for(const k of ['texto','apoio','de','fala','visual','motion','imagem','selo']){
   if(s[k]!=null)check(typeof s[k]==='string'&&s[k].trim(),'Campo inválido '+k+', cena '+(i+1))
  }
  check(s.texto&&(!/[\r\n]/.test(s.texto+(s.apoio||'')+(s.de||''))),'Use uma linha de texto por campo na cena '+(i+1))
  check(s.tipo!=='troca'||s.de,'Troca exige de')
  check(s.tipo!=='imagem'||s.imagem,'Falta imagem local')
  check(!s.imagem||['celular','imagem'].includes(s.tipo),'Use imagem em celular ou imagem')
  check(!s.selo||s.selo.length<=3,'Use até três caracteres na moeda')
  const inicio=round(FPS*s.t)/FPS
  return {...s,entrada,fundo,t:inicio,n:i}
 })
 check(!plano.loop||cenas[0].tipo==='lente','Para loop, abra com lente')
 for(const [i,s] of cenas.entries()){
  s.d=(cenas[i+1]?.t??D)-s.t
  const minimo=({troca:1.5,digitar:1.6,pilha:1.8,celular:1.9,lente:1.4})[s.tipo]||.7
  check(s.d+.00001>=minimo+(i===cenas.length-1&&plano.loop ? .56:0),'Cena '+(i+1)+' muito curta ou fora de ordem. Mínimo '+minimo+' s, mais 0,56 s no fim de um loop.')
  if(s.pico!=null){
   const pos=(s.pico-s.t)/(s.d-(plano.loop&&i===cenas.length-1 ? .56:0))
   check(Number.isFinite(s.pico)&&pos>=.30&&pos<=.75,'pico precisa estar entre 30% e 75% da ação da cena '+(i+1))
  }
 }
 if(modo!=='prancha')check(P.extname(destino).toLowerCase()==='.mp4','Use saída .mp4')
 check(!fs.existsSync(destino),'Saída já existe. Escolha outro destino para preservar a versão anterior.')
}
function lerSom(){
 if(!faixa)return
 audio=P.resolve(faixa)
 check(fs.statSync(audio).isFile(),'Faixa local inválida')
 const pcm=execFileSync('ffmpeg',['-v','error','-nostdin','-i',audio,'-map','0:a:0','-ac','1','-ar','8000','-f','s16le','pipe:1'],{windowsHide:true,maxBuffer:128*1024*1024})
 const dur=pcm.length/16000
 check(abs(dur-D)<=.08,'A faixa tem '+dur.toFixed(3)+' s e a montagem '+D.toFixed(3)+' s. Acerte a duração e os tempos antes de renderizar.')
 ENV=[]
 for(let i=0;i+128<=pcm.length;i+=128){
  let v=0
  for(let k=i;k<i+128;k+=2)v+=(pcm.readInt16LE(k)/32768)**2
  ENV.push(sqrt(v/64))
 }
 const ref=max(.012,[...ENV].sort((a,b)=>a-b)[floor(ENV.length*.96)])
 ENV=ENV.map(v=>clip(pow(v/ref,.75)))
}
function env(u){
 if(ENV)return ENV[max(0,min(ENV.length-1,round(125*u)))]
 // Somente para demonstrar o gesto quando o ensaio é mudo.
 return clip(.09+.52*pow(abs(cos(u*PI*2)),8)+.19*sin(u*67)**2+.17*sin(u*131)**2)
}
async function recursos(){
 for(const [file,name] of [['i400.ttf','Inter400'],['i600.ttf','Inter600'],['i800.ttf','Inter800'],['script.ttf','Kau']])
  check(GlobalFonts.registerFromPath(P.resolve(__dirname,'../assets',file),name),'Falta a fonte '+file)
 for(const s of cenas)if(s.imagem){
   const url=P.resolve(P.dirname(arquivo),s.imagem)
   check(/\.(png|jpe?g|webp)$/i.test(url)&&fs.statSync(url).isFile(),'Use uma imagem local PNG, JPEG ou WebP')
   s.foto=await loadImage(fs.readFileSync(url))
 }
}

const W='#fafafa',K='#0c0c0d',clip=x=>min(1,max(0,x)),L=(x,y,p)=>x+(y-x)*p,r=(a,b,x=t)=>clip((x-a)/(b-a)),ease=gsap.parseEase('power2.inOut'),back=gsap.parseEase('back.out(1.25)'),E=(a,b,x=t)=>ease(r(a,b,x)),O=(a,b,x=t)=>1-(1-r(a,b,x))**3,B=(a,b,x=t)=>back(r(a,b,x)),win=(a,b,f=.2)=>r(a,a+f)*(1-r(b-f,b)),g=i=>'rgb('+[round(i),round(i),round(i)]+')',A=(a,col=255)=>'rgba('+[col,col,col,clip(a)]+')',rad=a=>a*PI/180,rand=i=>(sin(174.234*i+.91)*47354.543%1+1)%1
function grad(o,cs){cs.forEach((v,i)=>o.addColorStop(i/(cs.length-1),typeof v=='number'?g(v):v));return o}
const lg=(x,y,u,v,...cs)=>grad(c.createLinearGradient(x,y,u,v),cs),rg=(x,y,l,...cs)=>grad(c.createRadialGradient(x,y,0,x,y,l),cs),cg=(a,...cs)=>grad(c.createConicGradient(a,0,0),cs)
function group(x,y,s,a,fn,sy=s,op=1){if(op<=.001||abs(s)<1e-5||abs(sy)<1e-5)return;c.save();c.translate(x,y);if(a)c.rotate(rad(a));c.scale(s,sy);c.globalAlpha*=clip(op);fn();c.restore()}
function alpha(v,f){if(v<=0)return;c.save();c.globalAlpha*=clip(v);f();c.restore()}
function paint(fill,edge,w){if(fill){c.fillStyle=fill;c.fill()}if(edge){c.lineWidth=w||1;c.strokeStyle=edge;c.stroke()}}
function rect(x,y,w,h,col,d=0,edge,l){if(w<.1||h<.1)return;c.beginPath();if(d)c.roundRect(x-w/2,y-h/2,w,h,min(d,w/2,h/2));else c.rect(x-w/2,y-h/2,w,h);paint(col,edge,l)}
function circ(x,y,l,col,edge,w,ry=l){if(l<=0||ry<=0)return;c.beginPath();c.ellipse(x,y,l,ry,0,0,TAU);paint(col,edge,w)}
function line(x,y,X,Y,co=W,w=2){c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);paint(null,co,w)}
function path(s,col,edge,w){let p=new Path2D(s);if(col){c.fillStyle=col;c.fill(p)}if(edge){c.strokeStyle=edge;c.lineWidth=w;c.stroke(p)}}
function tile(w,h,f){let q=c,b=createCanvas(w,h);c=b.getContext('2d');c.lineJoin='round';c.lineCap='round';f();c=q;return b}
function img(i,x,y,w,h=w){c.drawImage(i,x-w/2,y-h/2,w,h)}
function font(z,k){c.font=z+'px '+(k=='s'?'Kau':k=='m'?'Consolas':'Inter'+k);c.letterSpacing=(k=='s'?-.026:k=='m'?-.01:k==800?-.064:-.058)*z+'px';c.wordSpacing=z*.048+'px';c.textAlign='left';c.textBaseline='alphabetic'}
let cache=new Map()
function width(v,z,k=800){let id=v+':'+z+':'+k;if(cache.has(id))return cache.get(id);font(z,k);let a=c.measureText(v).width;if(cache.size<30000)cache.set(id,a);return a}
function txt(v,x,y,z,k=800,col=W,maxw=854,align=0){
 if(z<=.1||!v)return
 let w=width(v,z,k),s=min(1,maxw/w)
 c.save();c.translate(x-w*s*(1-align)/2,y);c.scale(s,s);font(z,k);c.fillStyle=col;c.fillText(v,0,z*(k=='s'?.31:.343))

 c.restore()
}
function type(v,x,y,z,k,col,start,len=.32,lim=830,fl=0){
 let tm=t-start;if(tm<0)return
 if(tm>len+.26&&!fl){txt(v,x,y,z,k,col,lim);return}
 let full=width(v,z,k),s=min(1,lim/full)
 group(x,y,s,0,()=>{let off=-full/2;for(let i=0;i<v.length;i++){
 let a=i/max(1,v.length-1),u=r(len*a,len*a+min(.23,len+.06),tm),h=1-back(u),d=width(v.slice(0,i+1),z,k),p=width(v[i],z,k)
 if(v[i]!=' '&&u>0) group(off+d-p/2,z*h*.85+fl*(.85+.16*cos(a*TAU)+.17*a),1-.3*h+fl*.00047,11*h+(a-.5)*fl*.046,()=>txt(v[i],0,0,z,k,col),1-.28*h,clip(u*1.65))
 }})
}
function glow(x,y,s,op=.5,sy=s,col=255){group(x,y,s,0,()=>circ(0,0,1,rg(0,0,1,A(op,col),A(op*.33,col),A(0,col))),sy)}
function flare(x,y,p=1){if(p<=0)return;glow(x,y,147,p*.38);glow(x,y,280,p*.85,6);glow(x,y,45,p,17);glow(x,y,4,p*.6,58)}
function swipe(x,y,w,a,col=W,d=.58){let u=O(a,a+d),v=E(a+d*.43,a+d+.16);if(v>=1||u<=0)return;line(x+w*(v-.5),y+v*v*12,x+w*(u-.5),y+u*u*12,col,3.8);if(col==W)flare(x+w*(u-.5),y+u*u*12,sin(v*PI)*.88)}
function pointer(x,y,s=1,p=1,a=-6){group(x,y,s,a,()=>{c.shadowColor='#0006';c.shadowBlur=11;path('M0 0L107 58 60 68 90 123 69 135 39 78 6 111Z',W,K,4)},s,p)}
function glass(x,y,w,h,d=55){let q=x-w/2;rect(x,y,w,h,lg(q,y,q+w,y,53,35,21,28,39),d,lg(q,y-h*.5,q+w,y+h*.5,180,47,60,104),2.4);rect(x,y-1,w-6,h-6,lg(x,y-h*.5,x,y+h*.5,A(.08),A(0),A(.04)),d-2)}
function arrow(x,y,s=1,up=true){group(x,y,s,up?0:45,()=>{circ(0,0,60,W);path('M-24 -3L0 -27 24 -3M0 -25V25',null,K,8)})}
let dark,paper,tex,coinArt,disc
function init(){
 const bg=(white)=>tile(1080,1920,()=>{
 let grd=white?rg(538,877,1120,254,249,244,232):rg(535,849,940,38,29,19,13,10)
 rect(540,960,1080,1920,grd);let d=c.getImageData(0,0,1080,1920),p=d.data;let q=451
 for(let i=0;i<p.length;i+=4){q=(Math.imul(q,1664525)+1013904223)>>>0;let j=((q>>>24)-128)*.019;for(let k=0;k<3;k++)p[i+k]+=j}c.putImageData(d,0,0)
 })
 dark=bg(false);paper=bg(true)
 tex=tile(512,512,()=>{for(let i=0;i<35000;i++)rect(rand(i)*512,rand(i+564)*512,rand(i*4)*3,1,A(rand(i+5)*.28))})
 coinArt=new Map();disc=makeVinyl()
}
function bg(w=0){if(w<1)img(dark,0,960,1112,1964);if(w>0)alpha(w,()=>img(paper,0,960,1112,1964))}
const silver=(a=0)=>cg(a,64,248,105,30,175,255,88,36,76,204,72,18,100,245,60,32,64)
function lens(x,y,r,ap=0,p=0){
 group(x,y,r/300,0,()=>{
 circ(0,0,300,silver(.4+p),A(.7),2);circ(0,0,291,'#101011',K,3);circ(0,0,282,null,silver(-p),4)
 for(let i=0;i<13;i++)circ(0,0,274-5.8*i,null,A(.08+i*.004),.95)
 circ(0,0,218,rg(-70,-108,320,34,5,1,13,3),silver(.2),2)
 circ(0,0,187,null,A(.12),3);circ(0,0,143,rg(10,27,159,7,1,5,20,2),A(.08),2)
 group(0,0,1,p*28,()=>{
 for(let i=0;i<3;i++){group(0,0,1,114*i+31,()=>{rect(-98,-146,32,85,lg(-114,-150,-83,-140,A(.05),A(.46*(1-ap)),A(.03)),5);rect(-65,-146,9,80,A(.17*(1-ap)),2)})}})
 glow(-120,-155,180,.13,99);glow(65,135,122,.13,59)
 if(ap>0)group(0,0,ap,42*p,()=>{
 for(let i=0;i<8;i++)group(0,0,1,i*45,()=>path('M-12 -52 L-101 -135 Q-50 -174 53 -154 L102 -65 L32 -42Z',lg(-100,-120,94,-63,35,75,22),A(.35),1))
 glow(-72,-67,100,.14)
 })
 })
}
function objetiva(u){
 let a=u<0?E(-.55,-.06,u):1-E(0,.72,u)
 let front=E(.30,.99,u),p=O(.8,1.31,u)
 let s=(1.18-.29*a-.31*(1-front)*(1-a))*(u<0 ? .51+.49*a:1)
 group(0,688+(u<0?175*(1-a):0),s,31*a-u*3,()=>{
 for(let i=6;i>=0;i--){let h=(i-3)*a*98+(i-2)*11*(1-front),w=i==0||i==6?299:271+17*cos(i*2.3),sy=.47+.53*front-.04*sin(u*6+i)*a
 if(i>0&&a<.01&&front>.95)continue
 if(sy<.96){rect(0,h+15,w*2,30,lg(-w,0,w,0,111,244,39,10,32,106,46,20,212,59));circ(0,h+30,w,lg(-w,0,w,0,58,215,56,11,29,45,81,170,34),A(.5),1.4,w*sy)}
 group(0,h,1,0,()=>{if(i==0)lens(0,0,w,p,u*.9);else{circ(0,0,w,silver(1.2+i));circ(0,0,w-8,A(.88,10));circ(0,0,w-30,rg(15,56,w,12,33,9,3),silver(i),6);circ(0,0,w-68,null,A(.35),2);glow(-130,-110,98,.29)}},sy)}
 flare(-223+u*31,-156,.4+.35*cos(11*u))
 })
}
function aparelho(s,p){
 const angle=rad(-19-161*E(.1,.59,p)+6*sin(TAU*p)),cs=cos(angle),dy=sin(angle),backside=cs>0
 const recua=(s.entrada==='mergulho'&&cenas[s.n-1]?.tipo==='lente')?1-O(0,.36,p):0
 const z=(.80+.08*O(0,.42,p)+.15*E(.76,1,p))*(s.foto ? .89:1)+5.4*recua
 const giro=-9+15*E(.08,.61,p)-6*E(.61,.94,p)
 const ox=148*abs(cs)+dy*18,oy=301
 const cx=recua*z*(ox*cos(rad(giro))-oy*sin(rad(giro)))
 const cy=recua*z*(ox*sin(rad(giro))+oy*cos(rad(giro)))
 group(cx,cy+L((s.foto?859:807)+53*(1-O(0,.3,p)),688,recua),z,giro,()=>{
 for(let i=36;i>=0;i--){let dx=dy*(i-18)*2.12
 group(dx,0,max(.007,abs(cs)),0,()=>rect(0,0,503,1065,lg(0,-550,0,550,65,233,140,89,173,190,88,221,46),89),1)}
 if(abs(dy)>.2){for(let i of [-278,-177,39,343])rect(-abs(cs)*251-2,i,32*abs(dy),i===39?146:75,lg(-16,0,16,0,45,115,25),9,A(.62),1.8)}
 group(-dy*18,0,max(.003,abs(cs)),0,()=>{
 rect(0,0,500,1064,backside?lg(-180,-580,210,531,179,131,103,67,92):K,89,silver(1),5)
 if(backside){
 c.shadowColor='#0009';c.shadowBlur=18;c.shadowOffsetY=13;rect(-82,-367,307,306,lg(-153,-532,31,-244,200,137,113,173),67,silver(0),4);c.shadowBlur=0;c.shadowOffsetY=0;c.shadowColor='transparent'
 for(let [x,y] of [[-148,-442],[-148,-301],[-24,-370]]){circ(x,y+6,69,K,A(.4),3);lens(x,y,68,0,t)}
 circ(-25,-474,29,rg(-38,-485,57,250,222,171),'#787878',3);circ(-25,-264,25,'#252525',A(.5),2);circ(28,-296,6,K)
 }else{
 rect(0,0,475,1041,W,78,'#444',2);rect(0,-476,131,35,K,30);circ(47,-476,9,'#222')
 if(s.foto){
   const scale=min(446/s.foto.width,915/s.foto.height)
   img(s.foto,0,20,s.foto.width*scale,s.foto.height*scale)
 }else txt(s.texto,0,0,119,800,K,411)
 }},1)
 })
 alpha(1-E(.001,.04,recua),()=>{
   if(s.apoio)txt(s.apoio,0,1460,100,600,s.fundo==='claro'?K:W,790)
   if(s.foto)txt(s.texto,0,303,108,800,s.fundo==='claro'?K:W,785)
 })
}
function makeCoin(selo){
 return tile(872,872,()=>{c.translate(436,436)
 circ(0,0,428,silver(.8),'#fff',4);circ(0,0,416,rg(-69,-163,596,140,80,57,161,54),K,6)
 for(let j=0;j<6;j++)circ(0,0,407-j*6,null,j%2?A(.5,0):silver(.5),3)
 for(let i=0;i<164;i++)group(0,0,1,360*i/164,()=>{line(0,-337,0,-370,A(.44,0),5);line(2,-337,2,-369,A(.62),2)})
 circ(0,0,335,silver(.2));circ(0,0,326,rg(-153,-170,566,119,65,49,93,39),K,3)
 for(let i=0;i<16;i++)group(0,0,1,i*22.5,()=>{
 path('M0 -317L43 -180L0 -207Z',A(.14));path('M0 -317L-43 -180L0 -207Z',A(.22,0));line(0,-313,0,-219,A(.41),2)})
 for(let i=0;i<8;i++)group(0,0,1,45*i,()=>circ(0,-355,12,'#d0d0d0',K,3))
 circ(0,0,204,null,A(.15),2)
 c.save();circ(0,0,419);c.clip();alpha(.39,()=>img(tex,0,0,860));c.restore()
 for(let j=15;j>0;j--)txt(selo,j*.68,j,306,800,g(29+j*2),388)
 txt(selo,0,-2,306,800,lg(-118,-147,112,127,254,188,247,165,249),388)
 })
}
function coin(x,y,s,tilt,rot=0,axis=0,shine=0,selo='R$'){
 if(!coinArt.has(selo))coinArt.set(selo,makeCoin(selo))
 group(x,y,s,axis,()=>{
 let f=max(.007,abs(tilt)),d=59*sqrt(1-f*f)
 if(d>1){
 circ(0,d/2,424,'#313131','#ddd',2,424*f)
 rect(0,0,848,d,lg(-426,0,426,0,42,203,54,17,106,45,185,35))
 for(let i=0;i<90;i++){let a=PI*i/90,x=423*cos(a),y=423*f*sin(a)
 line(x,y-d*.5,x,y+d*.5,i%4==0?'#9b9b9b':'#222',5)}
 }
 group(0,-d/2,1,0,()=>{
 group(0,0,1,rot,()=>img(coinArt.get(selo),0,0,872))
 circ(0,0,421,lg(-375,-175,343,290,A(.25,0),A(.04),A(.32*shine),A(.04),A(.12,0)),silver(t*1.78),7)
 },f)
 })
}
function spectrum(rad,n=144,s=40){
 for(let i=0;i<n;i++)group(0,0,1,i*360/n,()=>{let p=env(t+sin(i*TAU/n)*.41+sin(i*41)*.008);line(0,rad,0,rad+6+s*p,A(.41+.3*p),2.4)})
}
function falante(p){
 const z=.81+.09*O(0,.6,p)+.19*E(.80,1,p)
 group(0,736,z,0,()=>{
 circ(0,0,349,rg(0,0,355,26,5,13,52,3),A(.32),3);spectrum(354,172,31)
 for(let i of [323,314,301,294,279])circ(0,0,i,null,silver(1),1.1)
 circ(0,0,277,rg(0,0,278,8,42,15,28,5,47,3))
 for(let i=0;i<32;i++)circ(0,0,223-i*3.45,null,A(.18+.12*cos(i*.41)),1)
 glow(-59,-133,183,.15,83)
 let p=env(t);circ(0,0,119+p*9,rg(-39,-59,185,103,54,31,13,1),'#060606',8)
 flare(-93,-81,.07+p*.08)
 })
}
function wave(y,amp,col,off=0,tempo=1,op=1){
 alpha(op,()=>{let d=(t*230*tempo)%10
 for(let i=-74;i<=74;i++){let x=10*i-d,u=t+x/1350+off,h=amp*(.025+.46*env(u)+.18*env(u-.01)+.12*env(u+.012))*max(.15,1-.66*abs(x)/600)
 line(x,y-h,x,y+h,col,4.6)}})
}
function cap(x,y,s,tilt,rot,texto,p){
 group(x,y,s,rot,()=>{
 let w=573,h=468,dd=143*(1-tilt)+30
 glow(5,h*tilt*.53+dd,460,.46,94,0)
 for(let i=12;i>0;i--)rect(0,i*dd/12,w+14,h*tilt+14,lg(-303,0,303,0,7,33,16,9,22,14,43,0),82,A(.08),1)
 group(0,0,1,0,()=>{
 rect(0,0,w,h,lg(-203,-216,98,251,47,31,27,24,23,12),79,lg(-252,-223,190,215,173,66,36,70),4)
 rect(0,0,w-18,h-21,null,72,A(.08),3);glow(-187,-164,176,.09)
 txt(texto,0,-4,149,800,W,485)
 line(185,-162,218,-162,A(.54),6)
 flare(-244+470*p,-222,sin(PI*p)*.79)
 },tilt)
 })
}
function makeVinyl(){
 return tile(926,926,()=>{c.translate(463,463);circ(0,0,452,cg(.31,12,37,84,31,11,14,56,23,8,21,79,40,8,19,62,18,12),A(.47),3)
 for(let i=154;i<450;i+=2.6)circ(0,0,i,null,A(.10*rand(i),rand(i+4)>.6?255:0),1.7)
 for(let i of [165,219,274,309,356,424,436])circ(0,0,i,null,A(.26,0),5)
 circ(0,0,161,lg(0,-155,0,157,216,253,211),K,5)
 for(let j=0;j<26;j++)group(0,0,1,360*j/26,()=>line(0,-105,0,-146,K,3))
 circ(0,0,27,K);circ(0,0,11,'#888',W,3)})
}


// A camada principal é desenhada em 1080 x 1920, com x=0 no eixo óptico.
function checarTexto(){
 for(const s of cenas){
  const dados=[['apoio',s.apoio,790,400],['de',s.de,790,800],
   ['texto',s.texto,({digitar:535,tecla:485,volume:701,celular:s.foto?785:411,selecao:710,escrita:748})[s.tipo]||790,s.tipo==='escrita'?'s':800]]
  for(const [k,v,w,f] of dados)if(v){
    const tam=floor(100*w/width(v,100,f))
    check(tam>=(s.tipo==='celular'?48:58),'Cena '+(s.n+1)+' com '+k+' longo. Divida em duas ideias.')
  }
 }
}
function conteudo(s,u){
 const dt=s.d-((s.n===cenas.length-1&&plano.loop) ? .56:0)
 const p=clip(u/dt),claro=s.fundo==='claro',cor=claro?K:W,inv=claro?W:K
 const inicio=t-u,pico=(s.pico??(s.t+dt*.54))-s.t
 const v=s.texto,a=s.apoio,onda=sin(PI*p),primeira=s.n===0
 const escrever=(str,y,z,k=800,offset=0,lim=789)=>{
  if(!str)return
  if(primeira)txt(str,0,y,z,k,cor,lim)
  else type(str,0,y,z,k,cor,inicio+offset,min(.31,dt*.175),lim)
 }
 function legenda(y=1286,sz=159){
  if(a)escrever(a,y-132,95,400)
  escrever(v,y,sz,800,a?min(.13,dt*.1):0)
 }
 switch(s.tipo){
 case 'lente':
   objetiva(u<0?u:1.86*p)
   alpha(u>=0?1:E(-.42,-.07,u),()=>legenda(1340,180))
   break
 case 'celular': aparelho(s,p);break
 case 'texto':
   group(0,883,.95+.09*p,-1.2*onda,()=>{
     c.translate(0,-883)
     if(a)escrever(a,781,114,400)
     const y=a?959:888
     escrever(v,y,201)
     if(!s.semTraco)swipe(0,y+135,min(750,width(v,201)),inicio+dt*.37,cor,min(.56,dt*.38))
   });break
 case 'troca':{
   const q=E(pico-.15,pico+.15,u)
   if(a)txt(a,0,756,114,400,cor,790)
   c.save();c.beginPath();c.rect(-463,819,926,237);c.clip()
   for(const [str,j] of [[s.de,-q],[v,1-q]])txt(str,0,940+j*253,176,800,cor,790)
   c.restore()
   swipe(0,1060,580,inicio+pico-.02,cor,.34);break
 }
 case 'selecao':{
   const w=min(710,width(v,177))+62, q=O(max(0,pico-.4),pico+.12,u)
   if(a)escrever(a,738,96,400)
   txt(v,0,913,177,800,cor,710)
   c.save();c.beginPath();c.rect(-w/2,765,w*q,320);c.clip()
   rect(0,914,w,234,cor,4);txt(v,0,913,177,800,inv,710);c.restore()
   if(q>0&&q<1)line(w*(q-.5),785,w*(q-.5),1043,cor,5)
   pointer(w*(q-.5)-6,1025,.64,.97,-9)
   break
 }
 case 'escrita':
   group(0,862,.93+.08*p,-8+3*p,()=>{
    escrever(v,0,179,'s',0,748)
    const q=O(.27,.81,p)
    c.beginPath()
    for(let i=0;i<=100*q;i++){
      let f=i/100;const x=706*(f-.5),y=152-48*sin(PI*f)+8*f
      if(i)c.lineTo(x,y);else c.moveTo(x,y)
    }
    paint(null,cor,5)
   })
   if(a)escrever(a,1151,86,400,.12)
   break
 case 'volume':{
   const q=E(pico-.39,pico+.22,u)
   if(a)escrever(a,621,117,400)
   group(29*q,915,1+.04*p,-5*q,()=>{
    c.transform(1,-.04*q,0,1,0,0)
    for(let j=round(51*q);j>0;j-=1)txt(v,-1.19*j,j*.52,363,800,lg(-375,0,310,0,23,152,184,62,44,205,72,31),701)
    txt(v,0,0,363,800,claro?lg(-100,-116,60,111,20,99,22):lg(-300,-100,330,95,250,178,255,193),701)
   });break
 }
 case 'moeda':{
   const q=E(.61,.96,p),spin=2*PI*O(.13,.97,p)
   glow(0,1058,317,.27+.16*q,46,0)
   coin(0,681-52*onda+170*q,.72-.11*q,cos(spin),-16+16*q,-22+22*q,onda,s.selo)
   legenda(1362);break
 }
 case 'pilha':{
   glow(0,1297,331,.42,65,0)
   const centro=clip(pico/dt)
   for(let i=0;i<9;i++){
    const sign=i%2?1:-1
    const q=i?1-O(.024*i,centro-.16+.017*i,p)+E(centro+.015*(8-i),.98-.014*i,p):0
    if(q>=.999)continue
    const f=sin(PI*q),x=813*q*sign,y=1191-i*40-96*f+66*f*i/8
    coin(x,y,.49-.11*f,.36+.47*f,i*17+q*340*sign,sign*q*89,f,s.selo)
   }
   legenda(581,155);break
 }
 case 'falante':falante(p);legenda(1360);break
 case 'onda':{
   const step=clip(pico/dt),x=-415+415*O(0,step,p),scale=E(.8,1,p)
   group(0,772,1+.16*onda,7*onda,()=>{
     wave(0,268,cor,0,1)
     line(x,-244,x,244,cor,4)
     for(const y of [-245,245])circ(x,y,12,cor)
     if(!claro)glow(x,0,233,.19)
   },1-.48*scale)
   legenda(1312);break
 }
 case 'pausa':{
   let q=E(.68,1,p),b=primeira?1:B(-.1,.22,p)
   for(const j of [-1,1])rect(j*(65+273*q),761,85*b-40*q,290+112*q,cor,17)
   legenda(1238);break
 }
 case 'disco':
   group(0,725,.65+.06*p,114*u,()=>{img(disc,0,0,926);spectrum(474,166,48)})
   flare(-258+532*p,553,.66*onda)
   legenda(1358);break
 case 'tecla':{
   const q=O(0,.46,p),key=sin(PI*r(pico-.117,pico+.154,u))
   cap(0,(a?807:872)+159*(1-q)+38*key,1.07-.08*key,.59+.25*q,15-20*q+3*key,v,p)
   if(a)escrever(a,1279,94,600)
   break
 }
 case 'digitar':{
   const qt=Array.from(v),w=min(108,531/width(v,108)*108)
   const typed=qt.slice(0,round(qt.length*r(.04,.62,p))).join('')
   const q=E(.49,.78,p),press=sin(PI*r(.73,.91,p))
   if(a)txt(a,0,676,110,600,cor,790)
   glass(0,887,794,185,92);txt(typed,-325,887,w,800,W,535,1)
   if(p<.76)rect(-316+width(typed,w),887,4,w,A(.68+.32*cos(21*t)))
   arrow(304,887,1-.18*press)
   pointer(377-88*q,1180-278*q,.77-.12*press,1,-8)
   break
 }
 case 'imagem':{
   const f=s.foto,k=min(755/f.width,753/f.height)
   group(0,706,.88+.12*O(0,.5,p)+.025*p,-3+4*p,()=>{
     const w=f.width*k,h=f.height*k
     c.save();c.shadowColor='#0007';c.shadowBlur=32;c.shadowOffsetY=16
     img(f,0,0,w,h);c.restore()
     if(!claro)flare((p-.5)*w,-h/2,.56*onda)
   })
   legenda(1386);break
 }
 }
}
function cena(s,u,scale=1,dy=0,op=1){
 alpha(op,()=>{
   bg(s.fundo==='claro'?1:0)
   group(0,893+dy,scale,0,()=>{c.translate(0,-893);conteudo(s,u)})
 })
}
function revelacao(s,u,q,x=0,y=824){
 c.save();c.beginPath();c.arc(x,y,max(.01,1410*q),0,TAU);c.clip()
 cena(s,u,.94+.06*q)
 c.restore()
}
// Desenrola os traços do anel. A altura de cada traço continua ligada ao mesmo áudio.
function abrirEspectro(q){
 if(q<=0||q>=1)return
 const u=E(.05,.93,q)
 for(let i=-74;i<=74;i++){
   const a=i*TAU/149,x=10*i-(t*230)%10
   const f=env(t+x/1350),r0=365+29*f
   const h=268*(.025+.46*f+.18*env(t+x/1350-.01)+.12*env(t+x/1350+.012))*max(.15,1-.66*abs(x)/600)
   line(L(r0*sin(a),x,u),L(736-r0*cos(a),772-h,u),
        L(354*sin(a),x,u),L(736-354*cos(a),772+h,u),A(.88*sin(PI*q)),2.4+u*2.2)
 }
}
function draw(){
 let idx=cenas.findLastIndex(s=>s.t<=t),s=cenas[max(0,idx)],u=t-s.t
 if(plano.loop&&t>=D-.56){
   const q=E(D-.56,D-.25,t)
   if(q<1)cena(s,u,1+.26*q)
   revelacao(cenas[0],t-D,q,0,855);return
 }
 const prox=cenas[idx+1]
 if(prox&&prox.entrada!=='corte'&&prox.t-t<.136){s=prox;idx++;u=t-s.t}
 if(idx<=0||s.entrada==='corte'||u>=.16){cena(s,u);return}
 const ant=cenas[idx-1],ua=t-ant.t,q=E(-.136,.16,u)
 if(s.entrada==='encaixe'&&ant.tipo==='falante'&&s.tipo==='onda'&&ant.fundo===s.fundo){
   bg(s.fundo==='claro'?1:0)
   alpha(1-E(0,.62,q),()=>conteudo(ant,ua))
   abrirEspectro(q)
   alpha(E(.45,.99,q),()=>conteudo(s,u))
 }else if(s.entrada==='iris'){
   cena(ant,ua);revelacao(s,u,q)
 }else if(s.entrada==='subida'){
   const d=1-q
   cena(ant,ua,1-.06*q,-q*577)
   c.save();c.beginPath();c.rect(-620,2010*d-40,1240,2070);c.clip()
   cena(s,u,.96+.04*q,d*573)
   c.restore()
 }else if(s.entrada==='mergulho'){
   if(ant.tipo==='lente'&&s.tipo==='celular')cena(ant,ua,1+.23*q,47*q)
   else cena(ant,ua,1+2.05*q)
   cena(s,u,1.45-.45*q,0,q)
 }else{
   cena(ant,ua,1+.035*q)
   cena(s,u,.965+.035*q,0,q)
 }
}
function frame(tm){
 t=max(0,min(D-1e-7,tm));c.resetTransform();c.globalAlpha=1;c.lineJoin='round';c.lineCap='round'
 c.scale(Q,Q);c.translate(540,0)
 const dz=sin(PI*clip(t/1.6)/2)*sin(PI*clip((D-t)/1.36)/2)
 const w=1+(.022*sin(2.67*t)**2+.020*sin(t*1.3)**2)*dz
 c.translate(0,947);c.scale(w,w);c.rotate(.009*sin(1.8*t)*dz);c.translate(0,-947)
 draw()
}
function setup(q){
 Q=q;screen=createCanvas(round(1080*q),round(1920*q));c=screen.getContext('2d')
}


function prancha(){
 fs.mkdirSync(destino,{recursive:true})
 const obj={titulo:plano.titulo||'Motion Grafite 3D',marca:plano.marca||'Estudo',beats:[]}
 setup(.5)
 const col=min(4,cenas.length)
 for(let offset=0;offset<cenas.length;offset+=16){
  const folha=createCanvas(col*270,480*Math.ceil(min(16,cenas.length-offset)/col))
  const ct=folha.getContext('2d');ct.fillStyle=K;ct.fillRect(0,0,folha.width,folha.height)
  for(const s of cenas.slice(offset,offset+16)){
   const k=s.n-offset,d=s.d-((s.n===cenas.length-1&&plano.loop) ? .56:0)
   const pose=({celular:.72,troca:.78,pilha:.51,volume:.76,digitar:.76})[s.tipo]??.60
   frame(s.t+d*pose)
   const file='cena-'+String(s.n+1).padStart(3,'0')+'.jpg'
   fs.writeFileSync(P.join(destino,file),screen.encodeSync('jpeg',92),{flag:'wx'})
   ct.drawImage(screen,(k%col)*270,floor(k/col)*480,270,480)
   obj.beats.push({t:s.t,fala:s.fala||[s.apoio,s.texto].filter(Boolean).join(' '),visual:s.visual||s.tipo+' · '+s.texto,motion:s.motion||cenasTipos[s.tipo],quadro:file})
  }
  fs.writeFileSync(P.join(destino,'folha-'+(offset/16+1)+'.jpg'),folha.encodeSync('jpeg',93),{flag:'wx'})
 }
 fs.writeFileSync(P.join(destino,'prancha.json'),JSON.stringify(obj,null,2),{flag:'wx'})
 console.log('Prancha com '+cenas.length+' cenas em '+destino)
}
async function video(){
 const prova=modo==='previa',fps=prova?30:FPS,n=round(D*fps)
 setup(prova ? .5:1)
 fs.mkdirSync(P.dirname(destino),{recursive:true})
 const acc=createCanvas(screen.width,screen.height),m=acc.getContext('2d')
 const cmd=['-v','error','-n','-f','rawvideo','-s',screen.width+'x'+screen.height,'-pix_fmt','rgba','-r',String(fps),'-i','pipe:0']
 if(audio)cmd.push('-i',audio,'-map','0:v:0','-map','1:a:0','-af','apad,atrim=duration='+D,'-c:a','aac','-b:a','192k')
 else cmd.push('-an')
 cmd.push('-c:v','libx264','-threads','6','-preset',prova?'veryfast':'fast','-crf',prova?'20':'16','-pix_fmt','yuv420p','-movflags','+faststart',P.resolve(destino))
 const proc=spawn('ffmpeg',cmd,{stdio:['pipe','ignore','inherit'],windowsHide:true})
 const fim=once(proc,'close')
 const cortes=cenas.map(s=>s.t).concat(plano.loop?[D-.56]:[])
 async function* frames(){
  for(let i=0;i<n;i++){
    const time=i/fps,rapido=!prova&&cortes.some(p=>abs(time-p)<.16)
    if(rapido){
      for(let k=0;k<3;k++){frame(time+(k-1)*.005);m.globalAlpha=1/(k+1);m.drawImage(screen,0,0)}
      yield Buffer.from(acc.data())
    }else{
      frame(time);yield Buffer.from(screen.data())
    }
  }
 }
 const {pipeline}=require('node:stream/promises')
 const [[code]]=await Promise.all([fim,pipeline(frames(),proc.stdin)])
 check(code===0,'FFmpeg não concluiu o vídeo')
 const streams=JSON.parse(execFileSync('ffprobe',['-v','error','-show_entries','stream=width,height,nb_frames,codec_type,avg_frame_rate','-of','json',P.resolve(destino)],{windowsHide:true})).streams
 const v=streams.find(s=>s.codec_type==='video')
 check(v&&+v.nb_frames===n&&v.width===screen.width&&v.height===screen.height&&v.avg_frame_rate===fps+'/1'&&streams.some(s=>s.codec_type==='audio')===!!audio,'Revise quadros, formato ou áudio')
 console.log(destino,n+' quadros',fps+' fps',audio?'com faixa':'sem áudio')
}
async function main(){
 lerPlano();lerSom();await recursos();init();setup(.5);checarTexto()
 if(modo==='prancha')prancha()
 else await video()
}
main().catch(e=>{console.error(e.message);process.exitCode=1})
