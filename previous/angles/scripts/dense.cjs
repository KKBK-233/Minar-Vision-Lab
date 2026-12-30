const fs=require('fs'),sharp=require('sharp'),assert=require('node:assert/strict')
const {ink}=require('./draw.cjs'),normal=require('./glyphs.json')[6].Cascadia,italic=require('./italic.json')
const W=364,H=603,labels='ABCDEF'
function paint(job){
 const key=require('./'+job.source+'-key.json'),raw=Buffer.alloc(W*H*3,255)
 const left=i=>27+56*i
 function put(s,x,y,tag=false){
  for(const c of s){
   const rgb=(tag&&['violet','both'].includes(job.style)&&c!=='0'&&c!=='1')?[148,0,194]:ink(c)
   for(const [u,v,l]of (tag&&job.style==='italic'?italic:normal)[c]){
    const dx=tag&&['lean18','both'].includes(job.style)?Math.round((5.5-v)*Math.tan(Math.PI/10)):0
    const xx=x+u+dx,yy=y+v-1,k=(yy*W+xx)*3
    assert(xx>=0&&yy>=0&&xx<W&&yy<H)
    for(let t=0;t<3;t++)raw[k+t]=Math.min(raw[k+t],255-Math.round(l*(255-rgb[t])/3))
   }
   x+=6
  }
 }
 for(let i=0;i<6;i++)put(labels[i],left(i)+21,1)
 function row(obj,y){put(obj.n,3,y);obj.words.forEach((s,i)=>put(s,left(i),y,obj.tag===labels[i]))}
 key.examples.forEach((r,i)=>row(r,12+i*11));raw.fill(180,46*W*3,47*W*3)
 key.rows.forEach((r,i)=>row(r,49+i*11))
 return raw
}
;(async()=>{
 const jobs=require('./S.json')
 for(const j of jobs){
  const raw=paint(j),file=j.name+'.png'
  if(!process.argv.includes('--verify'))await sharp(raw,{raw:{width:W,height:H,channels:3}}).png().toFile(file)
  assert(raw.equals(await sharp(file).raw().toBuffer()))
  const orig=paint({...j,style:'normal'}),rows=require('./'+j.source+'-key.json').rows
  for(let i=0;i<50;i++)for(let y=49+i*11;y<60+i*11;y++)for(let x=0;x<W;x++){
   let k=(y*W+x)*3
   if(raw[k]===orig[k]&&raw[k+1]===orig[k+1]&&raw[k+2]===orig[k+2])continue
   let pos=labels.indexOf(rows[i].tag)
   assert(pos>=0&&x>=27+56*pos-3&&x<27+56*pos+51)
  }
 }
 console.log(jobs.length,'pages verified')
})()
