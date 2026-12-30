const g=require('./glyphs.json'),fs=require('fs'),sharp=require('sharp'),{render}=require('./render.cjs')
g[9]={Cascadia:require('./glyph9.json')}
function compose(lines,style){
 if(style==='ref6')return render(lines,'L','white')
 const big=style==='slot9',w=big?9:7,h=big?14:12,section=222+8*w+21
 const W=2*section+10,H=26+h*50,raw=Buffer.alloc(W*H*3,255),used=new Set()
 function put(s,x,y,cw,clock=false){
  for(const c of s){
   const rgb=c==='0'?[215,0,30]:c==='1'?[0,63,224]:[0,0,0]
   const trim=clock&&c===':'
   for (let [u,v,level] of g[cw].Cascadia[c]){
    const xx=x+u-(trim?2:0),yy=y+v
    if(xx<0||yy<0||xx>=W||yy>=H)throw Error('overflow')
    const k=3*(yy*W+xx)
    if(used.has(k))throw Error('collision')
    for(let t=0;t<3;t++)raw[k+t]=255-Math.round(level*(255-rgb[t])/3)
    used.add(k)
   }
   x+=trim?3:cw
  }
  return x
 }
 put(lines[0]+'  0 O o  1 I l i  5 S  8 B',2,2,6)
 for(let col=0;col<2;col++){
  let start=2+col*(section+6)
  put('n',start,13,6);put('time',start+21,13,6);put('host',start+66,13,6)
  put('path',start+105,13,6);put('id',start+174,13,6)
  put('code',start+174+w*8+3,13,5);put('ms',start+198+w*8,13,6);put('size',start+219+w*8,13,6)
  for(let row=0;row<50;row++){
   let fields=lines[3+row].split(' | ')[col].split(' ')
   let x=start
   for(let k=0;k<8;k++){
    const y=24+row*h+(k===4?0:big?2:0)
    x=put(fields[k],x,y,k===4?w:6,k===1)+3
   }
   if(x-3!==start+section)throw Error('width')
  }
 }
 return {W,H,raw,used}
}
module.exports={compose}
if(require.main===module)(async()=>{
 const jobs=JSON.parse(fs.readFileSync('bonus.json'))
 for(const d of jobs){
  const {W,H,raw,used}=compose(fs.readFileSync(d.source+'-page.txt','utf8').split('\n'),d.style)
  await sharp(raw,{raw:{width:W,height:H,channels:3}}).png().toFile(d.name+'.png')
  Object.assign(d,{width:W,height:H,ink:used.size})
 }
 fs.writeFileSync('bonus.json',JSON.stringify(jobs,null,2))
})()
