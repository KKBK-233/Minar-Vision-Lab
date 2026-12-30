const sharp=require('sharp'), fs=require('fs')
const readTable=file=>{
 const [h,...rows]=fs.readFileSync(file,'utf8').trim().split(/\r?\n/)
 return rows.map(a=>Object.fromEntries(h.split(',').map((k,i)=>[k,a.split(',')[i]])))
}
;(async()=>{
const rows=readTable('results.csv')
const W=1240,H=802,parts=[],layers=[],dark='#113045',muted='#436175',teal='#006e62'
function rect(x,y,w,h,c){parts.push('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>')}
function tx(x,y,t,z=23,w=500,col=dark,end=false){
 parts.push('<text font-family="Noto Sans CJK SC" x="'+x+'" y="'+y+'" text-anchor="'+(end?'end':'start')+'" fill="'+col+'" font-weight="'+w+'" font-size="'+z+'">'+t+'</text>')}
rect(0,0,W,H,'#f4f7f8');rect(0,0,W,7,teal)
tx(63,76,'同一批八位串，换个排法能多读对多少？',40,700)
tx(63,118,'每种方案均为 364 × 603 像素，50 行 × 6 列。下图是同一页开头的局部放大。',22,400,muted)
for(let i=0;i<2;i++){
 let x=63+570*i
 rect(x,149,544,52,i?teal:dark)
 tx(x+20,185,i?'组合版 · 调行距，四色直立':'原版 · 11 px 行距，黑紫直斜',24,700,'white')
 const input=await sharp('test-'+(i?'combined':'base')+'.png').resize(544,181,{fit:'fill',kernel:'nearest'}).png().toBuffer()
 layers.push({input,left:x,top:201})
}
const y=422
rect(63,y,1114,57,dark)
tx(84,y+38,'版式',23,700,'#fff')
;['样式分类','六格样式全对','逐字正确','八位串全对'].forEach((h,k)=>tx([499,718,910,1153][k],y+38,h,22,700,'white',true))
for(let j=0;j<4;j++){
 const top=y+58+56*j
 rect(63,top,1114,55,j===3?'#ddf2ed':'#fff')
 tx(84,top+37,['原版','只调行距','只换四色直立','调行距＋四色直立'][j],22,j===3?700:500,j===3?teal:dark)
 ;['cell_pct','row_pct','char_pct','word_pct'].forEach((h,k)=>{
  const hit=(j===1&&k<2)||(j===3&&k>=2)
  const key=h.split('_')[0],n=100*Number(rows[j][key==='char'?'chars':key])/Number(rows[j][key+'_n'])
  tx([499,718,910,1153][k],top+37,n.toFixed(1)+'%',24,hit?700:500,hit?teal:dark,true)
 })
}
tx(64,755,'每种方案统计 1,728 格样式、288 个完整行和另外 192 个八位串。整串逐字核对，区分大小写。',21,400,muted)
await sharp(Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+W+'" height="'+H+'">'+parts.join('')+'</svg>')).composite(layers).png().toFile('Minar-single-result.png')
})()
