const fs=require('fs'),sharp=require('sharp')
const values=k=>fs.readFileSync('scan_'+k+'32.csv','utf8').trim().split(/\r?\n/).slice(1).map(t=>+t.split(',')[3])
const W=1376,H=760,ink='#0f2f45',muted='#466379',accent='#007062',hot='#be4b27',cold='#6b86a2'
const parts=[]
function rect(x,y,w,h,c){parts.push('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>')}
function line(x1,y1,x2,y2,col,thick,dash='none'){parts.push('<line x1="'+x1+'" x2="'+x2+'" y1="'+y1+'" y2="'+y2+'" stroke="'+col+'" stroke-width="'+thick+'" stroke-dasharray="'+dash+'"/>')}
function text(x,y,t,s=24,w=400,c=ink,a='start'){
 parts.push('<text font-family="Noto Sans CJK SC" fill="'+c+'" x="'+x+'" y="'+y+'" font-size="'+s+'" font-weight="'+w+'" text-anchor="'+a+'">'+t+'</text>')
}
rect(0,0,W,H,'#fff');rect(0,0,W,7,accent)
text(59,77,'单层文字的位置与四态识别率',42,700)
text(59,125,'同尺寸扫描图 48 张，共 4,800 次判断。按行或字符串起点坐标除以 32 后的余数分组。',24,400,muted)
const px=i=>120+i*38,py=p=>554-(p-60)*8.5
const v=values('y'),u=values('x')
for(const n of [60,70,80,90,100]){line(105,py(n),1314,py(n),'#d4dfe4',1.6);text(91,py(n)+7,n+'%',21,500,muted,'end')}
for(const i of [0,16])rect(px(i)-8,py(100)-3,16,py(60)-py(100)+3,'#e5f4ef')
for(const i of [25,26])rect(px(i)-12,py(100)-3,24,py(60)-py(100)+3,'#fdefe9')
for(let j=0;j<32;j++){
 if(j%4===0)line(px(j),py(100),px(j),py(60),'#cedbe1',1,'4 7')
 text(px(j),592,j,19,400,muted,'middle')
}
for(const [val,col,width]of [[u,cold,3],[v,accent,5]]){
 const cmd=val.map((x,j)=>(j?'L':'M')+px(j)+' '+py(x)).join(' ')
 parts.push('<path d="'+cmd+'" stroke="'+col+'" stroke-width="'+width+'" fill="none" stroke-linejoin="round" stroke-dasharray="'+(width==3?'8 6':'none')+'"/>')
 val.forEach((x,j)=>parts.push('<circle cx="'+px(j)+'" cy="'+py(x)+'" r="'+(width+1)+'" fill="'+col+'" stroke="white" stroke-width="1.5"/>'))
}
for(let j of [0,16])text(px(j),py(v[j])-16,v[j].toFixed(1)+'%',21,700,accent,j===0?'start':'middle')
text(px(25)-12,py(v[25])+6,v[25].toFixed(1)+'%',23,700,hot,'end')
line(873,169,935,169,accent,5);text(947,177,'纵向 y',22,500,ink)
line(1104,169,1166,169,cold,3,'8 5');text(1178,177,'横向 x',22,500,ink)
text(710,642,'起点坐标余数（像素）',22,500,ink,'middle')
rect(58,672,1255,63,'#eff6f5')
text(78,713,'纵向在 16 和 32 像素处起伏明显。横向没有稳定周期，后续布局保持各列原位。',23,500,accent)
sharp(Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+W+'" height="'+H+'">'+parts.join('')+'</svg>')).png().toFile('Minar-position.png')
