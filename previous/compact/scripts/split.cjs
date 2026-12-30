const g=require('./glyphs.json'),sharp=require('sharp')
module.exports=async function split(lines,face,out){
 const width=824,height=664
 const buf=Buffer.alloc(width*height*3,255)
 let shared=0,outside=0
 function draw(str,X,Y,w,fn='Cascadia'){
  for(const [i,c]of [...str].entries()){
   const rgb=c=='0'?[215,0,30]:c=='1'?[0,63,224]:[0,0,0]
   for(const [x,y,t]of g[w][fn][c]){
    const xx=X+i*w+x,yy=Y+y
    if(xx<0||xx>=width||yy<0||yy>=height)throw new Error('boundary')
    const k=(yy*width+xx)*3
    if(y<0||y>=({6:11,7:12,11:17})[w])outside++
    if(buf[k]!=255||buf[k+1]!=255||buf[k+2]!=255)shared++
    for(let j=0;j<3;j++)buf[k+j]=Math.min(buf[k+j],255-Math.round(t*(255-rgb[j])/3))
   }
  }
 }
 for(let j=0;j<36;j++)draw(lines[j],4,4+11*j,6)
 for(let k=0;k<100;k++){
  const [n,id]=lines[36+k].split(' ')
  const X=4+Math.floor(k/15)*117,Y=405+(k%15)*17
  draw(n,X,Y+2,7)
  draw(id,X+24,Y,11,face)
 }
 await sharp(buf,{raw:{width,height,channels:3}}).png().toFile(out)
 return {width,height,shared,outside}
}
