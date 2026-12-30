const {paint}=require('./render.cjs'),sharp=require('sharp'),assert=require('node:assert/strict'),plan=require('./offset.json')
;(async()=>{
 for(const {page,reader,name,dy}of plan){
  const d=require('./Y'+page+'.json'),raw=paint(d,dy),base=paint(d,0),stride=364*3
  if(!process.argv.includes('--verify'))await sharp(raw,{raw:{width:364,height:603,channels:3}}).png().toFile(name+'.png')
  const pixels=await sharp(name+'.png').raw().toBuffer()
  assert(pixels.equals(raw))
  assert(raw.subarray(0,47*stride).equals(base.subarray(0,47*stride)))
  assert(raw.subarray((49+dy)*stride,(599+dy)*stride).equals(base.subarray(49*stride,599*stride)))
 }
 console.log('27 matched vertical offsets checked')
})()
