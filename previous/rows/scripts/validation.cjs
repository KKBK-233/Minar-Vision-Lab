const fs=require('fs'),sharp=require('sharp'),{render,palettes}=require('./render.cjs'),{compose}=require('./slots.cjs')
function val(lines,style){
 if(style==='large')return render(lines,'L','large')
 const obj=compose(lines,'slot7')
 if(style==='stripe7'){
  const {W,H,raw,used}=obj
  for(let y=24;y<H-2;y++){
   const color=Buffer.from(palettes.tint[Math.floor((y-24)/12)%2],'hex')
   for(let x=2;x<W-2;x++){
    const k=3*(y*W+x)
    if(!used.has(k))color.copy(raw,k)
   }
  }
 }
 return obj
}
module.exports={val}
if(require.main===module)(async()=>{
 const jobs=JSON.parse(fs.readFileSync('validation.json'))
 for(const d of jobs){
  const {W,H,raw,used}=val(fs.readFileSync(d.source+'-page.txt','utf8').split('\n'),d.style)
  await sharp(raw,{raw:{width:W,height:H,channels:3}}).png().toFile(d.name+'.png')
  Object.assign(d,{width:W,height:H,ink:used.size})
 }
 fs.writeFileSync('validation.json',JSON.stringify(jobs,null,2))
})()
