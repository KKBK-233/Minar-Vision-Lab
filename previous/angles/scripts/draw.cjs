const fs=require('fs'),sharp=require('sharp'),g=require('./glyphs.json')
const italic=require('./italic.json')
const ink=c=>c==='0'?[215,0,30]:c==='1'?[0,63,224]:[0,0,0]
function make(lines,style,stage){
 const digits=style==="flag"?1:style==="prefix"?3:8,w=7,h=12,section=243+7*digits,W=2*section+10,H=626,raw=Buffer.alloc(W*H*3,255),used=new Set()
 let amount=0,overlaps=0
 function put(s,x,y,cw,clock=false,id=false){
  for(const c of s){
   const rgb=ink(c),trim=clock&&c===':'
   for(const [u,v,l]of (id&&style==='italic'?italic[c]:g[cw].Cascadia[c])){
    const dx=id?Math.round((5.5-v)*Math.tan(amount*Math.PI/180)):0
    const xx=x+u-(trim?2:0)+dx,yy=y+v
    const k=(yy*W+xx)*3
    if(xx<0||yy<0||xx>=W||yy>=H)throw Error('out of frame')
    if(used.has(k)){overlaps++;if(style!=='italic')throw Error('ink overlap')}
    for(let t=0;t<3;t++)raw[k+t]=Math.min(raw[k+t],255-Math.round(l*(255-rgb[t])/3))
    used.add(k)
   }
   x+=trim?3:cw
  }
  return x
 }
 put(lines[0]+(stage==='J'?'  0 O 1 I':'  0 O o  1 I l i  5 S  8 B'),2,2,6)
 for(let col=0;col<2;col++){
  let start=2+col*(section+6)
  put('n',start,13,6);put('time',start+21,13,6);put('host',start+66,13,6)
  put('path',start+105,13,6);put(digits===1?'#':'id',start+174,13,6)
  put('code',start+174+w*digits+3,13,5);put('ms',start+198+w*digits,13,6);put('size',start+219+w*digits,13,6)
  for(let row=0;row<50;row++){
   let fields=lines[3+row].split(' | ')[col].split(' ')
   if(digits===1)fields[4]=fields[4]==='--------'?'-':'#'
   else fields[4]=fields[4].slice(0,digits)
   amount=style==='lean10'?10:style==='lean18'?18:0
   let x=start
   for(let k=0;k<8;k++)x=put(fields[k],x,24+row*h,k===4?w:6,k===1,k===4)+3
   if(x-3!==start+section)throw Error('width')
  }
 }
 if(['padded','ccw','cw'].includes(style))return rotate(raw,style,W,H)
 return {W,H,raw,ink:used.size,overlaps}
}
function rotate(body,style,ow,oh){
 const W=622,H=640,raw=Buffer.alloc(W*H*3,255)
 const a=(style==='cw'?1.25:style==='ccw'?-1.25:0)*Math.PI/180,co=Math.cos(a),si=Math.sin(a)
 let ink=0
 for(let y=0;y<H;y++) for(let x=0;x<W;x++){
  const dx=x+.5-W/2,dy=y+.5-H/2
  const u=Math.floor(ow/2+dx*co+dy*si),v=Math.floor(oh/2-dx*si+dy*co)
  if(u<0||u>=ow||v<0||v>=oh)continue
  const k=(y*W+x)*3,src=(v*ow+u)*3
  for(let t=0;t<3;t++)raw[k+t]=body[src+t]
  if(raw[k]!==255||raw[k+1]!==255||raw[k+2]!==255)ink++
 }
 return {W,H,raw,ink,overlaps:0}
}
module.exports={make,ink}
if(require.main===module)(async()=>{
 const path=process.argv[2]+'.json',jobs=JSON.parse(fs.readFileSync(path))
 for(const j of jobs){
  const {raw,W,H,ink,overlaps}=make(fs.readFileSync(j.source+'-page.txt','utf8').split('\n'),j.style,j.stage)
  await sharp(raw,{raw:{width:W,height:H,channels:3}}).png().toFile(j.name+'.png')
  Object.assign(j,{W,H,ink,overlaps})
 }
 fs.writeFileSync(path,JSON.stringify(jobs,null,2))
})()
