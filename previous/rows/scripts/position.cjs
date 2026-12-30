const fs=require('fs'),sharp=require('sharp'),{render}=require('./render.cjs')
;(async()=>{
 let jobs=JSON.parse(fs.readFileSync('position.json'))
 for(const d of jobs){
  const {W,H,raw,used}=render(fs.readFileSync(d.source+'-page.txt','utf8').split('\n'),'L','white')
  await sharp(raw,{raw:{width:W,height:H,channels:3}}).png().toFile(d.name+'.png')
  Object.assign(d,{width:W,height:H,ink:used.size})
 }
 fs.writeFileSync('position.json',JSON.stringify(jobs,null,2))
})()
