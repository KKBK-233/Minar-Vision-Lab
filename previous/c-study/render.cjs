const fs=require('fs'),sharp=require('sharp'),g=require('./glyph.json'),abc='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
const black=[0,0,0],navy=[0,0,128],red=[128,0,0]
function mix(a,b){let p=255*(1-a/3)*(1-b/3);return [Math.round(p+128*a/3),Math.round(p),Math.round(p+128*b/3)]}
function Canvas(w,h){
 const buf=Buffer.alloc(w*h*3,255);
 const put=(x,y,c)=>{if(x<0||x>=w||y<0||y>=h)throw Error([x,y]);buf.set(c,(y*w+x)*3)}
 function rect(x,y,u,v,c){for(let i=0;i<u;i++)for(let j=0;j<v;j++)put(x+i,y+j,c)}
 function draw(text,x,y,col=black,cw=8){
 for(let [k,ch] of [...text].entries())if(g[cw][ch])g[cw][ch].forEach((t,i)=>{if(t)put(x+k*cw+i%cw,y+Math.floor(i/cw),col.map(c=>255-Math.round((255-c)*t/3)))})}
 function pile(x,y,rows,dx=2,dy=3,pitch=34,cw=9,alternate=true,flip=0){
 const layers=[{},{}]
 for(const [r,row] of rows.entries())for(const [j,s] of row.entries())for(let [k,ch] of [...s].entries())g[cw][ch].forEach((v,i)=>{
 if(!v)return
 let idx=(y+pitch*r+j*dy+Math.floor(i/cw))*w+x+j*dx+k*cw+i%cw
 let layer=layers[(j+(alternate?r:0)+flip)%2]
 if(layer[idx])throw Error('same ink at '+idx)
 layer[idx]=v
 })
 for(let idx of new Set([...Object.keys(layers[0]),...Object.keys(layers[1])]))put(+idx%w,Math.floor(+idx/w),mix(layers[0][idx]||0,layers[1][idx]||0))
 }
 function header(){
 draw(abc,14,5,red,9);draw(abc,353,5,navy,9)
 draw('TOP',9,29);draw('ABCD',46,29,red,9);draw('BOTTOM',119,29);draw('1234',178,29,navy,9)
 for(let m=0;m<3;m++)pile(258+135*m,25,[['ABCDABCD','12341234']])
 }
 function label(i,x,y){
 draw(String(i+1).padStart(2,'0'),x,y)
 for(let [k,c] of [red,mix(3,3),navy].entries())rect(x+24+16*k,y+2,15,9,c)
 }
 function guide(x,y,level,dx=2,dy=3){
 if(level===0)return
 draw('RED',x+2,y,red);draw('NAVY',x+45,y,navy)
 for(let i=0;i<4;i++)for(let j=0;j<4;j++)rect(x+j*18,y+19+i*18,16,16,mix(i,j))
 draw('R',x+79,y+19,red);draw('0',x+96,y+19);draw('R',x+79,y+73,red);draw('3',x+96,y+73)
 draw('NAVY 0 TO 3',x,y+96,navy)
 for(let [i,s] of ['RED ONLY','NAVY ONLY','BOTH'].entries()){
 let col=[red,navy,mix(3,3)][i];rect(x+129,y+18+i*29,19,17,col);draw(s,x+157,y+20+i*29,col)
 }
 if(level===1)return
 for(let j=0;j<2;j++){
 let base=x+250+193*j
 draw('MIX',base,y);draw('TOP',base+65,y);draw('LOW',base+123,y)
 for(let i=0;i<3;i++){
 let row=[['A7BC','2D9F'],['G0K3','8Q1R'],['V4NX','WY6T'],['P5UZ','S3H2'],['J8E9','F7LM'],['RB26','4GKA']][j*3+i],yy=y+21+i*34
 let alt=(j+i)%2
 pile(base,yy,[row],dx,dy,34,9,true,alt);draw(row[0],base+65,yy,alt?navy:red,9);draw(row[1],base+123,yy,alt?red:navy,9)
 }}
 }
 return {put,rect,draw,pile,label,guide,header,buf,write:async p=>sharp(buf,{raw:{width:w,height:h,channels:3}}).png().toFile(p)}
}
module.exports={Canvas,abc,red,navy,mix}
