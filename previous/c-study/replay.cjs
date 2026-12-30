// 在新目录复现测试图。只读取随包保存的试题记录，不使用读者的抄写
const fs=require('fs'),sharp=require('sharp'),{Canvas,navy,red}=require('./render.cjs')
const {marker,top}=require('./mark.cjs')
const all=fs.readdirSync('.').filter(x=>/^[A-Z][1-3][1-9]\.json$/.test(x)).sort()
const hashes=require('./rgb-sha256.json')
const {createHash}=require('node:crypto')
if(all.length!==Object.keys(hashes).length)throw Error('incomplete input')
const dst='rebuilt'
fs.mkdirSync(dst,{recursive:true})
;(async()=>{
for(const file of all){
 const meta=JSON.parse(fs.readFileSync(file)),type=file[0],n=meta.length
 let x=18,y=60,cols=6,pw=111,ph=158,ht=60+Math.ceil(n/6)*158+135
 let guide=ht-135,pad=24,level=2
 if(type=='L'){ph=166;ht=538;guide=408;level=['base','legend','examples'].indexOf(meta[0].cond)}
 if(type=='G'){x=22;y=58;cols=5;pw=132;ph=132;ht=721;guide=593;pad=18}
 if(type=='K'||type=='T'){ph=164;ht=563;level=0}
 if(type=='D'){ph=135;ht=60+Math.ceil(n/6)*135+135;guide=ht-135}
 if(type=='M'){ph=164;ht=726;level=0}
 const cv=Canvas(687,ht)
 if(type=='M')top(cv);else cv.header();cv.guide(19,guide,level)
 for(let [k,b] of meta.entries()){
   const X=x+k%cols*pw,Y=y+Math.floor(k/cols)*ph
   if(type=='M'){marker(cv,X,Y,b,k);continue}
   cv.label(k,X,Y)
   if(b.mono){cv.rect(X+24,Y+2,47,9,[0,0,0]);b.rows.flat().forEach((s,n)=>cv.draw(s,X,Y+24+b.dy*n));continue}
   if(b.flip){cv.rect(X+24,Y+2,15,9,navy);cv.rect(X+56,Y+2,15,9,red)}
   cv.pile(X,Y+pad,b.rows,b.dx,b.dy,b.pitch,b.cw||9,b.alt??true,b.flip||0)
 }
 const image=file.slice(0,-5)+'.png'
 if(createHash('sha256').update(cv.buf).digest('hex')!==hashes[image])throw Error('RGB mismatch in '+image)
 if(fs.existsSync(image)&&!cv.buf.equals(await sharp(image).raw().toBuffer()))throw Error('original mismatch in '+image)
 await cv.write(dst+'/'+image)
}
console.log(all.length+' sheets reproduced pixel for pixel')
})()
