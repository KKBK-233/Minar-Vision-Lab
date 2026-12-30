// 可选校验，Node.js 只用内置模块。检查复核页里的 99 幅图能否重建相同的 RGB 数据。
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto')
const page=fs.readFileSync(path.join(__dirname,'Minar-review.html'),'utf8')
const data=JSON.parse(page.split('const data=')[1].split('\nfunction pixels')[0])
const pixels=require('./raster.cjs')
assert(page.includes(fs.readFileSync(path.join(__dirname,'raster.cjs'),'utf8').trim()))
const files={}
for(const f of ['manifest','followup']){
 const csv=fs.readFileSync(path.join(__dirname,'../data/'+f+'.csv'),'utf8')
 for(const line of csv.trim().split(/\r?\n/).slice(1)){
  const [id,p,plan,n,h,hash]=line.split(',')
  files[id]={plan,h,hash}
 }
}
for(const group of Object.values(data.sections)){
 for(const p of Object.values(group)){
  for(const [plan,[id,ask,coords,answers,extra]] of Object.entries(p.v)){
   const {raw,clashes}=pixels(p.rows,data.plans[plan],data.font)
   assert.equal(files[id].plan,plan);assert.equal(+files[id].h,clashes)
   assert.equal(crypto.createHash('sha256').update(raw).digest('hex'),files[id].hash)
   assert.equal(ask.length,18);assert.equal(coords.length,8);assert.equal(answers.length,26);assert.equal(extra.length,2)
   delete files[id]
  }
 }
}
assert.equal(Object.keys(files).length,0)
console.log('All 99 images match, including collisions and RGB hashes')
