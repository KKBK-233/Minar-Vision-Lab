function pixels(lines,ys,font){
 const w=364,h=603,raw=new Uint8Array(w*h*3).fill(255),seen=new Uint8Array(w*h)
 let clashes=0
 function put(s,left,top,tag='A'){
  for(const ch of s){
   const color=ch==='0'?[215,0,30]:ch==='1'?[0,63,224]:'CD'.includes(tag)?[148,0,194]:[0,0,0]
   for(const [u,v,a]of font[ch]){
    const dx='BD'.includes(tag)?Math.round((5.5-v)*Math.tan(Math.PI/10)):0
    const p=(top+v-1)*w+left+u+dx
    if(seen[p]){
     clashes++
     if(seen[p]>=a)continue
    }
    seen[p]=a
    for(let i=0;i<3;i++)raw[p*3+i]=255-Math.round((255-color[i])*a/3)
   }
   left+=6
  }
 }
 for(const [i,title]of ['A TEXT','B ID','C KEY','D PRIORITY'].entries()){
  const m=45+i*91
  put(title,m-3*title.length,0);put('Hk7M2bZx',m-24,11,'ABCD'[i]);put('1c0Vp4Gs',m-24,22,'ABCD'[i])
 }
 raw.fill(183,35*w*3,36*w*3)
 put('row',3,36)
 for(let j=0;j<6;j++)put(String(j+1),48+56*j,36)
 for(let i=0;i<ys.length;i++){
  const [tags,...fields]=lines[i].split(' ')
  put(String(i+1).padStart(3,'0'),3,ys[i])
  for(let j=0;j<6;j++)put(fields[j],27+56*j,ys[i],tags[j])
 }
 return {raw,clashes}
}
if(typeof module!=="undefined")module.exports=pixels
