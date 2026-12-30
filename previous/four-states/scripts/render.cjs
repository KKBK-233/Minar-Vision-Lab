const fs=require('node:fs'),assert=require('node:assert/strict'),sharp=require('sharp'),font=require('./font.json')
const W=364,H=603,colors=[[0,0,0],[148,0,194]],labels=['A TEXT','B ID','C KEY','D PRIORITY']
function paint(p,dy=0){
 const buf=Buffer.alloc(W*H*3,255),used=new Set()
 function put(s,x,y,kind='A'){
  const z='ABCD'.indexOf(kind);assert(z>=0)
  for(const c of s){
   const rgb=c==='0'?[215,0,30]:c==='1'?[0,63,224]:colors[z>>1]
   for(const [u,v,l]of font[c]){
    const dx=(z&1)?Math.round((5.5-v)*Math.tan(Math.PI/10)):0
    const xx=x+u+dx,yy=y+v-1,k=(yy*W+xx)*3
    assert(xx>=0&&xx<W&&yy>=y&&yy<=y+10&&yy<H)
    assert(!used.has(k)); used.add(k)
    for(let t=0;t<3;t++)buf[k+t]=255-Math.round(l*(255-rgb[t])/3)
   }
   x+=6
  }
 }
 for(let i=0;i<4;i++){
  let x=45+91*i
  put(labels[i],x-3*labels[i].length,0)
  put('Hk7M2bZx',x-24,11,'ABCD'[i])
  put('1c0Vp4Gs',x-24,22,'ABCD'[i])
 }
 buf.fill(183,35*W*3,36*W*3)
 put('row',3,36)
 for(let i=0;i<6;i++)put(String(i+1),48+56*i,36)
 p.rows.forEach(({n,words,state},row)=>{
  let y=49+11*row+dy
  put(n,3,y);words.forEach((w,j)=>put(w,27+56*j,y,state[j]))
 })
 return buf
}
module.exports={paint}
if(require.main===module)(async()=>{
 for(let i=1;i<=12;i++){
  const name='P'+String(i).padStart(2,'0'),p=require('./'+name+'.json'),raw=paint(p)
  if(!process.argv.includes('--verify'))await sharp(raw,{raw:{width:W,height:H,channels:3}}).png().toFile(name+'.png')
  const b=await sharp(name+'.png').raw().toBuffer();assert(b.equals(raw))
 }
 console.log('12 images verified')
})()
