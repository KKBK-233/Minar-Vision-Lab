const fs=require('fs'),sharp=require('sharp'),g=require('./glyphs.json')
const palettes={white:['ffffff','ffffff'],gray:['ffffff','e1e1e1'],tint:['ddeeff','fff0d9'],large:['ffffff','ffffff']}
function render(lines,domain,style){
 const R=domain==='R',m=R?4:2,top=R?1:3,w=style==='large'?7:6,h=style==='large'?12:11
 const W=(R?56:109)*w+2*m,H=lines.length*h+2*m,raw=Buffer.alloc(W*H*3,255)
 if(W!==Math.max(...lines.map(l=>l.length))*w+2*m)throw Error('width')
 for(let j=top;j<lines.length;j++)for(let y=m+j*h;y<m+(j+1)*h;y++){
  const color=Buffer.from(palettes[style][(j-top)%2],'hex')
  raw.fill(color,3*(y*W+m),3*(y*W+W-m))
 }
 const used=new Set()
 for(let [j,line] of lines.entries())for(let [i,c]of [...line].entries()){
  const face=R?({'0':'Inconsolata','1':'Plex','l':'JetBrains'}[c]||'Cascadia'):'Cascadia'
  const rgb=c==='0'?[215,0,30]:c==='1'?[0,63,224]:[0,0,0]
  for(const [x,y,v] of g[w][face][c]){
   const k=3*((m+j*h+y)*W+m+i*w+x)
   for(let t=0;t<3;t++){
    const val=255-Math.round(v*(255-rgb[t])/3)
    raw[k+t]=used.has(k)?Math.min(raw[k+t],val):val
   }
   used.add(k)
  }
 }
 return {raw,W,H,used}
}
module.exports={render,palettes}
if(require.main===module)(async()=>{
 const jobs=JSON.parse(fs.readFileSync(process.argv[2]||'plan.json'))
 for(const d of jobs){
  const lines=fs.readFileSync(d.source+'-page.txt','utf8').split('\n')
  const {raw,W,H,used}=render(lines,d.domain,d.style)
  await sharp(raw,{raw:{width:W,height:H,channels:3}}).png().toFile(d.name+'.png')
  Object.assign(d,{width:W,height:H,ink:used.size})
 }
 fs.writeFileSync(process.argv[2]||'plan.json',JSON.stringify(jobs,null,2))
})()
