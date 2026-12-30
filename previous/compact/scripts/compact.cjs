const g=require('./glyphs.json'),sharp=require('sharp')
module.exports=async function compact(lines,w,h,wide,out){
 const width=w*109+4+(wide?32:0),height=h*lines.length+4
 const buf=Buffer.alloc(width*height*3,255)
 let shared=0,outside=0
 for(const [r,line] of lines.entries()){
  let left=2
  for(const [i,c]of [...line].entries()){
   const advance=(wide&&r>=2&&(i%56>=32&&i%56<40))?8:w
   const rgb=c=='0'?[215,0,30]:c=='1'?[0,63,224]:[0,0,0]
   const delta=wide&&advance===6?2:0
   for(const [x,y,t]of g[advance]['Cascadia'][c]){
    const xx=left+x,yy=2+r*h+y+delta
    if(xx<0||xx>=width||yy<0||yy>=height)throw new Error('boundary')
    const k=(yy*width+xx)*3
    if(y+delta<0||y+delta>=h)outside++
    if(buf[k]!=255||buf[k+1]!=255||buf[k+2]!=255)shared++
    for(let j=0;j<3;j++)buf[k+j]=Math.min(buf[k+j],255-Math.round(t*(255-rgb[j])/3))
   }
   left+=advance
  }
 }
 await sharp(buf,{raw:{width,height,channels:3}}).png().toFile(out)
 return {width,height,shared,outside}
}
