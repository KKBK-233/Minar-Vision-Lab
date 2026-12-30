const fs=require('fs'),{compose}=require('./slots.cjs'),sharp=require('sharp')
;(async()=>{
 const jobs=require('./queries.json')
 for(const d of jobs){
  if(d.style==='text')continue
  const {raw,W,H}=compose(fs.readFileSync('Q'+d.page+'-page.txt','utf8').split('\n'),d.style)
  await sharp(raw,{raw:{width:W,height:H,channels:3}}).png().toFile(d.source)
  Object.assign(d,{width:W,height:H})
 }
 fs.writeFileSync('queries.json',JSON.stringify(jobs,null,2))
})()
