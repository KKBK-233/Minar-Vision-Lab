const fs=require('node:fs'),assert=require('node:assert/strict'),sharp=require('sharp'),font=require('./font.json')
const W=364,H=603,colors=[[0,0,0],[148,0,194]],labels=['A TEXT','B ID','C KEY','D PRIORITY']
const palette=[[0,0,0],[0,134,60],[148,0,194],[219,85,0]]
function paint(p,job){
 const buf=Buffer.alloc(W*H*3,255),used=new Set()
 function put(s,x,y,kind='A'){
  const z='ABCD'.indexOf(kind);assert(z>=0)
  for(const c of s){
   const rgb=c==='0'?[215,0,30]:c==='1'?[0,63,224]:job.flat?palette[z]:colors[z>>1]
   for(const [u,v,l]of font[c]){
    const dx=(!job.flat&&(z&1))?Math.round((5.5-v)*Math.tan(Math.PI/10)):0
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
  const legend=job.logs?['A OK','B RETRY','C CACHE','D ALERT']:labels
  put(legend[i],x-3*legend[i].length,0)
  put('Hk7M2bZx',x-24,11,'ABCD'[i])
  put('1c0Vp4Gs',x-24,22,'ABCD'[i])
 }
 buf.fill(183,35*W*3,36*W*3)
 put('row',3,36)
 job.x.forEach((x,i)=>{
  const column=job.logs?['time','host','path','id','code/ms','size'][i]:String(i+1)
  put(column,x+24-3*column.length,36)
 })
 p.rows.forEach(({n,words,state},row)=>{
  let y=job.y[row]
  put(job.prefix?state[3]+n.slice(1):n,3,y);words.forEach((w,j)=>put(w,job.x[j],y,state[j]))
 })
 return buf
}
module.exports={paint}
if(require.main===module)(async()=>{
 const list=require('./'+process.argv[2]+'.json')
 for(const j of list){
  const raw=paint(require('./'+j.source+'.json'),j),file=j.name+'.png'
  if(!process.argv.includes('--verify'))await sharp(raw,{raw:{width:W,height:H,channels:3}}).png().toFile(file)
  assert((await sharp(file).raw().toBuffer()).equals(raw))
 }
 console.log(list.length,'verified')
})()
