const sharp=require('sharp'),fs=require('fs')
;(async()=>{
 for(const stage of ['test','logimg','lookup']){
  const js=require('./'+stage+'.json')
  for(let j of js.filter(j=>j.page===1)){
   const stem=stage+'-'+j.method
   const body=await sharp(j.name+'.png').extract({left:0,top:0,width:364,height:stage==='test'?121:131}).resize(1456,null,{kernel:'nearest'}).png().toBuffer()
   fs.writeFileSync(stem+'.png',body)
  }
 }
})()
