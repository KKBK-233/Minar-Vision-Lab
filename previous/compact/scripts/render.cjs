const g=require('./glyphs.json'),sharp=require('sharp'),fs=require('fs')
function png(lines,[w,h,mixed,ink,font],out){
 if(font==='edge'||font==='inline')return require('./compact.cjs')(lines,w,h,font==='inline',out)
 if(font)return require('./split.cjs')(lines,font,out)
 let width=Math.max(...lines.map(s=>s.length))*w+8,height=h*lines.length+8
 const buf=Buffer.alloc(width*height*3,255);let shared=0,outside=0
 for(const [r,s]of lines.entries()) for(const [i,c] of [...s].entries()){
 const face=mixed?({'0':'Inconsolata','1':'Plex','l':'JetBrains'}[c]||'Cascadia'):'Cascadia'
 const rgb=ink===2 ? (/[0-9]/.test(c)?[195,0,25]:/[A-Z]/.test(c)?[0,55,190]:[0,0,0]) : ink&&c=='0'?[215,0,30]:ink&&c=='1'?[0,63,224]:[0,0,0]
 for(const [x,y,level] of g[w][face][c]){
 const k=3*((4+r*h+y)*width+4+i*w+x)
 if(y<0||y>=h)outside++
 if(buf[k]!=255||buf[k+1]!=255||buf[k+2]!=255)shared++
 for(let j=0;j<3;j++)buf[k+j]=Math.min(buf[k+j],255-Math.round(level*(255-rgb[j])/3))
 }
 }
 return sharp(buf,{raw:{width,height,channels:3}}).png().toFile(out).then(()=>({width,height,outside,shared}))
}
module.exports=png
if(require.main===module)(async()=>{let list=JSON.parse(fs.readFileSync('index.json'));for(const item of list)Object.assign(item,await png(fs.readFileSync(item.src,'utf8').split('\n'),item.style,item.name+'.png'));fs.writeFileSync('index.json',JSON.stringify(list,null,2))})()
