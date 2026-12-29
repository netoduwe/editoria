'use strict'
// O preset só lê arquivos locais. A saída é nova e não sobrescreve a fonte.
const fs=require('node:fs'), cp=require('node:child_process'), {once}=require('node:events'), pathLib=require('node:path')
const {PI,sin,cos,sqrt,max,min,abs,floor}=Math, tau=2*PI
const variant='C', white=variant==='A', film=variant==='C'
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
const catalog=[]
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
   const start=k===0?0:cut, heavy=(!cut||k===1)&&(emph||id>=start)
   const face=heavy?'Anton':'Bebas'
   const maxsize=heavy?(cut?(motion?94:125):(motion?119:149)):(cut?(k===0?(motion?84:99):(motion?108:130)):(motion?127:152))
   let s=fit(words.join(' '),766,maxsize,face)
   font(s,face)
   let widths=words.map(x=>c.measureText(x).width),space=c.measureText(' ').width+(heavy?4:1),w=widths.reduce((l,r)=>l+r,0)+space*(words.length-1)
   return {s,w,space,widths,face,heavy,start}
 })
 let base=(cut?1389:(motion?1365:1350))
 for(let [k,words] of lines.entries()){
   let {s,w,space,widths,face,heavy,start}=sizes[k]
   let x=X-w/2,y=base-((cut&&k===0)?sizes[1].s*(sizes[1].heavy?1.04:.84)+17:0)
   for(let [j,word] of words.entries()){
    let ix=start+j,a=u-q.wt[ix],lit=ix===id,active=a>=-.033&&(ix===ws.length-1||u<q.wt[ix+1]-.033)
    let op=E((u+.076-ix*.01)/.225)
    let pulse=sin(PI*clamp((a+.033)/.265))
    let width=widths[j]
    let col=lit||active||a>=0?fg:film?"#D5D5D5":gray
    group(x+width/2,y+(1-op)*19-pulse*4,.975+.025*op+pulse*(lit?.036:.016),0,()=>{
     if(film)halo('#000000DE',13,5)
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


const [shadeC,shadeX]=slab(1080,1920)
const grade=shadeX.createLinearGradient(0,1000,0,1920)
for(const [u,v] of [[0,0],[.09,.04],[.23,.33],[.42,.46],[.62,.56],[1,.86]])grade.addColorStop(u,tint('#000000',v))
shadeX.fillStyle=grade;shadeX.fillRect(0,0,W,H)
const ext={}
;[ext.canvas,ext.ctx]=slab(540,352)
ext.mask=ext.ctx.createLinearGradient(0,0,0,93)
ext.mask.addColorStop(0,'#00000000')
ext.mask.addColorStop(.52,'#00000087')
ext.mask.addColorStop(1,'#000000ff')


function scene(t){
 const q=current(t),[shot,age]=tick(t)
 const press=[2.123,2.17,2.086,2.17,2.091,2.16,2.105,2.159,2.10,2.18,2.13][shot%11]
 const {z,dx,dy}=frameCamera(t,H,press+.052*S(age/2.9)+.012*sin(t*1.25))
 const low=Math.round(z*vh+dy)
 if(low<H){
  const fy=low-195,edge=low-66
  ext.ctx.globalCompositeOperation='source-over'
  ext.ctx.clearRect(0,0,540,352)
  ext.ctx.drawImage(raw,-dx/z,vh*.839,W/z,vh*.159,0,0,540,352)
  ext.ctx.globalCompositeOperation='destination-in'
  ext.ctx.fillStyle=ext.mask;ext.ctx.fillRect(0,0,540,352)
  c.drawImage(ext.canvas,0,fy,W,704)
  const g=c.createLinearGradient(0,edge-150,0,1915)
  g.addColorStop(0,'#00000000');g.addColorStop(.42,'#00000052');g.addColorStop(1,'#000000b6')
  c.fillStyle=g;c.fillRect(0,edge-150,W,H)
 }
 c.drawImage(shadeC,0,0)
 if(t<T0){
  const {lead,full}=titleText()
  group(X,1372,1,-.046,()=>{
   c.transform(1,0,-.085,1,0,0);halo('#000000DB',12,5)
   typ(lead,0,-163,fit(lead,735,88,'Bebas'),F,'Bebas','#0000008F',4)
   const s=fit(full,764,132)
   group(0,0,1+.032*sin(PI*clamp((t-T0*.35)/.45)),0,()=>typ(full,0,0,s,F,'Anton','#00000099',6))
   swoosh(0,20,710,(t-T0*.38)/.54,F)
  })
 }else if(t>=T1&&t<T2){
  const it=items[which(t)],lead=it.lead.toUpperCase(),tail=it.tail.toUpperCase(),u=t-it.t
  group(X,1278,.92+.08*K((u+.048)/.39),0,()=>{
   halo('#000000CA',14,6)
   typ(lead,0,0,fit(lead,749,150),F,'Anton','#000000A0',6)
   typ(tail,0,115,fit(tail,756,106,'Bebas'),F,'Bebas','#000000A0',5)
   swoosh(0,12,385,(u+.04)/.23,F)
  })
 }else if(q){
   const open=E((t-q.t+.014)/.219),leave=S((t-q.b+.110)/.140)
   const key=q.s.includes('*')||q.s.toUpperCase().split(' ').some(w=>keyRE.test(w.replace(/[^A-ZÀ-Ú]/g,'')))
   group(X,1312+(1-open)*13-leave*6,.969+.031*open-.009*leave,0,()=>{
     c.translate(-X,-1312)
     caption(q,t,!key,true)
   },.86+.14*open-.16*leave)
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
