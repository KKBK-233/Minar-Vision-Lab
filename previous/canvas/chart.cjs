const fs=require('fs'), sharp=require('sharp')
const read=f=>{const [labels,...raw]=fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/);return raw.map(l=>Object.fromEntries(labels.split(',').map((k,j)=>[k,l.split(',')[j]])))}
const W=1320,H=902,ink='#143248',muted='#48657b',turq='#007064',red='#b3451d',guide='#d5e2e6'
const bits=[]
function rect(x,y,w,h,col){bits.push('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+col+'"/>')}
function label(x,y,t,s=22,w=400,c=ink,a='start'){bits.push('<text font-family="Noto Sans CJK SC" font-weight="'+w+'" font-size="'+s+'" fill="'+c+'" text-anchor="'+a+'" x="'+x+'" y="'+y+'">'+t+'</text>')}
function line(x,y,X,Y,c,s=1,d='none'){bits.push('<line x1="'+x+'" y1="'+y+'" x2="'+X+'" y2="'+Y+'" stroke="'+c+'" stroke-width="'+s+'" stroke-dasharray="'+d+'"/>')}
function dot(x,y,r,c,f){bits.push('<circle cx="'+x+'" cy="'+y+'" r="'+r+'" stroke="'+c+'" fill="'+f+'" stroke-width="3.3"/>')}
rect(0,0,W,H,'#ffffff');rect(0,0,W,8,turq)
label(53,75,'换画布以后，最强的周期仍在 16 px 附近',41,700)
label(55,119,'每种画布 12 页、1,728 次四态判断。正文像素相同，三组共享纵轴刻度。',25,400,muted)
line(55,165,117,165,turq,4);label(130,172,'实测周期强度',22,500)
line(370,165,430,165,muted,2,'6 4');label(443,172,'固定在 16 和 32 px',22,500)
dot(763,165,7,red,'white');label(781,172,'若随高度等比变化，应在此处出现峰值',22,500)
const x=v=>241+(v-10)*28.5, rows=read('A_periods'), signals=read('A_signals')
for(let i=0;i<3;i++){
 let p=signals[i],cy=362+i*181,y=a=>cy-11*a
 let data=rows.filter(q=>q.method===p.method)
 rect(239,cy-145,1000,145,'#f5f9fa')
 for(let a of [0,6,12]){line(241,y(a),1238.5,y(a),guide);label(224,y(a)+6,a,17,400,muted,'end')}
 for(let q of [16,32])line(x(q),cy-146,x(q),cy,muted,1.6,'6 4')
 label(53,cy-96,p.w+' × '+p.h,24,700)
 label(53,cy-62,'短周期峰值',19,400,muted)
 label(53,cy-29,(+p.peak_short).toFixed(2)+' px',25,700,turq)
 const path=data.map((q,j)=>(j?'L':'M')+x(q.period)+' '+y(q.amplitude)).join(' ')
 bits.push('<path d="'+path+'" stroke="'+turq+'" stroke-width="3.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
 if(i!==1)for(let t of [16,32]){
  const val=+p['scaled'+t],a=+p['atScaled'+t]
  dot(x(val),y(a),6.6,red,'white')
  label(x(val),y(a)-18,val.toFixed(1),19,600,red,'middle')
 }
 for(let q of data.filter(q=>q.period==p.peak_short))dot(x(q.period),y(q.amplitude),6,turq,turq)
}
for(let q of [10,12,16,20,24,28,32,36,40,45])label(x(q),756,q,20,(q===16||q===32)?700:400,ink,'middle')
label(740,794,'候选周期（像素）',22,500,ink,'middle')
line(53,818,1267,818,guide,1)
label(53,856,'纵轴为去除每页平均值后的正弦投影振幅，单位为百分点。32 px 附近的峰较弱，最大画布上还有其他峰。',21,400,muted)
sharp(Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+W+'" height="'+H+'">'+bits.join('')+'</svg>')).png().toFile('Minar-canvas.png')
