const {Canvas,red,navy}=require('./render.cjs'),{save,rows,shuffle}=require('./make.cjs')
let shared=[]
for(let j=0;j<8;j++)for(let start of shuffle([0,1,2]))shared.push({rows:rows(),start,flip:j%2})
function marker(cv,x,y,b,i){
 const scarlet=[215,0,30],blue=[0,63,224]
 cv.label(i,x,y);cv.rect(x+24,y+2,47,9,[0,0,0])
 if(b.mark){cv.rect(x+40,y+2,15,9,scarlet);cv.rect(x+56,y+2,15,9,blue)}
 b.rows.flat().forEach((s,n)=>[...s].forEach((l,j)=>cv.draw(l,x+j*8,y+24+b.dy*n,b.mark&&l==='0'?scarlet:b.mark&&l==='1'?blue:undefined)))
}
function top(cv){
 cv.draw('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',14,6)
 cv.draw('0',14,30,[215,0,30]);cv.draw('ZERO',28,30)
 cv.draw('1',100,30,[0,63,224]);cv.draw('ONE',115,30)
 cv.draw('O I',187,30);cv.draw('LETTERS',225,30)
}
module.exports={marker,top}
if(require.main===module)for(let a=0;a<3;a++){
 const cv=Canvas(687,726);top(cv)
 const blocks=shared.map((sm,i)=>{
   let m=(a+sm.start)%3,dy=m===0?14:13
   const x=18+i%6*111,y=60+Math.floor(i/6)*164
   const b={id:'M'+i,cond:['black14','black13','mark13'][m],rows:sm.rows,dx:0,dy,pitch:dy*2,alt:false,cw:8,flip:0,mark:m===2}
   marker(cv,x,y,b,i); return b
 })
 save('M'+(a+1)+'1',blocks,cv)
}
